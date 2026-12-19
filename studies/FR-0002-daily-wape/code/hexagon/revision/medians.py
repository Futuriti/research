"""Forward tests. All predictor inputs are earlier than the forecast origin."""
from common import *
from holdout import panel
from hexagon.sensitivity import two_orders
home=Path(__file__).parent

def batch(y,den):
    # All rows in batch have equal numbers of eligible observations.
    assert y.shape==den.shape and den.min()>0 and y.max()<=den.min()
    ii=np.arange(len(y))
    order=np.argsort(y,axis=1)
    x=np.take_along_axis(y,order,axis=1)
    w=1/np.take_along_axis(den,order,axis=1)
    level=x[:,(x.shape[1]-1)//2]
    def med_idx(weights):
        c=weights.cumsum(1)
        return (c>=c[:,[-1]]/2).argmax(1)
    weighted=x[ii,med_idx(w)]
    def curve(weights):
        c=weights.cumsum(1)
        idx=med_idx(weights)
        d=(2*c[:,:-1]-c[:,[-1]])*np.diff(x,axis=1)
        loss=np.column_stack((np.zeros(len(x)),np.cumsum(d,axis=1)))
        return loss-loss[ii,idx,None],idx
    ws=np.sort(w,axis=1)
    minus,lo=curve(ws[:,::-1])
    plus,hi=curve(ws)
    z=x[ii,lo].copy()
    moving=(hi>lo)&(plus[ii,lo]>1e-14*x.shape[1])
    ids=ii[moving]
    delta=minus-plus
    delta[ii,hi]=np.maximum(delta[ii,hi],0)
    k=(delta[ids]>=0).argmax(1)
    assert (k>0).all() and (k<=hi[ids]).all()
    low=delta[ids,k-1]
    t=-low/(delta[ids,k]-low)
    z[ids]=x[ids,k-1]+t*(x[ids,k]-x[ids,k-1])
    assert (z>=x[:,0]-1e-10).all() and (z<=x[:,-1]+1e-10).all()
    # Independently compare selected rows to the scalar implementation.
    for j in np.unique([0,len(x)//2,len(x)-1]):
        _,v,_=two_orders(y[j],level[j],den[j])
        assert abs(v-z[j])<1e-8
    return np.column_stack((level,weighted,z))

def estimate(y,s,den):
    ok=s==0
    size=ok.sum(1)
    res=np.full((len(y),3),np.nan)
    for count in np.unique(size):
        if not count: continue
        ii=np.flatnonzero(size==count)
        rows,cols=np.nonzero(ok[ii])
        shape=(len(ii),int(count))
        res[ii]=batch(y[ii[rows],cols].reshape(shape),den[cols].reshape(shape))
    return res

def predictions(a):
    y=Y[:,:a].astype('d')
    s=S[:,:a]
    den=np.where(s==0,y,0).sum(0)
    assert (den>0).all()
    all_days=estimate(y,s,den)
    empty=np.isnan(all_days[:,0])
    all_days[empty]=np.sort(y[empty],axis=1)[:,[(a-1)//2]]
    result=np.repeat(all_days[:,None,:],7,axis=1)
    conditioned=result.copy()
    missing=0
    for h in range(7):
        idx=(np.arange(a)-(a+h))%7==0
        pred=estimate(y[:,idx],s[:,idx],den[idx])
        keep=np.isfinite(pred[:,0])
        conditioned[keep,h]=pred[keep]
        missing+=int((~keep).sum())
    assert np.isfinite(conditioned).all()
    return result,conditioned,int(empty.sum()),missing

def main():
    report={}
    for a in [76,83,90]:
        plain,cond,n0,n1=predictions(a)
        if a<90:
            y,s=Y[:,a:a+7],S[:,a:a+7]
        else:
            fields=panel(['sale_amount','stock_hour6_22_cnt'])
            y,s=fields['sale_amount'],fields['stock_hour6_22_cnt']
        r={'empty_series':n0,'empty_weekdays':n1}
        for tag,array in [('plain',plain),('weekday',cond)]:
            for j,name in enumerate(['unweighted','weighted','minimax']):
                r[tag+'_'+name]=score(array[:,:,j],y,s)
        report[a]=r
        print(a,n0,n1,[round(v['wape'],5) for v in r.values() if isinstance(v,dict)],flush=True)
    data_y=Y.astype('d')
    data_s=S==0
    volume=(data_y*data_s).sum(0)
    n=data_s.sum(0)
    fine=np.abs(D-D.round(3))>1.e-6
    report['train']={'volume':volume.tolist(),'n':n.tolist(),'corr':float(np.corrcoef(volume,n)[0,1]),
                     'fine_rows':int(fine.sum()),'fine_fraction':float(fine.mean()),
                     'fine_zero':float((Y[fine]==0).mean()),'overall_zero':float((Y==0).mean())}
    report['eval']={'volume':np.where(s==0,y,0).sum(0).tolist(),'n':(s==0).sum(0).tolist()}
    save(home/'medians.json',report)

if __name__=='__main__': main()
