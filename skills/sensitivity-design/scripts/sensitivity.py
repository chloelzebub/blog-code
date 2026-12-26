"""Sensitivity calculations for a deterministic scalar prediction. Requires NumPy.

Pass model(point) where point is a dict of independent input names and values.
See references/using-the-tools.md for assumptions and examples.
"""
from collections import Counter
from itertools import combinations
from math import isfinite
from numbers import Integral

import numpy as np


def _number(v):
    if isinstance(v, (bool, np.bool_)) or np.ndim(v):
        raise ValueError("expected a single number")
    x = float(v)
    if not isfinite(x):
        raise ValueError("nonfinite value")
    return x


def _size(n, minimum):
    if not isinstance(n, Integral) or n < minimum:
        raise ValueError(f"expected an integer >= {minimum}")
    return int(n)


def _box(bounds):
    if not bounds or not all(isinstance(k, str) and k.strip() for k in bounds):
        raise ValueError("name each input")
    box = {k: (_number(lo), _number(hi)) for k, (lo, hi) in bounds.items()}
    if any(lo >= hi or not isfinite(hi-lo) for lo, hi in box.values()):
        raise ValueError("each range needs finite positive width")
    return box


def _point(box, point):
    if set(point) != set(box):
        raise ValueError("input names must match the ranges")
    p = {k: _number(point[k]) for k in box}
    if any(not lo <= p[k] <= hi for k, (lo, hi) in box.items()):
        raise ValueError("nominal point outside ranges")
    return p


def _evaluate(model, point):
    try:
        return _number(model(dict(point)))
    except Exception as exc:
        raise ValueError(f"failed evaluation at {point}: {exc}") from exc


def local(model, bounds, point, *, step=0.001):
    """Physical derivatives at two centered steps and changes at each endpoint."""
    box = _box(bounds)
    p = _point(box, point)
    step = _number(step)
    if not 0 < step < .5:
        raise ValueError("step is a positive fraction of the full range, below 0.5")
    base = _evaluate(model, p)
    out = {}
    for k, (a, b) in box.items():
        def at(v):
            return _evaluate(model, {**p, k: v})
        def slope(h):
            x, y = p[k]-h, p[k]+h
            if not a <= x < p[k] < y <= b:
                raise ValueError(f"centered step unavailable for {k}")
            return (at(y)-at(x))/(y-x)
        h = (b-a)*step
        out[k] = dict(h=h, derivative=slope(h), refined=slope(h/2),
                      low_change=at(a)-base, high_change=at(b)-base)
    return dict(base=base, effects=out, evaluations=1+6*len(p))


def scan(model, bounds, point, name, cutoff, *, rule=">=", intervals=100, tolerance=1e-8):
    """Screen a single axis. Return brackets of opposite calls, not assumed roots."""
    box = _box(bounds)
    p = _point(box, point)
    lo, hi = box[name]
    cutoff, tolerance = _number(cutoff), _number(tolerance)
    if tolerance <= 0 or rule not in (">=", ">", "<=", "<"):
        raise ValueError("positive tolerance and one of >=, >, <=, < required")
    cache = {}

    def probe(x):
        if x not in cache:
            y = _evaluate(model, {**p, name: x})
            yes = {">=": y >= cutoff, ">": y > cutoff, "<": y < cutoff, "<=": y <= cutoff}
            cache[x] = dict(x=x, value=y, margin=y-cutoff, passes=yes[rule])
        return cache[x]

    grid = sorted(set(np.linspace(lo, hi, _size(intervals, 1)+1).tolist()) | {p[name]})
    samples = [probe(x) for x in grid]
    brackets = []
    for left, right in zip(samples, samples[1:]):
        if left["passes"] == right["passes"]:
            continue
        while right["x"] - left["x"] > tolerance:
            mid = probe(left["x"] + (right["x"]-left["x"])/2)
            if mid is left or mid is right:
                raise ValueError("tolerance below floating point resolution")
            if mid["passes"] == left["passes"]:
                left = mid
            else:
                right = mid
        brackets.append([left, right])
    return dict(name=name, cutoff=cutoff, rule=rule, nominal=probe(p[name]),
                samples=samples, brackets=brackets, evaluations=len(cache))


