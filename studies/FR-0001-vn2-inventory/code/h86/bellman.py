"""Skończony horyzont. Stan to zapas po bieżącej dostawie i dostawa za tydzień."""
import numpy as np
from scipy.special import gammaln
from features import model
from rules import decision

def poisson_mass(mu,size,disp=0.):
    d=np.arange(size)
    mu=np.asarray(mu).clip(1e-10)[...,None]
    if disp==0:
        mass=np.exp(d*np.log(mu)-mu-gammaln(d+1))
    else:
        r=1/disp
        mass=np.exp(gammaln(r+d)-gammaln(r)-gammaln(d+1)+r*np.log(r/(r+mu))+d*np.log(mu/(r+mu)))
    mass[...,-1]+=1-mass.sum(axis=-1)
    return mass

def solve(mass,a,c,S=16,Q=9):
    # Popyt i zapas są ograniczone do S-1, zamówienie do Q-1.
    n,h,_=mass.shape
    assert h>=3 and (a<S).all() and (c<Q).all() and mass.shape[-1]==S
    stock=np.arange(S)
    rest=stock[:,None]-stock
    g=mass@np.where(rest<0,-5*rest,rest).T
    # V końcowe jest niezależne od dostawy za tydzień.
    v=g[:,-1,:,None]
    index=(stock[:,None]+np.arange(Q)).clip(max=S-1)
    for t in range(h-2,-1,-1):
        pmf=mass[:,t]
        transition=pmf[:,rest.clip(0)]*(rest>=0)
        transition[:,:,0]+=1-transition.sum(2)
        if t==0:
            rows=np.arange(n)
            return np.argmin(np.sum(transition[rows,a,:,None]*v[rows[:,None],index[:,c].T],axis=1),axis=1)
        # Każda kombinacja ilości w drodze i nowego zamówienia jest kolumną.
        future=v[:,index,:].reshape(n,S,-1)
        expected=(transition@future).reshape(n,S,Q,-1)
        v=g[:,t,:,None]+expected.min(axis=3)

def dp(f,a,c,k,disp=0.,limit=3.,horizon=8):
    q=decision(f,a,c,k,'adjusted')
    mask=(f.max(1)<=limit)&(a<16)&(c<9)
    h=min(8-k,horizon)
    mu=np.pad(f[mask],((0,0),(0,h-3)),mode='edge')
    if len(mu):
        q[mask]=solve(poisson_mass(mu,16,disp),a[mask].astype(int),c[mask].astype(int))
    return q

def policy(x,b,m,a,c,k,**kwargs):
    return dp(model(x,b,m,k,'calendar'),a,c,k,**kwargs)

