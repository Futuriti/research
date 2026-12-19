from common import *
from functools import lru_cache

def mean(g,x):
    return (np.bincount(g,x)[g]/np.bincount(g)[g]).astype('f')

@lru_cache(maxsize=1)
def history(a):
    sl=np.s_[:,a-42:a]
    ok=S[sl]==0
    mass=(Y[sl]*ok).sum(1)
    available=np.zeros_like(Y[sl])
    total=np.zeros(len(Y),'f')
    for hour in range(6,22):
        v=1-get(f'hours_stock_status{hour}')[sl]
        own=(get('hours_sale'+str(hour))[sl]*ok).sum(1)
        shape=mean(P,own)/(mean(P,mass)+.01)*mean(T,own)/(mean(T,mass)+.01)
        prior=shape/(own.sum()/mass.sum()+1e-6)
        profile=(own+20*prior)/(mass+20)
        total+=profile
        available+=v*profile[:,None]
    q=(available/(total[:,None]+1e-6)).clip(0,1)
    y=Y[sl]
    d=D[sl].round(3)
    hol=get('holiday_flag')[sl]
    z=(y.sum(1)+.5)/(q.sum(1)+.5)
    rec=(y+.8*z[:,None])/(q+.8)
    ratio=rec/(z[:,None]+.01)
    we=(y*hol).sum(1)/((q*hol).sum(1)+.1)/(z+.02)
    diff=d-d.mean(1,keepdims=True)
    cov=(diff*ratio).mean(1)
    var=(diff*diff).mean(1)
    stats=[mean(T,we),mean(P,we),mean(C*1000+P,we),mean(T,ratio[:,-7:].mean(1))]
    for g in (P,C*1000+P):
        stats.extend([mean(g,cov)/(mean(g,var)+.0005),mean(g,var)])
        for k in (3,10):
            stats.extend([mean(g,ratio[:,-k:].mean(1)),mean(g,q[:,-k:].mean(1))])
    return q,stats

def extra(a,rows,h,scale,same,y,d,disc,mode):
    q,st=history(a)
    q=q[rows]
    f=[]
    if 'hour' in mode:
        for k in (3,7,14,28,42):
            v=q[:,-k:]
            f.extend([v.mean(1),(y[:,-k:].sum(1)+scale)/(v.sum(1)+1)/scale])
        f.extend([((y*same).sum(1)+scale)/((q*same).sum(1)+1)/scale,q[:,-1]])
    if 'group' in mode:
        f.extend([x[rows] for x in st])
        delta=disc-d.mean(1)
        for j in (4,10):
            beta=st[j][rows].clip(-7,1)
            f.extend([delta*beta,(disc-d[:,-7:].mean(1))*beta])
        f.append(np.where(same,0,y).sum(1)/(np.where(same,0,q).sum(1)+.5)/scale)
    return f
