"""Local sensitivity geometry and bounded likelihood profiling. NumPy and SciPy."""
from itertools import combinations
import numpy as np
from scipy.optimize import minimize, brentq


def geometry(predict, theta, sd, *, step=1e-4, rtol=1e-7, zero_tol=1e-9, subsets=False):
    """Central log steps, known observation SDs, column-normalized SVD."""
    x=np.asarray(theta,float)
    scale=np.asarray(sd,float)
    if (x.ndim!=1 or not x.size or not np.isfinite(x).all() or np.any(x<=0)
            or not 0<step<1 or not 0<rtol<1 or not 0<=zero_tol<np.inf):
        raise ValueError("positive finite parameter vector and valid tolerances required")
    y=np.asarray(predict(x.copy()),float)
    if (y.ndim!=1 or not y.size or not np.isfinite(y).all() or scale.shape!=y.shape
            or not np.isfinite(scale).all() or np.any(scale<=0)):
        raise ValueError("need a finite vector and matching positive SDs")

    def diff(h):
        cols=[]
        for j in range(len(x)):
            pair=[]
            for sign in (1,-1):
                p=x.copy()
                p[j]*=np.exp(sign*h)
                val=np.array(predict(p),dtype=float,copy=True)
                if val.shape!=y.shape or not np.isfinite(val).all():
                    raise ValueError(f"invalid prediction at parameter {j}")
                pair.append(val)
            cols.append((pair[0]-pair[1])/(2*h*scale))
        return np.column_stack(cols)

    coarse, fine=diff(step),diff(step/2)
    mat=(4*fine-coarse)/3
    norms=np.linalg.norm(mat,axis=0)
    normalized=np.divide(mat,norms,where=norms>zero_tol,out=np.zeros_like(mat))

    def summarize(cols):
        a=normalized[:,list(cols)]
        singular=np.linalg.svd(a,compute_uv=False)
        rank=int(np.sum(singular>rtol*singular[0]))
        deficient=rank<len(cols)
        return dict(columns=list(cols),rank=rank,singular_values=singular.tolist(),
                    gamma=float('inf') if deficient else float(1/singular[-1]))

    result=summarize(range(len(x)))
    result.update(matrix=mat.tolist(),column_norms=norms.tolist(),
                  zero=np.flatnonzero(norms<=zero_tol).tolist(),step=step,
                  max_step_difference=float(np.max(abs(fine-coarse))),rtol=rtol,zero_tol=zero_tol)
    if subsets is True:
        if len(x)>10:
            raise ValueError("specify subsets explicitly above ten parameters")
        subsets=[c for n in range(2,len(x)+1) for c in combinations(range(len(x)),n)]
    if subsets is not False:
        checked=[]
        for c in subsets:
            if not c or len(set(c))!=len(c) or any(j<0 or j>=len(x) for j in c):
                raise ValueError("invalid subset")
            checked.append(summarize(c))
        result['subsets']=checked
    return result


