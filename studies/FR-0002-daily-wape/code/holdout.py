"""Oddzielne odczyty cech i etykiet. Wywołać dopiero po zamrożeniu eksperymentu."""
from common import *
from prepare import db,check
def panel(fields):
    check('eval')
    con=db()
    q=con.sql(f"""select store_id, product_id, (dt::date-date '2024-06-26')::int as h,
                 {','.join(fields)} from 'data/eval.parquet' order by store_id,product_id,dt""").fetchnumpy()
    con.close()
    assert all(not np.ma.is_masked(v) and np.isfinite(v).all() for v in q.values())
    assert (q['store_id'].reshape(-1,7)==T[:,None]).all()
    assert (q['product_id'].reshape(-1,7)==P[:,None]).all()
    assert (q['h'].reshape(-1,7)==np.arange(7)).all()
    return {k:q[k].reshape(-1,7) for k in fields}
def predictors():
    return {k:v.astype('f') for k,v in panel(['holiday_flag','activity_flag','discount','precpt',
               'avg_temperature','avg_humidity','avg_wind_level']).items()}

def check_lock(folder):
    from hashlib import sha256
    paths=json.loads((folder/'locked.json').read_text())
    assert {str(p) for p in folder.glob('*.npy')}=={str(folder/(k+'.npy')) for k in ('primary','strict','weekly','four')}
    assert set(paths)=={str(p) for p in [*folder.glob('*.npy'),*Path('.').glob('*.py'),folder/'run.py',folder/'plan.json']}
    for name,digest in paths.items():
        assert sha256(Path(name).read_bytes()).hexdigest()==digest
    return paths

def evaluate(folder):
    paths=check_lock(folder)
    labels=panel(['sale_amount','stock_hour6_22_cnt'])
    y=labels['sale_amount'];s=labels['stock_hour6_22_cnt']
    r={}
    for path in sorted(folder.glob('*.npy')):
        assert str(path) in paths
        pred=np.load(path)
        assert pred.shape==y.shape and np.isfinite(pred).all() and pred.min()>=0
        r[path.stem]=score(pred,y,s)
    save(folder/'result.json',r)
    print(r)
