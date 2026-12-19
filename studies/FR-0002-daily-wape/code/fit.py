from features import *
import lightgbm as lgb
def train(a,mode,seed=321,stride=3,rounds=125,threads=1,loss='l1',leaves=31):
    rng=np.random.default_rng(seed)
    xx=[]; yy=[]; ww=[]
    for b in range(a-7,41,-stride):
        h=rng.integers(0,7,len(Y))
        i=np.flatnonzero(S[np.arange(len(Y)),b+h]==0)
        x,m=features(b,i,h[i],mode)
        xx.append(x)
        yy.append(Y[i,b+h[i]]/m)
        ww.append(m)
    data=lgb.Dataset(np.concatenate(xx),np.concatenate(yy),weight=np.concatenate(ww))
    del xx,yy,ww
    p=dict(num_threads=threads,objective=loss,num_leaves=leaves,seed=seed,force_col_wise=True,
           min_data_in_leaf=120,max_bin=95,feature_fraction=.83,learning_rate=.075,verbosity=-1)
    if 'market' in mode:
        p.update(fair_c=.16,learning_rate=.085)
    return lgb.train(p,data,num_boost_round=rounds)

def predict(model,a,mode,known=None,threads=1):
    out=[]
    for j in range(7):
        x,m=features(a,np.arange(len(Y)),np.full(len(Y),j),mode,known)
        out.append(m*model.predict(x,num_threads=threads))
    return np.maximum(0,np.column_stack(out))

def validate(folder,mode,**kw):
    r={}
    for a in (76,83):
        model=train(a,mode,**kw)
        p=predict(model,a,mode,threads=kw.get('threads',1))
        np.save(folder/f'p{a}',p)
        r[a]=score(p,Y[:,a:a+7],S[:,a:a+7])
        print(a,mode,r[a],flush=True)
        save(folder/'result.json',r)
    print('mean',np.mean([r[a]['wape'] for a in (76,83)]))
