"""H2. Ukrycie wszystkich godzin od 16, 18 lub 20 do 21 włącznie."""
from common import *
def pool(g,v):
    return np.bincount(g,v)[g]
r={}
for a in (76,83):
    ok=S[:,:a]==0
    mass=np.where(ok,Y[:,:a],0).sum(1)
    for h in (16,18,20):
        past=sum(get(f'hours_sale{i}')[:,:a] for i in range(h,22))
        tail=(past*ok).sum(1)
        frac=tail.sum()/mass.sum()
        def share(g):
            return (pool(g,tail)+30*frac)/(pool(g,mass)+30)
        prior=share(P)*share(T)/frac
        share_i=((tail+12*prior)/(mass+12)).clip(.02,.85)
        base=tail/(ok.sum(1)+1e-6)
        seen=sum(get(f'hours_sale{i}')[:,a:a+7] for i in range(6,h))
        truth=sum(get(f'hours_sale{i}')[:,a:a+7] for i in range(h,22))
        use=S[:,a:a+7]==0
        pred=share_i[:,None]*(seen+.6*(mass/(ok.sum(1)+1e-6))[:,None])/(1.6-share_i[:,None])
        for k,p in [('zero',0),('hist',base[:,None]),('profile',pred)]:
            err=(p-truth)[use]
            r[f'{a}_{h}_{k}']=[float(abs(err).mean()),float(err.mean()),int(use.sum())]
print(r)
save(Path(__file__).with_name('result.json'),r)
