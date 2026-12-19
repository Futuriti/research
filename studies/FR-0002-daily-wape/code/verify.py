"""Drugi walidator. Łączy po kluczach w SQL i liczy metryki niezależnie od common.score."""
from prepare import db,check
import numpy as np
from pathlib import Path
import json,sys
folder=Path(sys.argv[1])
from holdout import check_lock
check_lock(folder)
check('eval')
ref=json.loads((folder/'result.json').read_text())
con=db()
for p in sorted(folder.glob('*.npy')):
    pred=np.load(p)
    # Każda kolumna ma indeksy według posortowanych par z train.
    con.sql("create or replace temp table pairs as select store_id,product_id,row_number() over(order by store_id,product_id)-1 i from (select distinct store_id,product_id from 'data/train.parquet')")
    con.register('values_p',{'pred':pred.ravel(),'j':np.arange(pred.size)})
    table=con.sql("""with forecasts as
        (select store_id,product_id,date '2024-06-26'+(j%7)::int dt,pred
        from values_p join pairs on i=j//7),
        errs as (select f.dt,stock_hour6_22_cnt=0 ok,abs(sale_amount::double) y,pred::double-sale_amount::double e
        from forecasts f join 'data/eval.parquet' t on t.dt::date=f.dt and t.store_id=f.store_id and t.product_id=f.product_id)
        select dt,count(*),countif(ok),100*sum(abs(e)) filter(ok)/sum(y) filter(ok),
        100*sum(e) filter(ok)/sum(y) filter(ok) from errs group by dt order by dt""").fetchall()
    assert len(table)==7 and all(t[1]==50000 for t in table)
    v=ref[p.stem]
    assert sum(t[2] for t in table)==v['n']
    assert np.allclose([t[3] for t in table],v['daily'],atol=1e-8,rtol=0)
    assert abs(np.mean([t[4] for t in table])-v['wpe'])<1e-8
    print(p.stem, v['n'], np.mean([t[3] for t in table]),v['wpe'],'OK')
    con.unregister('values_p')
