"""Reproduce the training-panel diagnostic. Run from F3 after prepare.py."""
import itertools, json, os
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np

def envelope(y,m,L,U):
    v=np.unique(y)
    delta=abs(m-y)-abs(v[:,None]-y)
    return (np.maximum(delta,0)/np.maximum(L,y)+np.minimum(delta,0)/U).mean(1).max()

def fixed(y,m,den):
    v=np.unique(y)
    delta=abs(m-y)-abs(v[:,None]-y)
    ordered=np.sort(den)
    if min(den)>=max(y):
        return (np.sort(delta,axis=1)[:,::-1]/ordered).mean(1).max()
    # Each next denominator receives the largest feasible unused gain.
    vals=[]
    for row in delta:
        available=np.ones(len(y),bool)
        total=0.
        for d in ordered:
            mask=available & (y<=d)
            assert mask.any()
            j=np.argmax(np.where(mask,row,-np.inf))
            available[j]=False
            total+=row[j]/d
        vals.append(total/len(y))
    return max(vals)

def two_orders(y,m,den):
    """Two assignments, piecewise-linear regrets and a minimax decision."""
    x=np.sort(y)
    d=np.sort(den)
    assert (x<=d).all() and (d>0).all()
    n=len(x)
    w=1/d
    plus=np.empty(n)
    stack=[]
    k=0
    for j in range(n):
        while k<n and x[k]<=d[j]:
            stack.append(k)
            k+=1
        plus[stack.pop()]=w[j]
    r=[]
    at_m=[]
    med=[]
    for weights in (w,plus):
        sw=weights.cumsum()
        h=np.searchsorted(sw,sw[-1]/2)
        med.append(h)
        best=(abs(x-x[h])*weights).mean()
        at_m.append((abs(x-m)*weights).mean()-best)
        slopes=(2*sw[:-1]-sw[-1])/n
        r.append(((x-x[0])*weights).mean()-best+np.r_[0,np.cumsum(slopes*np.diff(x))])
    lo,hi=med
    assert x[lo]<=x[hi] or np.isclose(r[0][hi],0,atol=1e-14)
    if hi<=lo or r[1][lo]<=1e-14:
        z=x[lo]
        value=0.
    else:
        gaps=r[0]-r[1]
        gaps[hi]=max(0,gaps[hi])
        j=lo+1
        while j<hi and gaps[j]<0:
            j+=1
        t=-gaps[j-1]/(gaps[j]-gaps[j-1])
        z=x[j-1]+t*(x[j]-x[j-1])
        value=r[0][j-1]+t*(r[0][j]-r[0][j-1])
    return max(at_m),z,value

def test_small():
    n=0
    for ys in itertools.combinations_with_replacement([0.,1.,2.,4.],4):
        y=np.array(ys)
        for m in [0.,1.5,2.,4.]:
            grid=np.array(list(itertools.product(*[(max(2,t),5.) for t in y])))
            loss=(abs(y[:,None]-np.unique(y))/grid[:,:,None]).mean(1)
            exact=((abs(m-y)/grid).mean(1)-loss.min(1)).max()
            assert abs(envelope(y,m,2,5)-exact)<1e-12
            den=np.maximum(y,[1.,2.,3.,5.])
            feasible=np.array([p for p in itertools.permutations(den) if (p>=y).all()])
            loss=(abs(y[:,None]-np.unique(y))/feasible[:,:,None]).mean(1)
            exact=((abs(m-y)/feasible).mean(1)-loss.min(1)).max()
            assert abs(fixed(y,m,den)-exact)<1e-12
            actual,z,r=two_orders(y,m,den)
            assert abs(actual-exact)<1e-12
            all_r=((abs(z-y)/feasible).mean(1)-loss.min(1))
            assert abs(all_r.max()-r)<1e-12
            active=feasible[abs(all_r-r)<1e-12]
            assert ((2*(y<z)-1)/active).mean(1).min()<=1e-12
            assert ((2*(y<=z)-1)/active).mean(1).max()>=-1e-12
            n+=1
    return n

def main():
    result={'small_checks':test_small()}
    y=np.load('data/sale_amount.npy').astype('d')
    ok=np.load('data/stock_hour6_22_cnt.npy')==0
    D=(y*ok).sum(0)
    assert D.min()>y.max()
    counts=np.zeros(4,dtype=int)
    rmax=rreal=rfixed=rmin=achieved=0.
    robust_fixed=0
    eligible=0
    for i in range(len(y)):
        sales=y[i,ok[i]]
        if not len(sales):
            continue
        eligible+=1
        den=D[ok[i]]
        L,U=min(den),max(den)
        m=np.partition(sales,(len(sales)-1)//2)[(len(sales)-1)//2]
        side=max((sales<m).sum(),(sales>m).sum())
        stable=side*U<=(len(sales)-side)*L
        w=1/den
        order=np.argsort(sales)
        q=sales[order[np.searchsorted(np.cumsum(w[order]),w.sum()/2)]]
        regret=((abs(m-sales)-abs(q-sales))*w).mean()
        worst=envelope(sales,m,L,U)
        matched=fixed(sales,m,den)
        check,z,r=two_orders(sales,m,den)
        assert abs(matched-check)<1e-14
        alt=((abs(z-sales)-abs(q-sales))*w).mean()
        assert -1e-14<=alt<=r+1e-14 and r<=matched+1e-14
        achieved+=alt*len(sales)/90
        rmin+=r*len(sales)/90
        assert regret<=matched+1e-14 and matched<=worst+1e-14
        robust_fixed+=int(matched<=1e-14)
        rfixed+=matched*len(sales)/90
        assert regret>=-1e-14 and regret<=worst+1e-14
        assert stable==(worst<=1e-14)
        assert regret<=w.mean()*abs(m-q)*(U-L)/(U+L)+1e-14
        counts+=np.array([stable,regret>1e-14,q<m,q>m],int)
        rmax+=worst*len(sales)/90
        rreal+=regret*len(sales)/90
    result.update(eligible=eligible,stable=int(counts[0]),positive=int(counts[1]),
        down=int(counts[2]),up=int(counts[3]),daily_min=D.min(),daily_max=D.max(),
        observed_gain_pp=rreal*100, sum_row_envelopes_pp=rmax*100,
        fully_available=int(ok.sum()), matched_stable=robust_fixed, matched_pp=rfixed*100,
        minimax_sum_pp=rmin*100,minimax_observed_pp=achieved*100)
    print(result)
    Path(__file__).with_name('sensitivity.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':
    main()
