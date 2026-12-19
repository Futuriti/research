"""Indeksy sezonowe dla przekrojów sklepów i asortymentu."""
import numpy as np
from scipy.special import pdtrik

def groups(m):
    # Osobno bardzo zmienny produkt 23 i pozostałe towary jego działu.
    return np.where(m[:,1]==23,9999,m[:,4]*10+m[:,6])

def group_sum(x,codes):
    keys,idx=np.unique(codes,return_inverse=True)
    total=np.zeros((len(keys),x.shape[1]))
    np.add.at(total,idx,x)
    return total,idx

def seasonal(x,b,m,dates,kind='group',rank=None):
    """Analogiczne tygodnie wcześniejszych lat. Okno odniesienia tylko w historii."""
    t=x.shape[1]
    codes=groups(m)
    # Odtwórz sprzedaż grup bez silnego wpływu zmian liczby aktywnych par.
    y,idx=group_sum(x,codes)
    n,_=group_sum(b,codes)
    z=y/np.maximum(n,1)*np.bincount(idx)[:,None]
    pool=(m[:,1]!=23)&(m[:,6]==2)
    all_y=x[pool].sum(0)/b[pool].sum(0)*pool.sum()
    z=np.vstack([z,all_y])
    # Zwykły poziom grupy, bez szczytowych tygodni.
    base=np.array([np.quantile(z[:,max(0,i-10):i+11],.5,axis=1) for i in range(t)]).T
    rate=np.clip((z+2)/(base+2),.2,4.5)
    # Dopasowanie na dany numer tygodnia, większa waga nowszego roku.
    same=(np.arange(t)[:,None]-dates[None,:])%52==0
    weights=same*.75**((t-1-np.arange(t)[:,None])//52)
    r=rate@weights/np.maximum(1e-8,weights.sum(0))
    scale=base@weights/np.maximum(1e-8,weights.sum(0))
    confidence=scale[:-1]/(scale[:-1]+22)
    unpooled=np.isin(np.unique(codes),[9999,241])
    default=np.where(unpooled[:,None],1,r[-1])
    profile=default+confidence*(r[:-1]-default)
    if kind=='global':profile[:]=r[-1]
    if rank:
        u,s,v=np.linalg.svd(np.log(profile),full_matrices=False)
        profile=np.exp((u[:,:rank]*s[:rank])@v[:rank])
    return profile[idx].clip(.4,4)

def forecast(x,b,m,k,kind='group',rank=None,width=13):
    t=x.shape[1]
    p=seasonal(x,b,m,np.arange(t-width,t+3),kind,rank)
    mu=x[:,-width:].sum(1)/p[:,:width].sum(1)
    return mu[:,None]*p[:,width:]

def order(f,a,c,k):
    total=f.sum(axis=1)
    q=np.ceil(pdtrik(5/6 if k==5 else .75,total.clip(1e-8)))
    return (q-a-c).clip(0)

