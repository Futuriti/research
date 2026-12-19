import numpy as np
from season import forecast,groups,group_sum

def shares(x,b,m,k,weight=.5,width=52):
    f=forecast(x,b,m,k)
    codes=groups(m)
    total,idx=group_sum(f,codes)
    y=x[:,-width:]
    available=b[:,-width:]
    group,_=group_sum(y,codes)
    # Udział przy dostępności produktu. Krótsza historia oznacza mniejszą wagę.
    scale=(available*group[idx]).sum(axis=1)
    share=y.sum(axis=1)/np.maximum(1,scale)
    norm,_=group_sum(share[:,None],codes)
    long=total[idx]*share[:,None]/norm[idx].clip(1e-8)
    w=weight*np.minimum(1,available.mean(axis=1)*1.25)
    return f+w[:,None]*(long-f)

