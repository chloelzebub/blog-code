"""Joint simulation, target weighting and repeated measured outcomes."""
from collections import defaultdict
from math import isfinite, fsum
import numpy as np
from scipy.special import ndtri
from scipy.stats import qmc


def draw(n, medians, log_sd, corr, seed, *, method='random'):
    """Joint lognormal draws. The correlation matrix is on natural log scale."""
    m,s,c=(np.asarray(a,float) for a in (medians,log_sd,corr))
    d=m.size
    if (not isinstance(n,(int,np.integer)) or n<=0 or not d or m.shape!=(d,) or s.shape!=(d,)
            or c.shape!=(d,d) or not all(np.isfinite(a).all() for a in (m,s,c))
            or np.any(m<=0) or np.any(s<=0)):
        raise ValueError("need a positive size, positive finite medians and log SDs, and a square correlation matrix")
    if not np.allclose(c,c.T,atol=1e-12,rtol=0) or not np.allclose(np.diag(c),1,atol=1e-12,rtol=0):
        raise ValueError("correlations must be symmetric with diagonal one")
    values,vectors=np.linalg.eigh((c+c.T)/2)
    if values.min() < -1e-12:
        raise ValueError("correlations are not positive semidefinite")
    if method=='random':
        z=np.random.default_rng(seed).normal(size=(n,d))
    else:
        if method=='sobol':
            if int(n)&(int(n)-1):
                raise ValueError("use a power of two for Sobol")
            u=qmc.Sobol(d,scramble=True,seed=seed).random_base2(int(n).bit_length()-1)
        elif method=='lhs':
            u=qmc.LatinHypercube(d,scramble=True,seed=seed).random(n)
        elif method=='halton':
            u=qmc.Halton(d,scramble=True,seed=seed).random(n)
        else:
            raise ValueError("choose random, lhs, halton or sobol")
        if (u<=0).any() or (u>=1).any():
            raise ValueError("normal quantile at design boundary, try another seed")
        z=ndtri(u)
    # Symmetric square root also works at exact linear dependence.
    root=(vectors*np.sqrt(np.maximum(values,0)))@vectors.T
    with np.errstate(over='ignore',under='ignore'):
        sample=np.exp(np.log(m)+s*(z@root))
    if not np.isfinite(sample).all() or (sample<=0).any():
        raise ValueError("transformation outside finite positive support")
    return sample


def describe(sample,weights=None):
    """Moment and correlation diagnostics, on original and log scales."""
    x=np.asarray(sample,float)
    if x.ndim!=2 or not x.size or not np.isfinite(x).all() or np.any(x<=0):
        raise ValueError("need a finite positive matrix")
    w=_weights(weights if weights is not None else np.ones(len(x)))
    if len(w)!=len(x):
        raise ValueError("one weight per row")
    z=np.log(x)
    centered=z-w@z
    cov=(centered.T*w)@centered
    sd=np.sqrt(np.diag(cov))
    denom=np.outer(sd,sd)
    if np.any(denom==0):
        raise ValueError("undefined correlation for constant log input")
    return dict(mean=(w@x).tolist(),log_mean=(w@z).tolist(),log_sd=sd.tolist(),
                log_corr=(cov/denom).tolist(),ess=float(1/(w@w)),max_weight=float(w.max()))


def _weights(values):
    w=np.asarray(values,float)
    if w.ndim!=1 or not w.size or not np.isfinite(w).all() or w.min()<0 or w.max()==0:
        raise ValueError("weights must be finite, nonnegative with positive sum")
    w=w/w.max()
    return w/w.sum()


def quantile(values,weights,p):
    """Left inverse of weighted empirical CDF, ignoring zero-weight observations."""
    x=np.asarray(values,float)
    w=_weights(weights)
    if x.shape!=w.shape or not np.isfinite(x).all() or not 0<=p<=1:
        raise ValueError("invalid quantile data or probability")
    order=np.argsort(x)
    order=order[w[order]>0]
    c=np.cumsum(w[order].astype(np.longdouble))
    threshold=np.longdouble(p)*c[-1] - 4*np.finfo(float).eps
    return float(x[order[min(np.searchsorted(c,threshold),len(order)-1)]])


