"""Follow-up to controls. Permute only historical weights within a series.
The estimand is the average score of a random rule, not the score of its mean forecast."""
from controls import *
def main():
    rng=np.random.default_rng(20261221)
    nrep=32
    out={}
    original=json.loads((base/'controls.json').read_text())
    for a in [76,83,90]:
        y=Y[:,:a].astype('d')
        mask=S[:,:a]==0
        den=(mask*y).sum(0)
        obs,eval_ok=observe(a)
        daily=(eval_ok*obs).sum(0)
        runs={}
        # Fixed, observed full-history weighted fallback for empty recent histories.
        fallback=np.sort(y,axis=1)[:,(a-1)//2]
        for tag,width in [('all',a),('recent',28)]:
            use=mask[:,-width:]
            count=use.sum(1)
            pred=np.tile(fallback[:,None],(1,nrep+1))
            for n in np.unique(count):
                if not n:continue
                ii=np.flatnonzero(count==n)
                rows,j=np.nonzero(use[ii])
                x=y[ii[rows],j+a-width].reshape(len(ii),int(n))
                w=1/den[j+a-width].reshape(x.shape)
                ix=np.argsort(x,axis=1)
                x=np.take_along_axis(x,ix,axis=1)
                w=np.take_along_axis(w,ix,axis=1)
                for b in range(nrep+1):
                    weights=w if b==0 else rng.permuted(w,axis=1)
                    cum=weights.cumsum(1)
                    pred[ii,b]=x[np.arange(len(ii)),(cum>=cum[:,[-1]]/2).argmax(1)]
            if tag=='all':fallback=pred[:,0].copy()
            error=sum((abs(pred-obs[:,h,None])*eval_ok[:,h,None]).sum(0)/daily[h] for h in range(7))*100/7
            assert np.isclose(error[0],original[str(a)]['scores'][tag+'_weighted']['wape'],atol=1.e-9,rtol=0)
            runs[tag]=dict(real=float(error[0]),mean=float(error[1:].mean()),draws=error[1:].tolist())
            print(a,tag,error[0],error[1:].mean(),flush=True)
        out[a]=runs
    for tag in ['all','recent']:
        m=np.mean([out[i][tag]['draws'] for i in [76,83,90]],axis=0)
        out[tag]=dict(mean=float(m.mean()),min=float(m.min()),max=float(m.max()))
        print(tag,out[tag])
    save(base/'shuffle.json',out)
if __name__=='__main__':main()
