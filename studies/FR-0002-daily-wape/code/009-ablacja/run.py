"""H6. Porównanie bloków na tym samym podzbiorze walidacji.
Wszystkie modele dostają te same wiersze treningowe i tę samą skalę."""
from fit import *
r={}
for a in (76,83):
    rng=np.random.default_rng(216)
    i=np.sort(rng.choice(len(Y),8000,replace=False))
    tr=[]; yy=[]; ww=[]
    for b in range(a-7,41,-5):
        h=rng.integers(0,7,len(Y))
        j=np.flatnonzero(S[np.arange(len(Y)),b+h]==0)[::3]
        x,m=features(b,j,h[j],'price_hour_group')
        tr.append(x)
        yy.append(Y[j,b+h[j]]/m)
        ww.append(m)
    xx=np.concatenate(tr)
    del tr
    test=[features(a,i,np.full(len(i),k),'price_hour_group') for k in range(7)]
    basic=features(a,i,np.zeros(len(i),int),'price')[0].shape[1]
    hour=features(a,i,np.zeros(len(i),int),'price_hour')[0].shape[1]
    for name,drop in [('both',slice(0,0)),('nohour',slice(basic,hour)),('nogroup',slice(hour,None)),('neither',slice(basic,None))]:
        X=np.delete(xx,drop,axis=1)
        ds=lgb.Dataset(X,np.concatenate(yy),weight=np.concatenate(ww))
        p=dict(objective='fair',num_threads=1,force_col_wise=True,learning_rate=.09,
               max_bin=63,seed=216,num_leaves=23,verbosity=-1,min_data_in_leaf=90)
        model=lgb.train(p,ds,num_boost_round=60)
        out=np.column_stack([model.predict(np.delete(z,drop,axis=1),num_threads=1)*m for z,m in test])
        q=score(out,Y[i,a:a+7],S[i,a:a+7])
        r[f'{a}_{name}']=q
        print(a,name,q['wape'],flush=True)
    save(Path(__file__).with_name('result.json'),r)
