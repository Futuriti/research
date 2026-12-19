"""Cechy wyliczane wyłącznie z przekazanego wycinka historii."""
import numpy as np
from season import seasonal,groups,group_sum,order
from shares import shares
from functools import lru_cache

def prepare(x,b,m,k):
    return build(x.tobytes(),b.tobytes(),m.tobytes(),x.shape,m.dtype.str,k)

@lru_cache(maxsize=72)
def build(raw,flags,meta,shape,dtype,k):
    x=np.frombuffer(raw,float).reshape(shape)
    b=np.frombuffer(flags,bool).reshape(shape)
    m=np.frombuffer(meta,dtype).reshape(len(x),-1)
    t=x.shape[1]
    f=shares(x,b,m,k)
    p=seasonal(x,b,m,np.arange(t-26,t+4))
    codes=groups(m)
    y,ix=group_sum(x,codes)
    return f,p,y[ix,-26:],codes

def model(x,b,m,k,mode):
    f,p,y,codes=prepare(x,b,m,k)
    now=p[:,26:29]
    prev=p[:,25:28]
    smoothed=.25*prev+.5*now+.25*p[:,27:30]
    if mode=='calendar':
        # Tydzień przesuwa się o 1 dzień rocznie i o 2 w roku przestępnym.
        from datetime import date,timedelta
        dt=date(2021,4,12)+timedelta(weeks=x.shape[1])
        delta=(dt-dt.replace(year=dt.year-1)).days-364
        w=(delta+.5)/7
        return f*(1+w*(prev/now-1))
    if mode=='smooth':return f*smoothed/now
    if mode=='partial':return f*(.7+.3/now)
    if mode=='stable':
        mean=x[:,-13:].mean(axis=1)
        return np.where((codes==9999)[:,None],.2*f+.8*mean[:,None],f)
    if mode=='fast':
        level=y[:,-5:].sum(1)/p[:,21:26].sum(1)
        ref=y[:,-13:].sum(1)/p[:,13:26].sum(1)
        ratio=(level+2)/(ref+2)
        return f*(.5+.5*ratio.clip(.6,1.5))[:,None]
    if mode=='anchor':
        # Utrzymuj poziom z początku okna, aby nie gonić za promocją.
        level=y[:,13-k:26-k].sum(1)/p[:,13-k:26-k].sum(1)
        ref=y[:,-13:].sum(1)/p[:,13:26].sum(1)
        return f*((level+2)/(ref+2)).clip(.65,1.5)[:,None]
    if mode=='sparse':
        # Ogranicz estymaty skrajnie małych grup.
        return np.where((y[:,-13:].mean(1)<15)[:,None],f*(.6+.4/now),f)
    raise ValueError(mode)

def policy(x,b,m,a,c,k,mode):
    return order(model(x,b,m,k,mode),a,c,k)


