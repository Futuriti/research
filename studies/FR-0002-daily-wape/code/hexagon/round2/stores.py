"""Training only. Diagnostic of the feasibility constraint within stores."""
from common import *
from hexagon.sensitivity import two_orders,fixed

def main():
    ok=S==0
    y=Y.astype('d')
    totals=np.stack([np.bincount(T,weights=v) for v in (ok*y).T],axis=1)
    assert np.array_equal(np.unique(T),np.arange(898))
    use=ok & (totals[T]>0)
    active=use.any(1)&(np.where(use,y,0).max(1)>np.where(use,totals[T],np.inf).min(1))
    out=dict(positive_days=int((totals>0).sum()),zero_days=int((totals==0).sum()),
             omitted_rows=int((ok&~use).sum()),series=int(use.any(1).sum()),
             binding=int(active.sum()),stores=int(len(np.unique(T[active]))))
    tightened=checked=0
    reductions=[]
    for i in np.flatnonzero(active):
        x=np.sort(y[i,use[i]])
        d=np.sort(totals[T[i],use[i]])
        ref=x[(len(x)-1)//2]
        bound,z,r=two_orders(x,ref,d)
        # Relax y <= d, so the two extreme orders need no eligibility check.
        w=1/d
        def regret(weights):
            c=weights.cumsum()
            q=x[np.searchsorted(c,c[-1]/2)]
            return float(((abs(x-ref)-abs(x-q))*weights).mean())
        outer=max(regret(w),regret(w[::-1]))
        assert outer>=bound-1e-12
        if checked<100:
            assert abs(fixed(x,ref,d)-bound)<1e-12
            checked+=1
        if outer>bound+1e-12:
            tightened+=1
            reductions.append(100*(outer-bound))
    out.update(tighter=tightened,checked=checked,
               affected_percent=100*tightened/out['series'],
               decrease_pp_quartiles=np.quantile(reductions,[.25,.5,.75]).tolist())
    print(out)
    save(Path(__file__).with_name('stores.json'),out)
if __name__=='__main__':main()
