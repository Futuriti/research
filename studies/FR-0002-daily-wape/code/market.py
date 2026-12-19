"""Znane promocje. Żadnej sprzedaży ani statusu z prognozowanego tygodnia."""
from common import *
from functools import lru_cache

def reduce_panel(g,x):
    cnt=np.bincount(g)
    return np.column_stack([np.bincount(g,v)[g]/cnt[g] for v in x.T]).astype('f')

def context(a,discount,activity):
    out=[]
    for group in (P,C*1000+P,T,T*250+G):
        promo=reduce_panel(group,activity)
        rate=reduce_panel(group,discount)
        out.extend([promo,activity-promo,discount-rate,
                    reduce_panel(group,abs(discount-rate)),
                    reduce_panel(group,(discount==1).astype('f'))])
    return out

@lru_cache(maxsize=1)
def train_context(a):
    assert a+7<=90
    return context(a,D[:,a:a+7].round(3),get('activity_flag')[:,a:a+7])

def market(a,rows,h,known,disc,y,d,w,scale):
    if known is None:
        z=train_context(a)
    else:
        z=context(a,known['discount'].round(3),known['activity_flag'])
    f=[x[rows,h] for x in z]
    df=d-disc[:,None]
    for v in (w,w & (abs(df)<.04)):
        cnt=v.sum(1)
        u=(v*d).sum(1)/(cnt+.001)
        m=(v*y).sum(1)/(cnt+.001)
        dev=(d-u[:,None])*v
        slope=((dev*y).sum(1)/scale)/((dev**2).sum(1)+.007)
        f.extend([slope,(disc-u)*slope,m/scale+(disc-u)*slope,cnt])
    f.extend([disc-d.min(1),disc-d.max(1),(abs(df)<.002).mean(1)])
    return f
