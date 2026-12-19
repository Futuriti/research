"""Modele datowanych szczytów, wyłącznie powtarzalność w historii Week 0."""
from datetime import date,timedelta
import numpy as np
from features import model,prepare
from rules import decision
from volume import segment

def event(x,b,m,k,mode):
    f=model(x,b,m,k,'calendar')
    t=x.shape[1]
    _,p,y,codes=prepare(x,b,m,k)
    v=p[:,26:29]
    prev=p[:,25:28]
    ref=p[:,13:26].mean(1,keepdims=True)
    mask=segment(m)&(m[:,1]!=23)
    dt=date(2021,4,12)+timedelta(weeks=t)
    days=np.array([(dt+timedelta(weeks=j)-date(dt.year,5,10)).days for j in range(3)])
    # Data 10 maja jest hipotezą z szeregu, kraj i święto nie są znane.
    if mode=='date':
        # Interpoluj część ponad zwykłą sprzedaż. Zostaw doliny na miejscu.
        w=((dt-dt.replace(year=dt.year-1)).days-364+.5)/7
        z=(v-1).clip(0)
        return prepare(x,b,m,k)[0]*(1+w*((prev-1).clip(0)-z)/v)
    if mode=='decay':
        # Nie przenoś szczytu na tydzień, który zaczyna się po jego końcu.
        return np.where((days>0)&(days<7),prepare(x,b,m,k)[0],f)
    if mode=='shape':
        shift=np.select([(-7<days)&(days<=0),(-14<days)&(days<=-7),(0<days)&(days<=7)],[1.24,1.08,.87],1.)
        return np.where(mask[:,None],f*shift,f)
    if mode=='mass':
        # Przenieś część szczytu na tydzień stałej daty.
        pre=(-14<days)&(days<=-7)
        hit=(-7<days)&(days<=0)
        return f*np.where((m[:,6]==2)[:,None],1+.15*hit-.12*pre,1)
    if mode=='peak':
        return np.where(mask[:,None],f*(1+.18*(v/ref-1).clip(0,1.5)),f)
    if mode=='baseline':
        # Oszacuj poziom dla tygodni bez szczytu na podstawie mediany.
        current=np.median(y[:,-13:],axis=1)
        adj=((current+5)/(y[:,-13:].mean(1)+5)).clip(.7,1.2)
        return f*np.where(mask,adj,1)[:,None]
    if mode=='width':
        # Szerokość okna wiosennego z dwóch ostatnich lat.
        if not (-28<days[0]<=7):return f
        level=y[:,-13:].mean(1)
        new=(np.median(y[:,-8:],axis=1)+5)/(level+5)
        return f*np.where(mask,new.clip(.8,1.2),1)[:,None]
    if mode=='demand':
        # Siła trwającej akcji z ostatniego znanego tygodnia.
        if k==0:return f
        exp=y[:,-14:-1].sum(1)/p[:,12:25].sum(1)*p[:,25]
        lift=((y[:,-1]+20)/(exp+20)).clip(.7,1.5)
        return f*np.where(mask[:,None]&(v>1.2),lift[:,None]**.5,1)
    raise ValueError(mode)

def policy(x,b,m,a,c,k,mode):
    return decision(event(x,b,m,k,mode),a,c,k,'adjusted')

