"""Analiza po ocenie. Nie zmienia prognoz ani reguły wyboru."""
from common import *
from holdout import check_lock,panel
folder=Path('010-test')
check_lock(folder)
truth=panel(['sale_amount','stock_hour6_22_cnt'])
y=truth['sale_amount']
s=truth['stock_hour6_22_cnt']
ok=(s==0)
p=np.load(folder/'primary.npy')
b=np.load(folder/'strict.npy')
def totals(x):
    return np.column_stack([np.bincount(T,weights=v) for v in x.T])
den=totals(abs(y)*ok)
pa=totals(abs(p-y)*ok)
ba=totals(abs(b-y)*ok)
rng=np.random.default_rng(20261219)
boot=[]
for _ in range(40):
    w=rng.multinomial(len(den),np.ones(len(den))/len(den),size=50)
    first=(100*(w@pa)/(w@den)).mean(1)
    diff=(100*(w@(ba-pa))/(w@den)).mean(1)
    boot.append(np.column_stack((first,diff)))
r={'store_bootstrap_95':np.quantile(np.vstack(boot),[.025,.975],axis=0).tolist(),
   'daily_n':ok.sum(0).tolist(),'n_stores':len(np.unique(T))}
frac=(S>0).mean(1)
for name,mask in [('any',(frac>0)),('often',(frac>=.5)),('rare',(frac<.5))]:
    r[name]={'series':int(mask.sum()),'primary':score(p[mask],y[mask],s[mask]),'strict':score(b[mask],y[mask],s[mask])}
save(folder/'diagnostics.json',r)
print(r)
