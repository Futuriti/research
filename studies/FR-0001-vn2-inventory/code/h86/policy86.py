"""H86. Funkcja polityki w formacie SupChains VN2."""
import numpy as np
import pandas as pd
from volatile import policy as h86

def policy(sales,in_stock,master,state):
    k=sales.shape[1]-157
    assert 0<=k<6 and len(sales)==599 and sales.index.is_unique
    assert all(sales.index.equals(t.index) for t in (in_stock,master,state))
    dates=pd.date_range('2021-04-12',periods=157+k,freq='W-MON').strftime('%Y-%m-%d')
    assert sales.columns.equals(dates) and sales.columns.equals(in_stock.columns)
    assert all(pd.api.types.is_bool_dtype(d) for d in in_stock.dtypes)
    assert list(master.reset_index())==['Store','Product','ProductGroup','Division','Department','DepartmentGroup','StoreFormat','Format']
    x=sales.to_numpy(dtype=np.float64,copy=True)
    b=in_stock.to_numpy(dtype=bool,copy=True)
    m=master.reset_index().to_numpy(dtype=np.int64,copy=True)
    assert np.isfinite(x).all() and (x>=0).all() and b[(m[:,1]!=23)&(m[:,6]==2)].any(axis=0).all()
    a=(state['End Inventory']+state['In Transit W+1']).to_numpy(dtype=float,copy=True)
    c=state['In Transit W+2'].to_numpy(dtype=float,copy=True)
    q=h86(x,b,m,a,c,k,'shrink')
    assert q.shape==(599,) and np.all(q>=0) and np.array_equal(q,np.rint(q))
    return pd.Series(q.astype(int),index=sales.index,name='Orders')

