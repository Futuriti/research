"""Independent inventory and cost replay on the raw input."""
import sys,csv,json,zipfile,hashlib
from pathlib import Path
from itertools import chain
def check(raw,p):
    source,dist=raw.split(b'Distance matrix')
    lines=source.splitlines()
    n,t,l,q=[int(line.split(b':')[-1]) for line in lines[:4]]
    numbers=iter(map(int,chain.from_iterable(line.split() for line in lines[4:] if line.strip()[:1].isdigit())))
    stock=[next(numbers) for i in range(n)]
    cap=[next(numbers) for i in range(n)]
    supply=[[next(numbers) for j in range(t)] for i in range(n)]
    demand=[[next(numbers) for j in range(t)] for i in range(n)]
    if next(numbers,None)!=None:raise ValueError('Unexpected data')
    matrix=[row.split() for row in dist.splitlines() if row.strip()]
    reserve=[0]*n
    if len(p['routes'])!=t:raise ValueError('Horizon mismatch')
    total=units=stops=peak=longest=0
    low=min(stock)
    lowres=10**9
    for j,path in enumerate(p['routes']):
        if len(path)!=len(set(path)) or any(type(i)!=int or not 0<=i<n for i in path):raise ValueError('SKU')
        nodes=[0]+[1+i for i in path]+[0]
        cost=sum(2*float(matrix[a][b]) for a,b in zip(nodes,nodes[1:]))
        if cost>2*l or not cost.is_integer():raise ValueError('Invalid tour')
        total+=int(cost)
        longest=max(longest,cost/2)
        load=0;slots=set(path)
        for i in range(n):
            delivery=(cap[i]-stock[i]) if i in slots else 0
            load+=delivery
            reserve[i]+=supply[i][j]-delivery
            stock[i]+=delivery-demand[i][j]
            if reserve[i]<0 or stock[i]<0 or stock[i]>cap[i] or delivery<0:raise ValueError('Inventory violation')
        if load>q:raise ValueError('Load limit exceeded')
        peak=max(peak,load);units+=load;stops+=len(path)
        low=min(low,min(stock));lowres=min(lowres,min(reserve))
    if total!=p['cost']:raise ValueError('Cost mismatch')
    return [total/2,units,stops,low,lowres,peak,q,longest,l]
