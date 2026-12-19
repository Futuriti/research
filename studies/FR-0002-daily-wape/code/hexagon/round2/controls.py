"""Post-review controls. Run from F3 after validation, 010 and hexagon/revision."""
from common import *
from holdout import panel,check_lock
from hexagon.revision.medians import batch
base=Path(__file__).parent
rev=base.parent/'revision'
names=['lower','weighted','mm','mid','g2','g4']

def estimates(y,ok,den):
    counts=ok.sum(1)
    res=np.full((len(y),len(names)),np.nan)
    for n in np.unique(counts):
        if not n: continue
        ii=np.flatnonzero(counts==n)
        r,k=np.nonzero(ok[ii])
        shape=(len(ii),int(n))
        x=y[ii[r],k].reshape(shape)
        res[ii,:3]=batch(x,den[k].reshape(shape))
        res[ii,3]=np.median(x,axis=1)
        for j,spread in enumerate([2,4],4):
            # A common factor does not affect a decision in the inactive case.
            d=(1+x.max())*np.geomspace(1.,spread,int(n))
            res[ii,j]=batch(x,np.broadcast_to(d,shape))[:,2]
    return res

def age(y,ok,d):
    t=np.arange(y.shape[1],0,-1)
    # Equal weight for each series with at least one observation.
    def means(w):
        use=w.sum(1)>0
        return float(np.mean((w[use]@t)/w[use].sum(1)))
    return dict(ordinary=means(ok*1.),weighted=means(ok/d),n=int(ok.any(1).sum()))

def forecasts(a):
    y=Y[:,:a].astype('d')
    ok=S[:,:a]==0
    d=(ok*y).sum(0)
    assert d.min()>y.max()
    allp=estimates(y,ok,d)
    missing=np.isnan(allp[:,0])
    allp[missing]=np.sort(y[missing],axis=1)[:,[(a-1)//2]]
    allp=np.repeat(allp[:,None,:],7,axis=1)
    week=allp.copy()
    for h in range(7):
        use=(np.arange(a)-a-h)%7==0
        p=estimates(y[:,use],ok[:,use],d[use])
        keep=np.isfinite(p[:,0])
        week[keep,h]=p[keep]
    short=estimates(y[:,-28:],ok[:,-28:],d[-28:])
    empty=np.isnan(short[:,0])
    short[empty]=allp[empty,0]
    meta={'history':age(y,ok,d),'recent':age(y[:,-28:],ok[:,-28:],d[-28:]),
          'short_fallback':int(empty.sum())}
    preds={}
    for tag,b in [('all',allp),('day',week),('recent',np.repeat(short[:,None,:],7,axis=1))]:
        for j,key in enumerate(names):
            preds[tag+'_'+key]=b[:,:,j]
    preds['tree']=np.load('010-test/strict.npy' if a==90 else f'005-historia/p{a}.npy')
    preds['inv']=np.load(rev/f'{a}_3_inv.npy')
    return preds,meta

def observe(a):
    if a<90:
        return Y[:,a:a+7].astype('d'),S[:,a:a+7]==0
    data=panel(['sale_amount','stock_hour6_22_cnt'])
    return data['sale_amount'].astype('d'),data['stock_hour6_22_cnt']==0

def bystore(value):
    return np.stack([np.bincount(T,weights=v) for v in value.T],axis=1)

def main():
    check_lock(Path('010-test'))
    assert np.array_equal(np.unique(T),np.arange(898))
    original=json.loads((rev/'medians.json').read_text())
    trees=json.loads((rev/'scores.json').read_text())
    result={}
    weekblocks=[]
    for a in [76,83,90]:
        preds,meta=forecasts(a)
        y,ok=observe(a)
        block=[bystore(y*ok)]
        record={}
        for key,p in preds.items():
            assert p.shape==y.shape and np.isfinite(p).all()
            r=score(p,y,~ok)
            record[key]=r
            block.append(bystore(abs(p-y)*ok))
            if key in ['tree','inv']:
                ref=trees[str(a)]['control' if key=='tree' else 'inv']
            elif key.split('_')[0] in ['all','day'] and key.split('_')[1] in names[:3]:
                tag,method=key.split('_')
                ref=original[str(a)][dict(all='plain',day='weekday')[tag]+'_'+dict(lower='unweighted',weighted='weighted',mm='minimax')[method]]
            else:
                continue
            assert np.allclose(r['daily'],ref['daily'],atol=1.e-9,rtol=0)
        result[str(a)]=dict(meta=meta,scores=record)
        weekblocks.append(np.stack(block,axis=2))
        print(a,meta,flush=True)
    data=np.concatenate(weekblocks,axis=1)
    def statistic(raw):
        assert (raw[...,0]>0).all()
        return (100*raw[...,1:]/raw[...,:1]).mean(axis=-2)
    point=statistic(data.sum(axis=0))
    rng=np.random.default_rng(20261220)
    n=len(data)
    sim=[]
    for _ in range(40):
        weights=rng.multinomial(n,np.full(n,1/n),size=50)
        sim.append(statistic((weights@data.reshape(n,-1)).reshape(50,*data.shape[1:])))
    sim=np.vstack(sim)
    labels=list(preds)
    result['means']={}
    for j,key in enumerate(labels):
        averages={m:float(np.mean([result[str(a)]['scores'][key][m] for a in [76,83,90]])) for m in ['wape','wpe']}
        assert abs(averages['wape']-point[j])<1.e-9
        result['means'][key]=averages
    result['paired']={}
    def contrast(label,terms):
        coeff=np.array([terms.get(k,0) for k in labels])
        assert coeff.sum()==0
        result['paired'][label]=[float(point@coeff),*np.quantile(sim@coeff,[.025,.975]).tolist()]
    for group in ['all','day','recent']:
        for method,ref in [('mm','mid'),('mm','g2'),('mm','g4'),('weighted','mid')]+[(name,'lower') for name in names[1:]]:
            contrast(group+'_'+method+'-'+ref,{group+'_'+method:1,group+'_'+ref:-1})
    contrast('inv-tree',{'inv':1,'tree':-1})
    contrast('penalty_change',dict(recent_weighted=1,recent_lower=-1,all_weighted=-1,all_lower=1))
    result['resampling']=dict(seed=20261220,replicates=2000,stores=n,dates=21)
    for key,v in result['means'].items():print(key,*np.round(list(v.values()),4))
    for k,v in result['paired'].items():print(k,*np.round(v,4))
    save(base/'controls.json',result)
if __name__=='__main__':main()
