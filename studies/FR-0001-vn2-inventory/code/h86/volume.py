"""Polityka dla dużych wolumenów. Pozostałe pozycje pozostają przy H29."""
import numpy as np
from features import model,prepare
from rules import decision
from project import Z,project

def segment(m):
    return (m[:,1]==23)|((m[:,4]==24)&(m[:,6]==2))|(m[:,4]==53)

def large(x,b,m,a,c,k,mode):
    f=model(x,b,m,k,'calendar')
    q=decision(f,a,c,k,'adjusted')
    mask=segment(m)
    v=f[mask]
    z=Z.copy()
    cv=np.zeros((len(v),1))
    if mode=='base':return q
    if mode=='poisson':
        pass
    elif mode=='extra':
        cv[:]=.22
    elif mode=='specific':
        cv[:,0]=np.select([m[mask,1]==23,m[mask,4]==53],[.45,.23],.13)
    elif mode=='recent':
        y=x[mask,-13:]
        mean=y.mean(1)
        cv[:,0]=np.sqrt((y.var(1)-mean).clip(0))/mean.clip(1)
    elif mode=='shared':
        cv[:]=.22
        z=z@np.linalg.cholesky(.65*np.eye(3)+.35*np.ones((3,3))).T
    elif mode=='residual':
        y=x[mask,-26:]
        p=prepare(x,b,m,k)[1][mask,:26]
        mu=p*(y.sum(1)/p.sum(1))[:,None]
        cv[:,0]=np.sqrt((((y-mu)**2-mu).sum(1)/np.maximum(1,(mu**2).sum(1))).clip(0,.4))
    elif mode=='blocks':
        y=x[mask,-26:]
        p=prepare(x,b,m,k)[1][mask,:26]
        mu=p*(y.sum(1)/p.sum(1))[:,None]
        e=(y-mu)/np.sqrt(mu.clip(1))
        blocks=np.lib.stride_tricks.sliding_window_view(e,3,axis=1).transpose(0,2,1)
        d=np.rint((v[:,:,None]+np.sqrt(v[:,:,None])*blocks).clip(0))
        q[mask]=project(d,a[mask],c[mask],k)
        return q
    elif mode=='asym':
        cv[:]=.22
    else:raise ValueError(mode)
    sd=np.sqrt(v+(cv*v)**2)
    if mode=='asym':
        sigma=np.sqrt(np.log1p((sd/v.clip(.1))**2))
        d=v[:,:,None]*np.exp(sigma[:,:,None]*z.T-.5*sigma[:,:,None]**2)
    else:d=v[:,:,None]+sd[:,:,None]*z.T
    q[mask]=project(np.rint(d.clip(0)),a[mask],c[mask],k)
    return q

