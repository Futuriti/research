"""Compact encoding of the Grosz/Schnaars generator. See sources/gs/LICENSE (MIT)."""
import random as r
import numpy as np
from pathlib import Path
import sys, hashlib

def make(name, path):
    n = 1000000 if name.startswith('large') else 100000 if name.startswith('medium') else 10000
    m = n//20
    a = n//3
    z = 3 if 'fewer' in name else 10 if 'few' in name or name=='small' else 100 if n==1000000 else 50
    cap = 250 if 'longbatch' in name else 50
    volumes = [max(1,round(r.gammavariate(2.,20.))) for _ in range(a)]
    axis = list(range(1,50))+list(range(-1,-49,-1))
    zone = list(range(z))
    items = np.empty((n,5), dtype='<i4')
    ids = range(a)
    for i in range(n):
        row,aisle,area = r.choice(axis),r.choice(axis),r.choice(zone)
        items[i] = i,i if i<a else r.choice(ids),row,aisle,area
    pool=list(range(n))
    r.shuffle(pool)
    dist=[2]*100+[3]*50+[4]*20+[5]*5+[6]*2
    lengths=[r.choice(dist) for _ in range(m)]
    count=sum(lengths)
    with path.open('wb') as f:
        np.array([a,n,m,z,cap,count//5,0,m],'<i4').tofile(f)
        np.array(volumes,'<i4').tofile(f)
        np.array(lengths,'<i4').tofile(f)
        items.tofile(f)
        items[pool[:-count-1:-1],1].tofile(f)
    print(path,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)

if __name__=='__main__':
    seed,count,*names=sys.argv[1:]
    Path('data').mkdir(exist_ok=True)
    for name in names:
        r.seed(int(seed))
        for i in range(int(count)):
            make(name,Path(f'data/{name}-{seed}-{i}.bin'))

