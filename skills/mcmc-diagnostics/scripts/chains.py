"""Diagnostics for a scalar quantity, shape (chain, retained draw). NumPy and SciPy."""
import numpy as np
from scipy.special import ndtri
from scipy.stats import rankdata


def _split(x):
    h = x.shape[1] // 2
    return np.concatenate((x[:, :h], x[:, -h:]))


def _scores(x):
    ranks = rankdata(x, method="average").reshape(x.shape)
    return ndtri((ranks - 3/8) / (ranks.size + 1/4))


def _rhat(z):
    n = z.shape[1]
    within = z.var(axis=1, ddof=1).mean()
    if within == 0:
        return None
    return float(np.sqrt((n-1)/n + z.mean(axis=1).var(ddof=1)/within))


def _ess(z):
    """Biased FFT autocovariances, multi-chain variance, Geyer positive monotone pairs."""
    m, n = z.shape
    centered = z - z.mean(axis=1, keepdims=True)
    spectrum = np.fft.rfft(centered, n=2*n, axis=1)
    ac = np.fft.irfft(abs(spectrum)**2, n=2*n, axis=1)[:, :n].mean(axis=0) / n
    within = ac[0]*n/(n-1)
    var_plus = ac[0] + z.mean(axis=1).var(ddof=1)
    if var_plus <= 0 or within <= 0:
        return None
    rho = 1 - (within-ac)/var_plus
    rho[0] = 1.
    paired = rho[:2*(n//2)].reshape(-1,2).sum(axis=1)
    stop = np.flatnonzero(paired <= 0)
    if len(stop):
        paired = paired[:stop[0]]
    if not len(paired):
        return None
    tau = -1 + 2*np.minimum.accumulate(paired).sum()
    return float(m*n/max(tau, 1/np.log10(m*n)))


def diagnose(draws, prior_sd=None, *, divergences=None, depth_hits=None, accepted=None,
             min_ess=400, max_rhat=1.01):
    """Screen one scalar, including a derived endpoint. Counts refer to retained draws."""
    x = np.asarray(draws, dtype=float)
    if x.ndim != 2 or x.shape[0] < 2 or x.shape[1] < 8 or not np.isfinite(x).all():
        raise ValueError("need >=2 complete chains with >=8 finite retained draws each")
    if not (np.isfinite(min_ess) and min_ess > 0 and np.isfinite(max_rhat) and max_rhat >= 1):
        raise ValueError("invalid thresholds")
    if prior_sd is not None and (not np.isfinite(prior_sd) or prior_sd <= 0):
        raise ValueError("supply a positive prior SD on the same scale")
    issues = []
    if len(x) < 4:
        issues.append("fewer than four chains")
    if np.any(np.ptp(x,axis=1)==0):
        issues.append("constant chain")
    for key,count in [('divergences',divergences),('depth hits',depth_hits),('accepted',accepted)]:
        if count is None:
            continue
        if not isinstance(count,(int,np.integer)) or not 0 <= count <= x.size:
            raise ValueError("invalid retained "+key+" count")
        if key != 'accepted' and count:
            issues.append(key)
    s = _split(x)
    z = _scores(s)
    center = _rhat(z)
    folded = _rhat(_scores(abs(s-np.median(s))))
    worst = None if None in (center,folded) else max(center,folded)
    bulk = _ess(z)
    lower, upper = np.quantile(x,[.05,.95])
    ends = [_ess((s <= v).astype(float)) for v in (lower,upper)]
    tail = None if None in ends else min(ends)
    if worst is None or worst > max_rhat:
        issues.append("R-hat unavailable or high")
    for name,value in [('bulk',bulk),('tail',tail)]:
        if value is None or value < min_ess:
            issues.append(name+" ESS unavailable or low")
    return dict(chains=len(x), draws_per_chain=x.shape[1], split_draws=s.size,
                rank_rhat=center, folded_rhat=folded, rhat=worst,
                bulk_ess=bulk, ess05=ends[0], ess95=ends[1], tail_ess=tail,
                contraction=None if prior_sd is None else float(1-x.var(ddof=1)/prior_sd**2),
                divergences=None if divergences is None else int(divergences),
                depth_hits=None if depth_hits is None else int(depth_hits),
                acceptance=None if accepted is None else float(accepted/x.size),
                hold=bool(issues), issues=issues)


def load_csv(path):
    """Wide CSV, chain/draw keys and any number of scalar parameters."""
    import csv
    with open(path,newline='',encoding='utf-8-sig') as f:
        reader=csv.DictReader(f)
        cols=reader.fieldnames or []
        if len(set(cols))!=len(cols) or not {'chain','draw'} <= set(cols) or len(cols)<3:
            raise ValueError("need unique headings chain,draw and at least one quantity")
        data={}
        for r in reader:
            if None in r or any(v is None or not v.strip() for v in r.values()):
                raise ValueError("ragged or missing data")
            row=data.setdefault(r['chain'],{})
            i=int(r['draw'])
            if i in row:
                raise ValueError("duplicate chain/draw")
            row[i]=r
    if not data:
        raise ValueError("no draws")
    ids=sorted(next(iter(data.values())))
    if any(sorted(r)!=ids for r in data.values()):
        raise ValueError("unequal draw IDs across chains")
    return {k:np.array([[float(row[t][k]) for t in ids] for row in data.values()])
            for k in cols if k not in ('chain','draw')}


def report(columns, dest, *, priors=None, plot=False, **kwargs):
    """Write a diagnostic table and optional traces and rank histograms."""
    import csv,json
    from pathlib import Path
    priors=priors or {}
    if not columns or set(priors)-set(columns):
        raise ValueError("empty table or unknown prior name")
    rows={k:diagnose(x,priors.get(k),**kwargs) for k,x in columns.items()}
    out=Path(dest)
    out.mkdir(parents=True)
    (out/'diagnostics.json').write_text(json.dumps(rows,indent=2,allow_nan=False)+'\n')
    with (out/'diagnostics.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['quantity',*next(iter(rows.values()))])
        w.writeheader()
        for k,row in rows.items():
            w.writerow(dict(row,quantity=k,issues=', '.join(row['issues'])))
    if plot:
        import matplotlib.pyplot as plt
        fig,axes=plt.subplots(len(rows),2,squeeze=False,figsize=(10,2.8*len(rows)),layout='constrained')
        for (name,x),(trace,hist) in zip(columns.items(),axes):
            x=np.asarray(x)
            ranks=rankdata(x).reshape(x.shape)/x.size
            for j,line in enumerate(x):
                trace.plot(line,lw=.65,alpha=.7)
                hist.hist(ranks[j],bins=np.linspace(0,1,16),histtype='step',lw=1.5,label=str(j+1))
            trace.set(title=name+'   ·   '+('hold' if rows[name]['hold'] else 'screen clear'),xlabel='Retained draw')
            hist.set(title='Ranks by chain',xlabel='Pooled rank fraction',ylabel='Count')
        fig.savefig(out/'traces.svg')
        plt.close(fig)
    return rows


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output')
    parser.add_argument('--csv')
    parser.add_argument('--plot',action='store_true')
    parser.add_argument('--divergences',type=int)
    parser.add_argument('--depth-hits',type=int)
    args=parser.parse_args()
    if args.csv:
        values=load_csv(args.csv)
    else:
        rng=np.random.default_rng(47)
        x=rng.normal(size=(4,800))
        values={'Matched draws':x,'Unequal spread':x*np.array([1,1,3,3])[:,None]}
    results=report(values,args.output,plot=args.plot,divergences=args.divergences,depth_hits=args.depth_hits)
    for k,r in results.items():
        print(k,r['rhat'],r['issues'])
