"""Check archived hybrids and both Sobol conventions by exact enumeration."""
from itertools import product
from statistics import mean


def hybrid(a, b, j):
    """Start with a, then replace input j with its value in b."""
    return a[:j] + (b[j],) + a[j+1:]


def audit(inputs, runs):
    """Return the expected run IDs that are missing, duplicated or mismatched."""
    expected = {(row, j): hybrid(a, b, j)
                for row, (a, b) in inputs.items() for j in range(len(a))}
    seen = set()
    suspect = set()
    for run_id, saved in runs:
        if run_id in seen or expected.get(run_id) != saved:
            suspect.add(run_id)
        seen.add(run_id)
    return suspect | (expected.keys() - seen)


def f(p):
    x, y, _ = p
    return x + x*y


def estimates(outputs, variance):
    first = mean(b*(c-a) for a, b, c in outputs) / variance
    total = mean((a-c)**2 for a, b, c in outputs) / (2*variance)
    return first, total


points = list(product((-1, 1), repeat=3))
inputs = dict(enumerate(product(points, repeat=2)))
variance = mean(f(p)**2 for p in points) - mean(map(f, points))**2
for j, expected in enumerate(((0.5, 1), (0, 0.5), (0, 0))):
    outputs = [(f(a), f(b), f(hybrid(a, b, j))) for a, b in inputs.values()]
    assert estimates(outputs, variance) == expected
    reversed_only = estimates([(b, a, c) for a, b, c in outputs], variance)
    assert reversed_only == (1 - expected[1], 1 - expected[0])
    mirrored = [(f(b), f(a), f(hybrid(b, a, j))) for a, b in inputs.values()]
    assert estimates(mirrored, variance) == expected
    if j == 2:
        assert all(a == c for a, _, c in outputs)
    print(j, expected, "formulas reversed alone", reversed_only)

# A spare-column check can pass even when a different hybrid is wrong.
row = {17: ((2, 3, 5), (7, 11, 13))}
valid = [((17, 0), (7, 3, 5)), ((17, 1), (2, 11, 5)), ((17, 2), (2, 3, 13))]
assert not audit(row, reversed(valid))
bad = [valid[0], ((17, 1), (7, 11, 5)), valid[2]]
assert f(bad[2][1]) == f(row[17][0])
assert audit(row, bad) == {(17, 1)}
assert audit(row, valid[:-1] + [valid[0]]) == {(17, 0), (17, 2)}
print("The spare check passed. The input audit caught the extra swap and broken IDs.")

# Fixed illustrative counts. The rule includes equality.
counts = [62, 60, 57]
assert [n - 60 for n in counts] == [2, 0, -3]
assert [n >= 60 for n in counts] == [True, True, False]
print("At least 60 of 100. Margins +2, 0 and -3 give yes, yes and no.")
