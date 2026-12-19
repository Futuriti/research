"""Stabilizacja udziałów i poziomu sprzedaży."""
import numpy as np
from event import event
from features import prepare
from season import group_sum
from rules import decision

def mix(x,b,m,k,mode):
    f=event(x,b,m,k,'shape')
    _,p,y,codes=prepare(x,b,m,k)
    low=(m[:,4]!=24)&(m[:,4]!=53)&(m[:,1]!=23)
    if mode=='shape':return f
    if mode in ('half','expo','bayes','recency'):
        width=26 if mode=='half' else 52
        weights=np.ones(width) if mode in ('half','bayes') else 2**(-np.arange(width)[::-1]/(10 if mode=='expo' else 24))
        xy=x[:,-width:]
        active=b[:,-width:]
        gy,ix=group_sum(xy,codes)
        new=(xy@weights)/np.maximum(1,(gy[ix]*active)@weights)
        total,_=group_sum(f,codes)
        norm,_=group_sum(new[:,None],codes)
        candidate=new[:,None]*total[ix]/norm[ix].clip(1e-8)
        if mode=='bayes':
            w=(15/(15+x[:,-13:].sum(1)))[:,None]
        else:w=.65
        return np.where(low[:,None],f+w*(candidate-f),f)
    if mode=='cold':
        # Braki wczesnej historii przy rosnącej sprzedaży.
        active=b[:,-13:].mean(1)
        return f*np.where(low,1/active.clip(.75),1)[:,None]
    if mode=='peer':
        z,ix=group_sum(f,codes)
        pooled=z[ix]/np.bincount(ix)[ix,None]
        return np.where(low[:,None],.9*f+.1*pooled,f)
    if mode=='robust':
        # Przytnij miesiąc z największą sprzedażą w oszacowaniu udziału.
        weights=(x[:,-52:]<=np.quantile(x[:,-52:],.95,axis=1,keepdims=True))
        trimmed=(x[:,-52:]*weights).sum(1)/weights.sum(1).clip(1)
        adj=(trimmed+2)/(x[:,-52:].mean(1)+2)
        return np.where(low[:,None],f*adj[:,None]**.5,f)
    if mode=='momentum':
        a=x[:,-6:].sum(1)
        expected=x[:,-26:].sum(1)*y[:,-6:].sum(1)/np.maximum(1,y.sum(1))
        return f*np.where(low,((a+10)/(expected+10)).clip(.7,1.3)**.5,1)[:,None]
    raise ValueError(mode)

def policy(x,b,m,a,c,k,mode):
    return decision(mix(x,b,m,k,mode),a,c,k,'adjusted')

