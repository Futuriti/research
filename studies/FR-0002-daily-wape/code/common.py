import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
import time, psutil, json
from pathlib import Path
start=time.perf_counter()
def get(k):
    return np.load('data/'+k+'.npy',mmap_mode='r')
Y,S,D=map(get,['sale_amount','stock_hour6_22_cnt','discount'])
P,C,T,G=map(get,['product_id','city_id','store_id','third_category_id'])
def discrete(a):
    v=Y[:,:a]*10
    return (abs(v-np.rint(v))<1e-4).all(1)
def score(pred,y,s):
    e=(pred.astype('d')-y)*(s==0)
    den=(abs(y.astype('d'))*(s==0)).sum(0)
    assert (den>0).all()
    w=100*abs(e).sum(0)/den
    return dict(wape=w.mean(),wpe=(100*e.sum(0)/den).mean(),mae=abs(e).sum()/(s==0).sum(),bias=e.sum()/(s==0).sum(),sd=w.std(),daily=w.tolist(),pooled=100*abs(e).sum()/den.sum(),n=int((s==0).sum()))
def save(path,r):
    r['seconds']=time.perf_counter()-start
    r['peak_MB']=psutil.Process().memory_info().peak_wset/1e6
    Path(path).write_text(json.dumps(r,indent=2))
    print(path, r['seconds'],r['peak_MB'],flush=True)
