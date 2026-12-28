"""Sparse Bath controls. Construct the tour on the selected universe, then project."""
from pathlib import Path
import sys, csv, json, zipfile, time
from unittest.mock import patch
from bath import parse
from routing import route
from recheck import essential
from verify import verify
import model

def setup(d,tag):
    active=[j for j,a in enumerate(d['items']) if sum(a['demand'])>a['stock']]
    universe=active if tag.endswith('active') else [j for j,a in enumerate(d['items']) if sum(a['demand'])>0]
    if tag.startswith('rr'):
        full=route(d,universe)
    else:
        o=model.fixed(dict(d,items=[d['items'][j] for j in universe]),'LG')
        full=[universe[j] for j in o]
        k=len(full)
        while k and full[k-1]//15<=14:k-=1
        full=full[k:]+full[:k]
    pos={j:i for i,j in enumerate(active)}
    order=[pos[j] for j in full if j in pos]
    idx=[0]+[j+1 for j in active]
    reduced=dict(d,items=[d['items'][j] for j in active],
                 matrix=[[d['matrix'][i][j] for j in idx] for i in idx])
    return reduced,active,order,full

def run(i,d,tag,limit):
    reduced,ids,order,full=setup(d,tag)
    with patch.object(model,'arcs',essential):
        first=model.solve(reduced,'LG',seconds=limit,order=order)
    out=dict(id=i,tag=tag,full=full,order=[ids[j] for j in order],seconds=first['elapsed'],
             bound=first['bound'],status=first['status'],limit=limit)
    if 'routes' in first:
        p=model.plan(d,[[ids[j] for j in r] for r in first['routes']])
        assert verify(d,p)==first['objective']
        best=model.plan(d,[route(d,r) for r in p['routes']])
        assert verify(d,best)<=p['cost']
        out.update(first=p,rerouted=best)
    return out

if __name__=='__main__':
    records=list(csv.DictReader(open('results/instances.csv')))
    home=Path('tmp/orders')
    home.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile('data/SRRP-instances.zip') as archive:
        for i in (list(map(int,sys.argv[1:])) or range(120,160)):
            assert 120<=i<160
            d=parse(archive.read(records[i]['path']))
            for tag in ('rr_active','lg_demand','rr_demand'):
                path=home/f'{tag}-{i}.json'
                if path.exists():continue
                result=run(i,d,tag,900)
                path.write_text(json.dumps(result))
                print(i,tag,result['seconds'],result['status'],result.get('rerouted',{}).get('cost',0)//2,flush=True)
