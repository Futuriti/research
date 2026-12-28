"""Favorable scheduling ties with a fixed, depot-based active LG order.
Default: improve by cost-neutral single-slot edits and paired moves.
--exact solves the full model.
"""
from functools import lru_cache
from itertools import product,combinations
from pathlib import Path
from unittest.mock import patch
from time import perf_counter
import argparse, json, zipfile
import model
from bath import parse
from routing import route
from verify import verify
from order_experiment import setup
from recheck import essential

def polish(d,rec):
    t0=perf_counter()
    order=rec['order']
    rank={i:j for j,i in enumerate(order)}
    paths=[tuple(a) for a in rec['first']['routes']]
    horizon=range(len(paths))
    @lru_cache(None)
    def distance(a):
        return model.plan(d,[a])['cost']
    @lru_cache(None)
    def reroute(a):
        return tuple(route(d,a))
    def quantities(i,times):
        a=d['items'][i]
        s=a['stock']
        r=a['reserve']
        q=[]
        for t in horizon:
            load=a['cap']-s if t in times else 0
            s+=load-a['demand'][t]
            r+=a['arrivals'][t]-load
            if min(s,r)<0:return None
            q.append(load)
        return q
    steps=0
    pair_steps=0
    while True:
        dates={i:{t for t in horizon if i in paths[t]} for i in order}
        before={i:quantities(i,times) for i,times in dates.items()}
        loads=[sum(q[t] for q in before.values()) for t in horizon]
        change=0
        for i in order:
            present=dates[i]
            for a,b in product([None]+sorted(present),[None]+sorted(set(horizon)-present)):
                if a is None and b is None:continue
                touched=[t for t in (a,b) if t is not None]
                new={}
                if a is not None:new[a]=tuple(k for k in paths[a] if k!=i)
                if b is not None:new[b]=tuple(sorted((*paths[b],i),key=rank.get))
                if any(distance(new[t])>d['limit'] for t in touched):continue
                if sum(distance(new[t])-distance(paths[t]) for t in touched)!=0:continue
                q=quantities(i,(present-{a})|({b} if b is not None else set()))
                if q is None or any(loads[t]-before[i][t]+q[t]>d['load'] for t in horizon):continue
                delta=sum(distance(reroute(new[t]))-distance(reroute(paths[t])) for t in touched)
                if delta<change:
                    change=delta
                    update=new
        if not change:
            # At a single-slot local minimum, test moving two visits together
            # between the same two cycles or exchanging their dates.
            for a,b in combinations(horizon,2):
                movable=[]
                for src,dst in [(a,b),(b,a)]:
                    for i in paths[src]:
                        if i in paths[dst]:continue
                        q=quantities(i,(dates[i]-{src})|{dst})
                        if q is not None:
                            movable.append((i,[q[t]-before[i][t] for t in horizon]))
                for (i,u),(j,v) in combinations(movable,2):
                    if any(loads[t]+u[t]+v[t]>d['load'] for t in horizon):continue
                    new={t:tuple(sorted(set(paths[t])^{i,j},key=rank.get)) for t in (a,b)}
                    if any(distance(new[t])>d['limit'] for t in new):continue
                    if sum(distance(new[t])-distance(paths[t]) for t in new)!=0:continue
                    delta=sum(distance(reroute(new[t]))-distance(reroute(paths[t])) for t in new)
                    if delta<change:
                        change=delta
                        update=new
            if not change:break
            pair_steps+=1
        for t,v in update.items():paths[t]=v
        steps+=1
    first=model.plan(d,[list(g) for g in paths])
    best=model.plan(d,[list(reroute(g)) for g in paths])
    assert verify(d,first)==rec['first']['cost']
    assert verify(d,best)<=rec['rerouted']['cost']
    return dict(id=rec['id'],steps=steps,pair_steps=pair_steps,first=first,rerouted=best,seconds=round(perf_counter()-t0,4))

def exact(d,rec,limit,objective_rows=None):
    reduced,ids,order,_=setup(d,'lg_active')
    assert [ids[j] for j in order]==rec['order']
    with patch.object(model,'arcs',essential):
        r=model.solve(reduced,'joint',order=order,ceiling=rec['first']['cost'],seconds=limit,
                      objective_rows=objective_rows)
    if 'sets' in r:
        visits=[[ids[j] for j in order if j in s] for s in r.pop('sets')]
        r['first']=model.plan(d,visits)
        r['rerouted']=model.plan(d,[route(d,g) for g in visits])
        assert verify(d,r['first'])==rec['first']['cost']
        assert verify(d,r['rerouted'])<=r['objective']
    r.update(id=rec['id'],limit=limit,seconds=r['elapsed'])
    return r

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('ids',type=int,nargs='*')
    parser.add_argument('--exact',action='store_true')
    parser.add_argument('--seconds',type=int,default=400)
    args=parser.parse_args()
    dst=Path('tmp/exact' if args.exact else 'tmp/ties')
    dst.mkdir(parents=True,exist_ok=True)
    records=json.loads(Path('results/paired.json').read_text())['central']
    with zipfile.ZipFile('data/SRRP-instances.zip') as archive:
        for i in (args.ids or range(120,160)):
            assert 120<=i<160
            rec=records[i-120]
            d=parse(archive.read(rec['path']))
            r=exact(d,rec,args.seconds) if args.exact else polish(d,rec)
            (dst/f'{i}.json').write_text(json.dumps(r))
            distance=r['rerouted']['cost']/2 if 'rerouted' in r else 'no incumbent'
            print(i,r.get('status','local'),distance,r['seconds'],flush=True)