def evaluate(records, mix, *, visits=(0,1,2), ratios=(.6,.6), inclusive=True):
    """Complete histories, target group weights, and joint endpoint on measured values.

    Records are (id, group, visit, value). First specified visit is the baseline.
    """
    visits,ratios=tuple(visits),np.asarray(ratios,float)
    if (len(visits)<2 or len(set(visits))!=len(visits) or ratios.shape!=(len(visits)-1,)
            or np.any(ratios<0) or not np.isfinite(ratios).all()):
        raise ValueError("use unique visits and one nonnegative ratio per follow-up")
    shares={g:float(t) for g,t in mix.items()}
    if (not all(isfinite(t) and t>=0 for t in shares.values())
            or abs(fsum(shares.values())-1)>1e-12):
        raise ValueError("target proportions must be nonnegative and sum to one")
    histories=defaultdict(dict)
    group={}
    for sid,g,t,y in records:
        if sid is None or sid=='' or t not in visits or g not in shares:
            raise ValueError("unknown ID, visit or group")
        if sid in group and group[sid]!=g:
            raise ValueError(f"conflicting group for {sid}")
        if t in histories[sid]:
            raise ValueError(f"duplicate visit for {sid}")
        group[sid]=g
        histories[sid][t]=float('nan') if y is None else float(y)
    reasons={}
    members={g:[] for g in shares}
    for sid,row in histories.items():
        if len(row)!=len(visits):
            reasons[sid]='incomplete'
        elif not all(isfinite(y) for y in row.values()):
            reasons[sid]='nonfinite'
        elif row[visits[0]]<=0:
            reasons[sid]='nonpositive baseline'
        else:
            members[group[sid]].append(sid)
    if any(t>0 and not members[g] for g,t in shares.items()):
        raise ValueError("positive target group has no eligible subjects")
    weights={sid:shares[g]/len(ids) for g,ids in members.items() for sid in ids}
    rows=[]
    for sid,w in weights.items():
        y=np.array([histories[sid][t] for t in visits])
        hits=y[1:]<=ratios*y[0] if inclusive else y[1:]<ratios*y[0]
        rows.append(dict(id=sid,group=group[sid],weight=w,all_hits=bool(hits.all()),
                         no_hits=bool(not hits.any()),last=float(y[-1])))
    groups={g:dict(n=len(ids),share=shares[g],responders=0,nonresponders=0) for g,ids in members.items()}
    for r in rows:
        groups[r['group']]['responders']+=int(r['all_hits'])
        groups[r['group']]['nonresponders']+=int(r['no_hits'])
    w=_weights(list(weights.values()))
    return dict(n=len(weights),excluded=sorted(reasons),reasons=reasons,weights=weights,
                ess=float(1/(w@w)),max_weight=float(w.max()),groups=groups,
                all_hits=fsum(r['weight'] for r in rows if r['all_hits']),
                no_hits=fsum(r['weight'] for r in rows if r['no_hits']),
                q90=quantile([r['last'] for r in rows],w,.9),subjects=rows)


def demo(dest,seed=47,n=1024,method='lhs',plot=False):
    """Illustrative cohort with dependent clearance and volume, same subject across visits."""
    from pathlib import Path
    import csv,json
    out=Path(dest)
    out.mkdir(parents=True)
    corr=[[1,.7],[.7,1]]
    x=draw(n,[1,5],[.38,.25],corr,seed,method=method)
    cl,v=x.T
    kel=cl/v
    records=[]
    for i in range(n):
        for t in [0,2,6]:
            records.append((i,'A' if cl[i]<1 else 'B',t,12/v[i]*np.exp(-t*kel[i])))
    mix={'A':.25,'B':.75}
    result=evaluate(records,mix,visits=[0,2,6],ratios=[.7,.35])
    weights=[result['weights'][i] for i in range(n)]
    summary=dict(seed=seed,candidates=n,method=method,inputs=['CL (L/h)','V (L)'],medians=[1,5],
                 log_sd=[.38,.25],log_corr=corr,visits_h=[0,2,6],ratios=[.7,.35],
                 mix=mix,before=describe(x),after=describe(x,weights),
                 **{k:v for k,v in result.items() if k not in ('subjects','weights')})
    (out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    with (out/'subjects.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['id','CL','V','ke','group','weight','all_hits','no_hits','last'])
        for row in result['subjects']:
            i=row['id']
            writer.writerow([i,cl[i],v[i],kel[i],row['group'],weights[i],
                             row['all_hits'],row['no_hits'],row['last']])
    if plot:
        import matplotlib.pyplot as plt
        fig,axes=plt.subplots(1,2,figsize=(9,3.5),layout='constrained')
        axes[0].scatter(cl,v,s=6,alpha=.45,color='#176351')
        axes[0].set(xlabel='Clearance (L/h)',ylabel='Volume (L)',title='Candidate population')
        for label,w in [('Original',np.full(n,1/n)),('Target mix',weights)]:
            axes[1].hist(kel,weights=w,bins=22,histtype='step',lw=2,label=label)
        axes[1].set(xlabel='Elimination rate (1/h)',ylabel='Fraction',title='Before and after weighting')
        axes[1].legend()
        fig.savefig(out/'population.svg')
        plt.close(fig)
    return summary


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output')
    p.add_argument('--plot',action='store_true')
    p.add_argument('--seed',type=int,default=47)
    p.add_argument('--n',type=int,default=1024)
    p.add_argument('--method',choices=['random','lhs','sobol','halton'],default='lhs')
    a=p.parse_args()
    r=demo(a.output,a.seed,a.n,a.method,a.plot)
    print('Eligible',r['n'],'effective size',r['ess'],'all visits',r['all_hits'])
