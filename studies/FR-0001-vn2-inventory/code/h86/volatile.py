"""Odporne warianty sprzedaży zmiennego produktu."""
import numpy as np
from exactloss import policy as control
from mix import mix
from combined import high

def policy(x,b,m,a,c,k,mode):
    q=control(x,b,m,a,c,k,'continuous')
    mask=m[:,1]==23
    y=x[mask]
    f=mix(x,b,m,k,'bayes')
    g=f[mask]
    if mode=='median':
        g=.6*g+.4*np.median(y[:,-13:],axis=1,keepdims=True)
    elif mode=='damped':
        level=y[:,-13:].mean(axis=1,keepdims=True)
        g=np.minimum(g,level*1.35)
    elif mode=='store':
        # Stabilizuj proporcje sklepów niezależnie od poziomu produktu.
        part=y[:,-8:].sum(1,keepdims=True)/max(1,y[:,-8:].sum())
        g=.5*g+.5*part*g.sum(0)
    elif mode=='aggregate':
        # Zmiana poziomu po ostatnich czterech tygodniach.
        adj=(y[:,-4:].sum()/4+1)/(y[:,-13:].sum()/13+1)
        g=g*adj.clip(.65,1.35)**.5
    elif mode=='bootstrap':
        # Próby z ostatnich 13 tygodni z zachowaniem korelacji między tygodniami.
        from project import project
        d=np.lib.stride_tricks.sliding_window_view(y[:,-13:],3,axis=1).transpose(0,2,1)
        d=np.rint(d*(g/y[:,-13:].mean(1,keepdims=True).clip(1))[:,:,None])
        q[mask]=project(d,a[mask],c[mask],k)
        return q
    elif mode=='shrink':
        # Skompensuj świąteczne szczyty medianą tygodni nieświątecznych.
        level=np.median(y[:,-26:].sum(0))
        g=g*(.75+.25*(level+1)/(y[:,-13:].sum()/13+1))
    elif mode in ('skew','correlated','common'):
        q[mask]=high(f,m,a,c,k,mode)[mask]
        return q
    else:raise ValueError(mode)
    f[mask]=g
    q[mask]=high(f,m,a,c,k,'specific')[mask]
    return q

