"""Inventory and spatial paths. Costs in half matrix units."""
import os
for var in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[var]='1'
from collections import defaultdict
from time import perf_counter
import warnings
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import coo_array
from bath import arcs, minimum


class Model:
    def __init__(self):
        self.cost=[]
        self.integer=[]
        self.rows=[]
        self.lb=[]
        self.ub=[]

    def col(self, cost=0, binary=False):
        self.integer.append(int(binary))
        self.cost.append(cost)
        return len(self.cost)-1

    def row(self, terms, ub=0, lb=None):
        self.rows.extend((len(self.lb),j,v) for j,v in terms if v)
        self.lb.append(ub if lb is None else lb)
        self.ub.append(ub)

    def solve(self, seconds):
        i,j,v=zip(*self.rows)
        mat=coo_array((v,(i,j)),shape=(len(self.lb),len(self.cost))).tocsc()
        with warnings.catch_warnings():
            warnings.filterwarnings('ignore',message='Unrecognized options detected.*')
            return milp(self.cost,integrality=self.integer,bounds=Bounds(0,1),
                        constraints=LinearConstraint(mat,self.lb,self.ub),
                        options=dict(time_limit=seconds,threads=1,random_seed=0,mip_rel_gap=0,
                                     disp=os.getenv('SRRP_LOG')=='1'))


def fixed(data, kind, splits=None):
    aisles=defaultdict(list)
    for i,r in enumerate(data['items']):
        aisles[r['x']].append((r['y'],i))
    keys=sorted(aisles)
    up,down=[],[]
    for k,x in enumerate(keys):
        a=sorted(aisles[x])
        if kind=='S':
            up.extend(a if k%2==0 else a[::-1])
        elif k==0:
            up.extend(a)
        elif k==len(keys)-1:
            up.extend(a[::-1])
        else:
            y=[0]+[v for v,i in a]+[data['height']]
            split=max(range(len(a)+1),key=lambda j:y[j+1]-y[j])
            if splits and x in splits:
                split=splits[x]
            up.extend(a[split:][::-1])
            down.extend(a[:split][::-1])
    return [i for y,i in up+down[::-1]]


def ordered(model, data, z, order, priced=True):
    # Depot-to-depot subsequence flow.
    seq=[-1]+order+[-1]
    incoming=defaultdict(list)
    outgoing=defaultdict(list)
    times=[]
    for i,a in enumerate(seq[:-1]):
        for j in range(i+1,len(seq)):
            b=seq[j]
            d=data['matrix'][a+1][b+1]
            x=model.col(d if priced else 0)
            outgoing[i].append((x,1))
            incoming[j].append((x,1))
            times.append((x,d))
    model.row(outgoing[0],1)
    for i,a in enumerate(order,1):
        model.row(incoming[i]+[(z[a],-1)])
        model.row(outgoing[i]+[(z[a],-1)])
    return times


def solve(data, kind, seconds=120, relax=False, order=None, ceiling=None, objective_rows=None):
    start=perf_counter()
    m=Model()
    items=data['items']
    T=len(items[0]['demand'])
    z=[[m.col(data['service'],True) for _ in items] for t in range(T)]
    loads=[[] for _ in range(T)]
    for i,r in enumerate(items):
        ins=defaultdict(list)
        outs=defaultdict(list)
        for k,t,q in arcs(r):
            x=m.col()
            ins[t].append((x,1))
            outs[k].append((x,1))
            if t<=T:
                loads[t-1].append((x,q))
        m.row(outs[0],1)
        for t in range(1,T+1):
            m.row(ins[t]+[(z[t-1][i],-1)])
            m.row(outs[t]+[(z[t-1][i],-1)])
        try:
            visits=minimum(r)
        except ValueError as ex:
            return dict(status=2,elapsed=perf_counter()-start,message=str(ex))
        m.row([(a[i],1) for a in z],T,visits)
    if kind=='joint':
        from routing import network, connect
        graph=network(data,range(len(items)))
    elif order is None:
        order=fixed(data,kind)
    original=[]
    for t in range(T):
        times=(connect(m,graph,z[t]) if kind=='joint' else ordered(m,data,z[t],order))
        if ceiling is not None:
            if data['service'] or kind!='joint' or order is None:
                raise ValueError('First stage requires matrix costs')
            first=ordered(m,data,z[t],order,False)
            m.row(first,data['limit'],-np.inf)
            original.extend(first)
        if not relax:
            m.row(loads[t],data['load'],-np.inf)
            m.row(times+[(v,data['service']) for v in z[t]],data['limit'],-np.inf)
    if ceiling is not None:
        m.row(original,ceiling,-np.inf)
    if objective_rows is not None:
        lower,upper=objective_rows
        assert lower<=upper and ceiling is not None
        terms=[(j,v) for j,v in enumerate(m.cost) if v]
        m.row(terms,np.inf,lower)
        m.row(terms,upper,-np.inf)
    res=m.solve(seconds)
    out=dict(status=int(res.status),elapsed=round(perf_counter()-start,4),variables=len(m.cost),
             bound=getattr(res,'mip_dual_bound',None),message=res.message,
             nodes=getattr(res,'mip_node_count',None),gap=getattr(res,'mip_gap',None),
             constraints=len(m.lb),raw_objective=res.fun)
    if res.x is not None:
        out['objective']=round(res.fun)
        out['sets']=[[i for i,v in enumerate(row) if res.x[v]>.5] for row in z]
        if kind!='joint':
            out['routes']=[[i for i in order if i in row] for row in out['sets']]
    return out


def plan(data,routes):
    m=data['matrix']
    cost=0
    for route in routes:
        seq=[0]+[i+1 for i in route]+[0]
        cost+=len(route)*data['service']+sum(m[a][b] for a,b in zip(seq,seq[1:]))
    return dict(cost=cost,routes=routes)


def triggered(data):
    groups=[[] for _ in data['items'][0]['demand']]
    for i,r in enumerate(data['items']):
        stock=r['stock']
        for t,d in enumerate(r['demand']):
            if stock<d:
                groups[t].append(i)
                stock=r['cap']
            stock-=d
    return groups