def morris(model, bounds, *, trajectories=24, levels=6, seed=11):
    """Randomized Morris paths. Effects are per unit of the normalized input."""
    box = _box(bounds)
    n, levels = _size(trajectories, 2), _size(levels, 4)
    if levels % 2:
        raise ValueError("use an even number of levels")
    rng = np.random.default_rng(seed)
    step = levels//2
    paths = []
    keys = list(box)
    raw = {k: [] for k in box}
    for _ in range(n):
        pos = rng.integers(0, step, len(box))
        signs = rng.choice([-1, 1], len(box))
        pos += (signs < 0)*step
        def observe():
            p = {k: float(np.linspace(*box[k], levels)[pos[j]]) for j, k in enumerate(keys)}
            return dict(inputs=p, value=_evaluate(model, p))
        path = [observe()]
        for j in rng.permutation(len(box)):
            pos[j] += signs[j]*step
            path.append(observe())
            effect = (path[-1]['value']-path[-2]['value'])/(signs[j]*step/(levels-1))
            raw[keys[j]].append(float(effect))
        paths.append(path)
    effects = {k: dict(mu=float(np.mean(v)), mu_star=float(np.mean(np.abs(v))),
                       sigma=float(np.std(v, ddof=1))) for k, v in raw.items()}
    return dict(effects=effects, paths=paths, seed=seed, levels=levels,
                evaluations=n*(len(box)+1))


def design(a, b, names):
    """Canonical A, B, C[j] records from two trusted base matrices, zero-based."""
    names = list(names)
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    if (a.ndim != 2 or a.shape != b.shape or not a.size or a.shape[1] != len(names)
            or len(set(names)) != len(names) or not np.isfinite(a).all() or not np.isfinite(b).all()):
        raise ValueError("need two finite, equally shaped matrices and unique column names")
    for i, (u, v) in enumerate(zip(a, b)):
        left, right = dict(zip(names, u.tolist())), dict(zip(names, v.tolist()))
        yield dict(id=f"A:{i}", inputs=left.copy())
        yield dict(id=f"B:{i}", inputs=right)
        for j, k in enumerate(names):
            yield dict(id=f"C{j}:{i}", inputs={**left, k: float(v[j])})


def audit(expected, records, *, atol=0):
    """Compare an independent manifest to executed rows in arbitrary order.

    Record keys: id, inputs (dict), value. A manifest with value also checks output.
    """
    tol = _number(atol)
    if tol < 0:
        raise ValueError("negative tolerance")
    wanted, known = {}, {}
    for row in expected:
        key = row['id']
        if not isinstance(key, str) or not key or key in wanted or not row['inputs']:
            raise ValueError("invalid manifest or duplicate ID")
        if 'value' in row:
            known[key] = _number(row['value'])
        wanted[key] = {k: _number(v) for k, v in row['inputs'].items()}
    if not wanted:
        raise ValueError("empty manifest")
    seen, errors = Counter(), {}
    def flag(key, reason):
        errors.setdefault(key, set()).add(reason)
    for r in records:
        key = r['id']
        if not isinstance(key, str) or not key:
            raise ValueError("record without a usable run ID")
        seen[key] += 1
        if seen[key] > 1:
            flag(key, 'duplicate')
        if key not in wanted:
            flag(key, 'unexpected')
            continue
        try:
            x = r['inputs']
            if set(x) != set(wanted[key]) or any(abs(_number(x[k])-v) > tol for k,v in wanted[key].items()):
                flag(key, 'inputs')
        except (TypeError, KeyError, ValueError, OverflowError):
            flag(key, 'inputs')
        try:
            y = _number(r['value'])
            if key in known and abs(y-known[key]) > tol:
                flag(key, 'output')
        except (TypeError, KeyError, ValueError, OverflowError):
            flag(key, 'output')
    for key in wanted.keys()-seen.keys():
        flag(key, 'missing')
    return {k: sorted(errors[k]) for k in sorted(errors)}


