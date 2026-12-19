"""Test odporności na zmianę przyszłych etykiet, tylko na train."""
from common import *
from features import features
from prepare import db
from profile_features import history
i=np.arange(0,50000,37)
h=np.arange(len(i))%7
a=76
known={k:get(k)[:,a:a+7].copy() for k in ('holiday_flag','activity_flag','discount','precpt','avg_temperature','avg_humidity','avg_wind_level')}
for mode in ('strict','price_hour_group','price_hour_group_market'):
    x,m=features(a,i,h,mode)
    import features as ft,profile_features as pf
    def past(k):
        return get(k)[:,:a]
    ft.Y=pf.Y=Y[:,:a]
    ft.S=pf.S=S[:,:a]
    ft.D=pf.D=D[:,:a]
    ft.get=pf.get=past
    history.cache_clear()
    q,r=features(a,i,h,mode,known if mode!='strict' else {'holiday_flag':known['holiday_flag']})
    assert np.array_equal(x,q) and np.array_equal(m,r)
    ft.Y=pf.Y=Y
    ft.S=pf.S=S
    ft.D=pf.D=D
    ft.get=pf.get=get
    print(mode, x.shape, 'OK')
c=db()
c.register('values_p',{'pred':np.array([2.,3.]),'j':np.arange(2)})
assert c.sql('select sum(pred) from values_p').fetchall()[0][0]==5
print('SQL OK')
