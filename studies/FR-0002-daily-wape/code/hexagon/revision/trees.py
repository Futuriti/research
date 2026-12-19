"""Paired refits. From F3: python hexagon/revision/trees.py 0 (and 1)."""
from fit import *
from holdout import predictors, panel, check_lock
import sys,gc
folder=Path(__file__).parent
origins=[76,83,90]
modes=['price','price_hour_group','price_hour_group_market','strict']
widths=[92,125,156,59]
def cols(j,drop):
    keep=np.ones(widths[j],bool)
    if 'd' in drop:
        keep[59]=False
        keep[61:65]=False
        keep[74:92]=False
        keep[120:124]=False
        for start in range(125,145,5):
            keep[start+2:start+5]=False
        keep[146:148]=False
        keep[149:156]=False
    if 'w' in drop:
        keep[66:74]=False
    return np.flatnonzero(keep)

def fit_set(a,j,variants):
    # Same row order, seed, scale, sampling and hyperparameters as fit.py.
    rng=np.random.default_rng(321)
    stride=[3,5,5,3][j]
    bank=[];target=[];weight=[]
    den=np.where(S[:,:a]==0,Y[:,:a],0).sum(0,dtype='d')
    for b in range(a-7,41,-stride):
        h=rng.integers(0,7,len(Y))
        i=np.flatnonzero(S[np.arange(len(Y)),b+h]==0)
        x,m=features(b,i,h[i],modes[j])
        assert x.shape[1]==widths[j]
        bank.append(x)
        target.append(Y[i,b+h[i]]/m)
        weight.append(m if j!=3 else m*(den.mean()/den[b+h[i]]))
    X=np.concatenate(bank); del bank
    y=np.concatenate(target); w=np.concatenate(weight)
    models=[]
    for drop in variants:
        ix=cols(j,drop)
        p=dict(objective=['l1','fair','fair','l1'][j],num_threads=1,num_leaves=31,seed=321,
               force_col_wise=True,min_data_in_leaf=120,max_bin=95,feature_fraction=.83,
               learning_rate=.085 if j==2 else .075,verbosity=-1)
        if j==2: p['fair_c']=.16
        train_x=X if len(ix)==widths[j] else np.ascontiguousarray(X[:,ix])
        model=lgb.train(p,lgb.Dataset(train_x,y,weight=w),num_boost_round=[125,90,120,125][j])
        models.append((model,ix))
        del train_x
        print(a,j,drop,len(ix),round(time.perf_counter()-start,1),flush=True)
    del X
    known=predictors() if a==90 else None
    out=np.empty((len(variants),len(Y),7))
    for k in range(7):
        x,m=features(a,np.arange(len(Y)),np.full(len(Y),k),modes[j],known)
        for t,(model,ix) in enumerate(models):
            out[t,:,k]=np.maximum(m*model.predict(np.ascontiguousarray(x[:,ix]),num_threads=1),0)
    for name,pred in zip(variants,out):
        assert np.isfinite(pred).all()
        np.save(folder/f'{a}_{j}_{name}',pred)
    print('predicted',a,j,round(time.perf_counter()-start,1),flush=True)

if __name__=='__main__':
    check_lock(Path('010-test'))
    # Costs are split between workers. Neither process reads future labels.
    jobs=[[(a,3) for a in origins]+[(a,0) for a in origins]+[(76,1)],
          [(a,2) for a in origins]+[(83,1),(90,1)]]
    worker=int(sys.argv[1])
    for a,j in jobs[worker]:
        names=['inv'] if j==3 else ['d','w','dw']
        missing=[x for x in names if not (folder/f'{a}_{j}_{x}.npy').exists()]
        if missing:
            fit_set(a,j,missing)
            gc.collect()
    save(folder/f'worker{worker}.json',{})