def indices(fa, fb, fc, *, independent, resamples=0, seed=11):
    """C replaces j in A with B's j. fc maps each name to an aligned vector.

    Only use row bootstrap for independent random base rows. Point estimates
    use pooled population variance and center the first-order estimator.
    """
    if independent is not True:
        raise ValueError("use independent drivers or a dependence-aware analysis")
    a, b = np.asarray(fa, float), np.asarray(fb, float)
    keys = list(fc)
    if not keys or a.ndim != 1 or len(a)<2 or b.shape != a.shape:
        raise ValueError("expected aligned one-dimensional outputs")
    if any(np.shape(fc[k]) != a.shape for k in keys):
        raise ValueError("one aligned output vector per hybrid required")
    c = np.column_stack([np.asarray(fc[k], float) for k in keys])
    if c.shape != (len(a), len(keys)) or not np.isfinite(np.column_stack([a,b,c])).all():
        raise ValueError("invalid output block")
    if np.ptp(np.r_[a,b]) == 0:
        raise ValueError("constant output, variance fractions undefined")

    def estimate(x, y, z):
        both = np.r_[x,y]
        v = np.var(both)
        if v <= 0 or not np.isfinite(v) or np.ptp(both) == 0:
            raise ValueError("undefined variance, increase the design or inspect output")
        first = np.mean((y-both.mean())[:, None]*(z-x[:, None]), axis=0)/v
        total = np.mean((x[:, None]-z)**2, axis=0)/(2*v)
        result = np.stack([first,total])
        if not np.isfinite(result).all():
            raise ValueError("nonfinite sensitivity estimate")
        return result

    point = estimate(a,b,c)
    effects = {k: dict(first=float(point[0,j]), total=float(point[1,j])) for j,k in enumerate(keys)}
    result = dict(n=len(a), variance=float(np.var(np.r_[a,b])), effects=effects)
    if not resamples:
        return result
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(_size(resamples, 2)):
        ids = rng.integers(len(a), size=len(a))
        draws.append(estimate(a[ids], b[ids], c[ids]))
    draws = np.array(draws)
    def band(values):
        return np.quantile(values,[.025,.975]).tolist()
    for j,k in enumerate(keys):
        effects[k].update(first_ci=band(draws[:,0,j]), total_ci=band(draws[:,1,j]))
    result.update(resamples=resamples, bootstrap_seed=seed, contrasts=[
        dict(left=keys[i], right=keys[j], total_difference=float(point[1,i]-point[1,j]),
             ci=band(draws[:,1,i]-draws[:,1,j]))
        for i,j in combinations(range(len(keys)),2)])
    return result


def archive(a, b, names, records, *, independent, resamples=0, seed=11):
    """Check against trusted bases, align by ID and score the archived outputs."""
    names, records = list(names), list(records)
    bad = audit(design(a,b,names), records)
    if bad:
        raise ValueError(f"invalid archive ({len(bad)} IDs), first issues: {list(bad.items())[:5]}")
    value = {r['id']: float(r['value']) for r in records}
    def block(label):
        return [value[f"{label}:{i}"] for i in range(len(a))]
    return indices(block('A'), block('B'), {k:block(f'C{j}') for j,k in enumerate(names)},
                   independent=independent, resamples=resamples, seed=seed)


def sobol(model, bounds, *, independent, n=2048, seed=11, resamples=300, save=None):
    """Independent uniform ranges. Pass a list as save to retain all evaluations."""
    if independent is not True:
        raise ValueError("column swaps need independent inputs")
    box = _box(bounds)
    n = _size(n, 2)
    rng = np.random.default_rng(seed)
    lo, hi = np.array(list(box.values())).T
    a,b = rng.uniform(lo,hi,size=(2,n,len(box)))
    if save is not None and (not isinstance(save, list) or save):
        raise ValueError("provide an empty list to save runs")
    blocks = {key:[] for key in ['A','B',*[f'C{j}' for j in range(len(box))]]}
    for r in design(a,b,box):
        try:
            y = _evaluate(model,r['inputs'])
        except ValueError as exc:
            raise ValueError(f"run {r['id']}: {exc}") from exc
        blocks[r['id'].split(':')[0]].append(y)
        if save is not None:
            save.append(dict(**r, value=y))
    out = indices(blocks['A'],blocks['B'],{k:blocks[f'C{j}'] for j,k in enumerate(box)},
                  independent=True, resamples=resamples, seed=seed+1)
    out.update(seed=seed, bounds=box, evaluations=n*(len(box)+2))
    return out
