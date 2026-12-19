"""Reguły zapasu i korekty utraconej sprzedaży."""
import numpy as np
from scipy.special import pdtr,pdtrik
from features import model

def loss(a,mu):
    # E[(D-a)+] dla D o rozkładzie Poissona, dopuszcza ułamkowe a.
    return mu*(1-np.where(a<1,0,pdtr(np.maximum(0,np.floor(a)-1),mu)))-a*(1-pdtr(np.floor(a),mu))

def decision(f,a,c,k,mode):
    total=f.sum(1)
    p=.75 if k<5 else 5/6
    if mode=='myopic':p=5/6
    if mode=='penalty':p=1/(1+.2*min(3,6-k))
    if mode=='tail':p=[.72,.72,.72,.72,.77,5/6][k]
    if mode=='slow':p=np.where(total<5,.69,p) if k<5 else p
    if mode=='pil':
        first=a-f[:,0]+loss(a,f[:,0])
        left=first+c-f[:,1]+loss(first.clip(0)+c,f[:,1])
        return np.rint((f[:,2]+.85*np.sqrt(total)-left).clip(0))
    q=np.ceil(pdtrik(p,total.clip(1e-8)))
    if mode in ('adjusted','cap'):
        l1=loss(a,f[:,0])
        l2=loss(a+c,f[:,:2].sum(1))
        q-=np.maximum(l1,l2)
        if mode=='cap':
            q=np.minimum(q,a+c+np.ceil(pdtrik(5/6,f[:,2].clip(1e-8))))
    return np.rint((q-a-c).clip(0))

def policy(x,b,m,a,c,k,mode):
    return decision(model(x,b,m,k,'calendar'),a,c,k,mode)

