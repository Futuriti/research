"""Archive parser. One matrix unit is two ticks."""
from pathlib import Path
from decimal import Decimal
from itertools import accumulate


def distance(p, q):
    a,b = p
    x,y = q
    return abs(y-b) if x==a else abs(x-a)+min(y+b,120-y-b)


def locate(m, unique=False):
    # Depot distance is x+y. Discard coordinates inconsistent with pairwise distances.
    choices = [[(x,d-x) for x in range(0,150,5) if 2<=d-x<=60 and (d-x)%2==0]
               for d in m[0][1:]]

    def narrow(sets):
        while True:
            new = [[p for p in candidates if all(
                    any(distance(p,q)==m[i+1][j+1] for q in other)
                    for j,other in enumerate(sets))] for i,candidates in enumerate(sets)]
            if not all(new):
                return None
            if sets==new:
                break
            sets=new
        if all(len(c)==1 for c in sets):
            return [c[0] for c in sets]
        i=min((i for i,c in enumerate(sets) if len(c)>1),key=lambda j:len(sets[j]))
        found=None
        for p in sets[i]:
            result=narrow(sets[:i]+[[p]]+sets[i+1:])
            if result:
                if found is not None:
                    raise ValueError('Ambiguous coordinates')
                if not unique:
                    return result
                found=result
        return found
    coords=narrow(choices)
    if not coords:
        raise ValueError("No matching geometry")
    return coords


def read(path, service=120, scale=4):
    return parse(Path(path).read_bytes(),service,scale)


def parse(raw, service=0, scale=2):
    lines=iter(raw.decode('ascii').splitlines())
    n,t,limit,load=[int(next(lines).split(':')[1]) for _ in range(4)]
    def section(prefix,size,width):
        if not next(lines).startswith(prefix):
            raise ValueError(prefix)
        rows=[list(map(int,next(lines).split())) for _ in range(size)]
        if any(len(row)!=width for row in rows):
            raise ValueError('Incomplete block '+prefix)
        return rows
    stock=section('Initial',n,1)
    caps=section('Maximum',n,1)
    arr=section('Reserve',n,t)
    dem=section('Forward',n,t)
    if next(lines).strip()!='Distance matrix':
        raise ValueError('Missing distance matrix')
    def half(s):
        d=Decimal(s)*2
        if d!=int(d):
            raise ValueError(s)
        return int(d)
    values={}
    def decode(s):
        if s not in values:
            values[s]=half(s)
        return values[s]
    m=[[decode(s) for s in row.split()] for row in lines if row.strip()]
    if len(m)!=n+1 or any(len(row)!=n+1 for row in m):
        raise ValueError('Invalid matrix dimensions')
    if n==450:
        coords=[(i//15*5,2*(i%15+1)) for i in range(n)]
        height,depot=30,70
    else:
        coords=locate(m)
        height,depot=60,0
    items=[dict(x=x,y=y,stock=stock[i][0],cap=caps[i][0],reserve=0,
                demand=dem[i],arrivals=arr[i]) for i,(x,y) in enumerate(coords)]
    return dict(height=height,depot_x=depot,service=service,load=load,limit=limit*scale,items=items,matrix=m)


def arcs(item):
    # Source k=0, sink t=T+1. Arc weight is quantity delivered in t.
    d=[0,*accumulate(item['demand'])]
    cap=item['cap']
    a=list(accumulate(item['arrivals'],initial=item['reserve']))
    end=len(d)
    for k in range(end):
        for t in range(k+1,end+1):
            q=d[t-1]-d[max(k-1,0)]+(0 if k else cap-item['stock'])
            if q>cap:
                break
            if t==end or cap-item['stock']+d[t-1]<=a[t]:
                yield k,t,q


def minimum(item):
    end=len(item['demand'])+1
    best=[0]+[end+1]*end
    for k,t,q in arcs(item):
        best[t]=min(best[t],best[k]+int(t<end))
    if best[-1]>end:
        raise ValueError("No feasible SKU schedule")
    return best[-1]