def profile(loss, bounds, j, grid, delta=3.84, *, starts=5, seed=91, xtol=1e-7):
    """Grid profile of a finite -2 log likelihood with multi-start bounded refits."""
    limits=np.asarray(bounds,float)
    g=np.asarray(grid,float)
    if (limits.ndim!=2 or limits.shape[1]!=2 or not np.isfinite(limits).all()
            or np.any(limits[:,1]<=limits[:,0]) or not 0<=j<len(limits)):
        raise ValueError("invalid bounds or parameter")
    if (g.ndim!=1 or g.size<2 or not np.isfinite(g).all() or not np.all(np.diff(g)>0)
            or g[0]<limits[j,0] or g[-1]>limits[j,1] or not 0<delta<np.inf
            or not 0<xtol<np.inf or not isinstance(starts,int) or starts<2):
        raise ValueError("need a sorted in-bounds grid, positive threshold and >=2 starts")
    lo,hi=limits.T
    seeds=np.random.default_rng(seed).uniform(.05,.95,(starts,len(lo)))
    seeds[0],seeds[1]=.2,.8
    if starts>=3:
        seeds[2]=.5
    failed=0
    calls=0

    def objective(p):
        nonlocal calls
        calls+=1
        value=float(loss(p.copy()))
        if not np.isfinite(value):
            raise ValueError(f"nonfinite loss at {p}")
        return value

    def refit(fixed=None,extra=()):
        nonlocal failed
        mask=np.ones(len(lo),bool)
        if fixed is not None:
            mask[j]=False
        def expand(u):
            p=lo.copy()
            p[mask]+=u*(hi-lo)[mask]
            if fixed is not None:
                p[j]=fixed
            return p
        if not mask.any():
            p=expand(np.empty(0))
            return objective(p),p
        candidates=[]
        initial=[s[mask] for s in seeds]
        initial.extend(((p-lo)/(hi-lo))[mask] for p in extra)
        for start in initial:
            res=minimize(lambda u:objective(expand(u)),start,method="L-BFGS-B",
                         bounds=[(0.,1.)]*mask.sum(),
                         options={'ftol':1e-13,'gtol':1e-9,'maxiter':1000,'maxls':50})
            if res.success and np.isfinite(res.fun):
                candidates.append((float(res.fun),expand(res.x)))
            else:
                failed+=1
        if not candidates:
            raise RuntimeError(f"all optimizations failed at {fixed}")
        return min(candidates,key=lambda r:r[0])

    best,opt=refit()
    saved={}
    def fixed(x):
        x=float(x)
        if x not in saved:
            saved[x]=refit(x,[opt])
        return saved[x][0]
    values=np.array([fixed(x) for x in g])
    if values.min()<best:
        v,p=min(saved.values(),key=lambda r:r[0])
        best,opt=min([(v,p),refit(extra=[p])],key=lambda r:r[0])
    if g[0]<opt[j]<g[-1]:
        k=float(opt[j])
        if fixed(k)>best+1e-6:
            raise RuntimeError("profile failed to reproduce optimum")
        if fixed(k)>best:
            saved[k]=(best,opt.copy())
    nodes=sorted(saved)
    def residual(x):
        value=fixed(x)
        if value < best-1e-6:
            raise RuntimeError("profile improved optimum, increase starts and rerun")
        return value-best-delta
    spans=[]
    left=nodes[0] if residual(nodes[0])<=0 else None
    for x,y in zip(nodes,nodes[1:]):
        if (residual(x)<=0)!=(residual(y)<=0):
            root=float(brentq(residual,x,y,xtol=xtol))
            if left is None:
                left=root
            else:
                spans.append([left,root])
                left=None
    if left is not None:
        spans.append([left,nodes[-1]])
    flags=[[bool(a==g[0] and residual(a)<-1e-8),bool(b==g[-1] and residual(b)<-1e-8)]
           for a,b in spans]
    return dict(best=best,optimum=opt.tolist(),grid=g.tolist(),index=int(j),delta=delta,
                profile=np.maximum(values-best,0).tolist(),intervals=spans,clipped=flags,
                refits=[saved[float(x)][1].tolist() for x in g],failed_starts=failed,
                evaluations=calls,seed=seed,starts=starts,bounds=limits.tolist())


def report(local, curves, dest, *, plot=False):
    """Export the local matrix, metadata and profiles. Infinite gamma is recorded as 'inf'."""
    import json
    from pathlib import Path
    out=Path(dest)
    out.mkdir(parents=True)
    def encode(v):
        if isinstance(v,dict):
            return {k:encode(x) for k,x in v.items()}
        if isinstance(v,list):
            return [encode(x) for x in v]
        return 'inf' if isinstance(v,float) and np.isinf(v) else v
    (out/'audit.json').write_text(json.dumps(encode(dict(local=local,curves=curves)),indent=2,allow_nan=False)+'\n')
    np.savetxt(out/'matrix.csv',local['matrix'],delimiter=',')
    for k,c in enumerate(curves):
        np.savetxt(out/f'profile-{k}.csv',np.column_stack((c['grid'],c['profile'])),
                   delimiter=',',header='parameter,change_in_loss',comments='')
    if plot:
        import matplotlib.pyplot as plt
        fig,axes=plt.subplots(1,len(curves)+1,figsize=(4.8*(1+len(curves)),3.6),squeeze=False,layout='constrained')
        ax=axes[0,0]
        ax.bar(np.arange(len(local['singular_values'])),local['singular_values'],color='#196757')
        ax.set(title=f"Normalized columns   ·   rank {local['rank']}",xlabel='Index',ylabel='Singular value')
        for a,c in zip(axes[0,1:],curves):
            a.plot(c['grid'],c['profile'],'.-',color='#196757')
            a.axhline(c['delta'],ls='--',color='#ab4825')
            for low,high in c['intervals']:
                a.axvspan(low,high,alpha=.12,color='#196757')
            a.set(title=f"Parameter {c['index']}   ·   refitted",xlabel='Fixed value',ylabel='Change in −2 log likelihood')
        fig.savefig(out/'profiles.svg')
        plt.close(fig)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output')
    parser.add_argument('--plot',action='store_true')
    args=parser.parse_args()
    def response(p):
        return np.array([(p[0]-3)**2,p[0]+p[1]])
    local=geometry(response,[1.,5.],[1.,2.],subsets=True)
    def loss(p):
        return np.sum(((response(p)-[4,6])/[1,2])**2)
    curve=profile(loss,[(.1,5.9),(0,8)],0,np.linspace(.1,5.9,61))
    report(local,[curve],args.output,plot=args.plot)
    print("Local rank",local['rank'],"intervals",curve['intervals'])
