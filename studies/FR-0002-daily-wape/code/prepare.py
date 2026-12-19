"""Tworzy macierze (szereg, dzień) wyłącznie z train."""
import hashlib, json
from pathlib import Path
import numpy as np
import duckdb

def check(part):
    file=Path('data',part+'.parquet')
    row=next(x for x in json.load(open('data/manifest.json')) if x['path']==file.as_posix())
    with file.open('rb') as stream:
        assert hashlib.file_digest(stream,'sha256').hexdigest()==row['lfs']['oid']

def db():
    return duckdb.connect(config={'threads':1,'memory_limit':'350MB','temp_directory':'data/temp'})

if __name__=='__main__':
    check('train')
    c=db()
    c.sql("create view tr as from 'data/train.parquet'")
    cols='store_id product_id city_id third_category_id first_category_id management_group_id'.split()
    fields='sale_amount stock_hour6_22_cnt discount holiday_flag activity_flag precpt avg_temperature avg_humidity avg_wind_level'.split()
    a=c.sql("select store_id::int s,product_id::int p, (dt::date-date '2024-03-28')::int t from tr").fetchnumpy()
    ix=np.lexsort((a['t'],a['p'],a['s']))
    assert np.all(a['t'][ix].reshape(-1,90)==np.arange(90))
    assert np.unique((a['s']*10000+a['p'])[ix].reshape(-1,90),axis=0).shape==(50000,90)
    for k in cols+fields:
        z=c.sql(f'select {k}::float v from tr').fetchnumpy()['v'][ix].reshape(-1,90)
        assert np.isfinite(z).all() and not np.ma.is_masked(z)
        if k in cols:
            assert (z==z[:,:1]).all()
            z=z[:,0].astype('i')
        print(k,z.min(),z.max(),z.mean(),flush=True)
        np.save('data/'+k,z)
    for field in ('hours_stock_status','hours_sale'):
        for h in range(6,23):
            z=c.sql(f'select {field}[{h+1}]::float v from tr').fetchnumpy()['v'][ix].reshape(-1,90)
            np.save(f'data/{field}{h}',z.astype('u1' if field.endswith('status') else 'f'))
    print(c.sql('select dt,round(avg(sale_amount),3), round(avg(discount),4),max(activity_flag),max(holiday_flag),round(avg((stock_hour6_22_cnt=0)::int),3) from tr group by dt order by dt desc limit 24').fetchall())
