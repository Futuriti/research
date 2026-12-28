"""Network of closed walks in a single warehouse block."""
from collections import defaultdict, Counter
from itertools import pairwise

BASE=(0,0)


def edges(data, ids):
    cols=defaultdict(set)
    cols[data.get('depot_x',0)].add(0)
    h=data['height']
    for i in ids:
        r=data['items'][i]
        cols[r['x']].add(r['y'])
    prev=None
    for x in sorted(cols):
        if prev is not None:
            yield (prev,0),(x,0)
            yield (prev,h),(x,h)
        for a,b in pairwise(sorted(cols[x]|{0,h})):
            yield (x,a),(x,b)
        prev=x


def step(state,a,b,count,forget):
    # Keep only vertices that can still receive edges.
    # None denotes a completed circuit, including an empty trip.
    if state is None:
        return None if count==0 else False
    s={v:(c,p) for v,c,p in state}
    if count:
        first=s.get(a,(a,0))[0]
        second=s.get(b,(b,0))[0]
        if first!=second:
            s={v:(first if c==second else c,p) for v,(c,p) in s.items()}
        for v in (a,b):
            s[v]=(first,s.get(v,(None,0))[1]^(count%2))
    before={c for c,p in s.values()}
    for v in forget:
        if v in s and s.pop(v)[1]:
            return False
    if not s:
        if not before:
            return ()
        return None if len(before)==1 else False
    if len(before)!=len({c for c,p in s.values()}):
        return False
    labels={}
    return tuple((v,labels.setdefault(c,v),p) for v,(c,p) in sorted(s.items()))


def network(data,ids,*,require_depot=True):
    ids=list(ids)
    locations=defaultdict(list)
    for i in ids:
        r=data['items'][i]
        locations[r['x'],r['y']].append(i)
    line=list(edges(data,ids))
    rem=Counter(v for edge in line for v in edge)
    base=(data.get('depot_x',0),0)
    states={():0}
    pending=require_depot
    layers=[]
    index=1
    for a,b in line:
        rem.subtract((a,b))
        forget=[v for v in (a,b) if rem[v]==0]
        layer=[]
        nxt={}
        length=abs(a[0]-b[0])+abs(a[1]-b[1])
        for state,u in states.items():
            if pending and base in (a,b) and state is not None:
                state=state+((base,base,0),)
            active={v for v,c,p in state or ()}
            for count in range(3):
                new=step(state,a,b,count,forget)
                if new is False:
                    continue
                if new is None and pending and base not in (a,b):
                    continue
                if new not in nxt:
                    nxt[new]=index
                    index+=1
                hits=tuple(i for v in forget if count or v in active for i in locations[v])
                layer.append((u,nxt[new],count*length,hits,(a,b),count))
        layers.append(layer)
        if base in (a,b):
            pending=False
        states=nxt
    end=states[None]
    allowed={end}
    for j in reversed(range(len(layers))):
        layers[j]=[arc for arc in layers[j] if arc[1] in allowed]
        allowed={arc[0] for arc in layers[j]}
    return layers,end


def connect(m,graph,z):
    layers,end=graph
    rows=defaultdict(list)
    hit=defaultdict(list)
    times=[]
    for layer in layers:
        for u,v,cost,ids,_,_ in layer:
            x=m.col(cost)
            rows[u].append((x,1))
            rows[v].append((x,-1))
            times.append((x,cost))
            for i in ids:
                hit[i].append((x,-1))
    for u,row in rows.items():
        if u!=end:
            m.row(row,int(u==0))
    for i,visit in enumerate(z):
        m.row([(visit,1)]+hit[i],0,float('-inf'))
    return times


def route(data,ids):
    if not ids:
        return []
    layers,end=network(data,ids)
    dist={0:0}
    pred={}
    for layer in layers:
        required={i for arc in layer for i in arc[3]}
        for u,v,cost,hits,e,count in layer:
            if u not in dist or len(hits)!=len(required):
                continue
            if dist[u]+cost<dist.get(v,float('inf')):
                dist[v]=dist[u]+cost
                pred[v]=u,e,count
    adj=defaultdict(list)
    v=end
    k=0
    while v:
        v,(a,b),count=pred[v]
        for _ in range(count):
            adj[a].append((b,k))
            adj[b].append((a,k))
            k+=1
    stack=[(data.get('depot_x',0),0)]
    used=set()
    walk=[]
    while stack:
        a=stack[-1]
        if not adj[a]:
            walk.append(stack.pop())
        else:
            b,j=adj[a].pop()
            if j not in used:
                used.add(j)
                stack.append(b)
    todo=defaultdict(list)
    for i in ids:
        r=data['items'][i]
        todo[r['x'],r['y']].append(i)
    order=[i for v in walk for i in todo.pop(v,[])]
    m=data['matrix']
    seq=[0]+[i+1 for i in order]+[0]
    if todo or len(used)!=k or sum(m[i][j] for i,j in pairwise(seq))!=dist[end]:
        raise ArithmeticError('Route reconstruction failed')
    return order
