"""Projekcja stanów na wspólnych scenariuszach Sobola."""
import numpy as np
from scipy.special import ndtri
from scipy.stats import qmc

U=qmc.Sobol(3,scramble=True,seed=20261219).random_base2(8)
Z=ndtri(U)

def scenarios(f):
    # Odwrotna dystrybuanta Poissona dla małych średnich.
    # Dla dużych średnich rozwinięcie Cornisha i Fishera z korektą skośności.
    mu=f.reshape(-1,1).clip(1e-8)
    d=np.empty((len(mu),len(U)),dtype=np.int32)
    for j in range(3):
        v=mu[j::3]
        small=v[:,0]<12
        z=Z[:,j]
        d[j::3][~small]=np.rint((v[~small]+np.sqrt(v[~small])*z+(z*z-1)/6).clip(0))
        lam=v[small]
        p=np.exp(-lam)
        cdf=p.copy()
        q=np.zeros((len(lam),len(U)),np.int32)
        u=U[:,j]
        ix=np.arange(len(lam))
        for k in range(1,60):
            keep=cdf[:,0]<u.max()
            if not keep.any():break
            ix=ix[keep]
            lam=lam[keep]
            cdf=cdf[keep]
            q[ix]+=(cdf<u)
            p=p[keep]*lam/k
            cdf+=p
        d[j::3][small]=q
    return d.reshape(-1,3,len(U))

def project(d,a,c,k,prob=.75):
    left=((a[:,None]-d[:,0]).clip(0)+c[:,None]-d[:,1]).clip(0)
    net=d[:,2]-left
    index=int(np.ceil((5/6 if k==5 else prob)*net.shape[1]))-1
    return np.partition(net,index,axis=1)[:,index].clip(0)

