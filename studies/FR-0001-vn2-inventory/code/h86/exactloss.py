"""Dwie dostawy. Dokładna wartość oczekiwana dla niezależnych zmiennych Poissona."""
import numpy as np
from scipy.special import pdtr,pdtrc,pdtrik
from rules import loss
from combined import high
from mix import mix
from season import group_sum,groups

def lost(a,c,u,v):
    # L = (D1 + D2 - a - c)+ + min((D1-a)+, (c-D2)+).
    base=loss(a+c,u+v)
    i,j=np.where(np.arange(int(c.max()))[None,:]<c[:,None])
    delta=pdtrc(a[i]+j,u[i])*pdtr(c[i]-1-j,v[i])
    return base+np.bincount(i,weights=delta,minlength=len(a))

def policy(x,b,m,a,c,k,mode):
    f=mix(x,b,m,k,'bayes')
    if mode=='norm':
        codes=groups(m)
        total,ix=group_sum(f,codes)
        ref,_=group_sum(mix(x,b,m,k,'shape'),codes)
        f=f*ref[ix]/total[ix].clip(1e-8)
    q=high(f,m,a,c,k,'specific')
    loss2=lost(a,c,f[:,0],f[:,1])
    target=pdtrik(5/6 if k==5 else .75,f.sum(1).clip(1e-8))
    if mode=='continuous':
        new=np.ceil(target-loss2)
    elif mode=='smooth':
        new=np.rint(target+.5-loss2)
    elif mode=='norm':new=high(f,m,a,c,k,'adjusted')+a+c
    else:
        new=np.ceil(target)-np.rint(loss2)
        if mode=='cap':
            new=np.minimum(new,a+c+np.ceil(pdtrik(5/6,f[:,2].clip(1e-8))))
    return np.where(m[:,1]==23,q,(new-a-c).clip(0))



