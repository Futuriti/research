"""Link Proposition 5 to actual historical strata. No evaluation outcomes."""
from controls import *
def census(y,ok,den):
    counts=ok.sum(1)
    result=dict(nonempty=0,certificate=0,midpoint=0,away_lower=0,odd_away=0,odd=0)
    largest=0.
    for n in np.unique(counts):
        if not n:continue
        ii=np.flatnonzero(counts==n)
        rows,j=np.nonzero(ok[ii])
        shape=(len(ii),int(n))
        x=np.sort(y[ii[rows],j].reshape(shape),axis=1)
        d=np.sort(den[j].reshape(shape),axis=1)
        lower,_,z=batch(x,d).T
        w=1/d
        partial=w.cumsum(1)
        c=2*partial-partial[:,[-1]]
        k=(c>=0).argmax(1)+1
        assert np.all(k<=(n+1)//2)
        assert np.all((z>=x[np.arange(len(x)),k-1]-1e-10)&(z<=x[np.arange(len(x)),n-k]+1e-10))
        if n>1:
            rank=np.arange(1,n)
            keep=(rank>=k[:,None])&(rank<=n-k[:,None])
            gaps=np.diff(x,axis=1)
            u=np.clip(z[:,None]-x[:,:-1],0,gaps)
            diff=(keep*(c[:,:-1]*u-c[:,-2::-1]*(gaps-u))).sum(1)/n
            largest=max(largest,float(abs(diff).max()))
            assert largest<1.e-12
        mid=(x[:,(n-1)//2]+x[:,n//2])/2
        cert=k==(n+1)//2
        match=abs(z-mid)<=1e-9
        away=abs(z-lower)>1e-9
        # The first crossing may differ from a midpoint in a flat interval.
        assert np.all(~cert | match | (w[:,0]==w[:,-1]))
        for key,val in dict(nonempty=len(ii),certificate=cert.sum(),midpoint=match.sum(),
                            away_lower=away.sum(),odd_away=away.sum()*(n%2),odd=len(ii)*(n%2)).items():
            result[key]+=int(val)
    result['max_residual']=largest
    return result
def main():
    y=Y.astype('d')
    ok=S==0
    d=(ok*y).sum(0)
    out={'all':census(y,ok,d)}
    days=[census(y[:,j::7],ok[:,j::7],d[j::7]) for j in range(7)]
    out['weekday']={k:(max if k=='max_residual' else sum)(day[k] for day in days) for k in days[0]}
    print(out)
    save(base/'ranks.json',out)
if __name__=='__main__':main()
