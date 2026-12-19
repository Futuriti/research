from common import *
def pool(g,x):
    return np.bincount(g,x)[g].astype('f')/np.bincount(g)[g].astype('f')

def features(a,rows,h,mode,known=None):
    """Jedna para i horyzont na wiersz. Historia zawsze kończy się przed a."""
    n=len(rows)
    def future(name):
        return known[name][rows,h] if known is not None else get(name)[rows,a+h]
    y=Y[rows,a-42:a]
    s=S[rows,a-42:a]
    d=D[rows,a-42:a].round(3)
    w=(s==0)
    holiday=get('holiday_flag')[rows,a-42:a]
    day=(a+h+3)%7
    f=[h,day,future('holiday_flag'),G[rows],C[rows],P[rows]]
    # Części dnia o niskiej dostępności mają mniejszą wagę.
    q=(1-s/16).clip(0,1)
    z=(y.sum(1)+1)/(q.sum(1)+1)
    def avg(x,wt):
        return (wt*x).sum(1)/(wt.sum(1)+1e-5)
    scale=(y[:,-21:].sum(1)+4*z)/(q[:,-21:].sum(1)+4)
    scale=scale.clip(.12,30)
    f.extend([scale,z/scale,y.std(1)/scale,avg(y,w)/scale,
              avg(abs(y-avg(y,w)[:,None]),w)/scale,avg(d,w),d.std(1)])
    for k in (3,7,14,28,42):
        b=y[:,-k:]
        v=q[:,-k:]
        f.extend([b.mean(1)/scale,v.mean(1),(v==1).mean(1),
                  (b.sum(1)+scale)/(v.sum(1)+1)/scale,
                  avg(b,v==1)/scale,d[:,-k:].mean(1)])
    for j in (1,2):
        f.extend([y[:,-j]/scale,s[:,-j],d[:,-j]])
    def weekly(x):
        return x.reshape(n,6,7)[np.arange(n),:,h]
    f.extend([weekly(y).mean(1)/scale,weekly(q).mean(1),weekly(d).mean(1),
              weekly(y)[:,-1]/scale,weekly(s)[:,-1],weekly(d)[:,-1]])
    same=(holiday==future('holiday_flag')[:,None])
    f.extend([avg(y,same*w)/scale,avg(y,same)/scale,avg(d,same),avg(q,same)])
    if 'strict' not in mode:
        disc=future('discount').round(3)
        act=future('activity_flag')
        f.extend([disc,act,disc-d.mean(1),disc-d[:,-7:].mean(1),disc-d[:,-1],
                  disc-weekly(d).mean(1),get('activity_flag')[rows,a-28:a].mean(1)])
        for k in ('precpt','avg_temperature','avg_humidity','avg_wind_level'):
            v=future(k)
            f.extend([v,v-get(k)[rows,a-14:a].mean(1)])
        if 'price' in mode:
            gap=d-disc[:,None]
            for tol in (.015,.07):
                weight=1/(1+(gap/tol)**2)
                f.extend([weight.mean(1),avg(y,weight*w)/scale,
                          (avg(y,weight)+.2*scale)/(avg(q,weight)+.2)/scale,
                          avg(q,weight),avg(d,weight)-disc,avg(holiday,weight)])
            for group in (P,C*1000+P):
                vals=known['discount'] if known is not None else D[:,a:a+7]
                m=np.stack([pool(group,vals[:,i].round(3)) for i in range(7)],1)[rows,h]
                f.extend([m,disc-m,pool(group,D[:,a-21:a].mean(1))[rows]-m])
        if 'hour' in mode or 'group' in mode:
            from profile_features import extra
            f.extend(extra(a,rows,h,scale,same,y,d,disc,mode))
        if 'market' in mode:
            from market import market
            f.extend(market(a,rows,h,known,disc,y,d,w,scale))
    return np.column_stack(f).astype('f'),scale
