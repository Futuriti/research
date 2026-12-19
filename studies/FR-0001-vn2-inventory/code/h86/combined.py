"""Łączenie prognozy i sterowania dla grup o różnej charakterystyce."""
import numpy as np
from mix import mix
from bellman import dp
from rules import decision
from project import project,Z
from volume import segment

def base(x,b,m,a,c,k):
    return dp(mix(x,b,m,k,'bayes'),a,c,k,disp=.18)

def high(f,m,a,c,k,mode):
    q=decision(f,a,c,k,'adjusted')
    mask=segment(m)
    v=f[mask]
    z=Z.copy()
    cv=np.select([m[mask,1]==23,m[mask,4]==53],[.45,.23],.13)[:,None]
    if mode=='adjusted':return q
    if mode=='common':cv[:]=.22
    if mode in ('common','correlated','skew'):
        z=z@np.linalg.cholesky(.65*np.eye(3)+.35*np.ones((3,3))).T
    if mode=='pil':return decision(f,a,c,k,'pil')
    sd=np.sqrt(v+(cv*v)**2)
    if mode=='skew':
        s=np.sqrt(np.log1p((sd/v.clip(.1))**2))
        d=v[:,:,None]*np.exp(s[:,:,None]*z.T-.5*s[:,:,None]**2)
    else:d=v[:,:,None]+sd[:,:,None]*z.T
    q[mask]=project(np.rint(d.clip(0)),a[mask],c[mask],k)
    return q

def candidate(x,b,m,a,c,k,mode,apply_dp=True):
    f=mix(x,b,m,k,'bayes')
    q=dp(f,a,c,k,disp=.18) if apply_dp else decision(f,a,c,k,'adjusted')
    if mode=='base':return q
    mask=segment(m)
    if mode=='volatile':mask=m[:,1]==23
    if mode=='gifts':mask=mask&(m[:,1]!=23)
    q[mask]=high(f,m,a,c,k,mode)[mask]
    return q

