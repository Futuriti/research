"""One fixed largest-gap order on the active slots. Recompute the 40 paired cases."""
import csv, json, zipfile, sys, time
from pathlib import Path
from unittest.mock import patch
import model
from bath import parse
from routing import route
from verify import verify
from recheck import essential

def run(num, name, raw, rotate):
    d=parse(raw)
    ids=[i for i,a in enumerate(d['items']) if sum(a['demand'])>a['stock']]
    idx=[0]+[i+1 for i in ids]
    reduced=dict(d,items=[d['items'][i] for i in ids],
                 matrix=[[d['matrix'][i][j] for j in idx] for i in idx])
    order=model.fixed(reduced,'LG')
    if rotate:
        # Begin at the depot on the front return leg, including its own aisle.
        xs=[reduced['items'][i]['x'] for i in order]
        cut=next((k for k,x in enumerate(xs) if k>xs.index(max(xs))
                  and x<=d['depot_x']),len(xs))
        order=order[cut:]+order[:cut]
    with patch.object(model,'arcs',essential):
        first=model.solve(reduced,'LG',seconds=900,order=order)
    if first['status']!=0: raise ValueError((name,first['status']))
    p=model.plan(d,[[ids[i] for i in r] for r in first['routes']])
    assert verify(d,p)==first['objective']
    best=model.plan(d,[route(d,r) for r in p['routes']])
    assert verify(d,best)<=p['cost']
    return dict(id=num,path=name,order=[ids[i] for i in order],first=p,rerouted=best,
                seconds=first['elapsed'],bound=first['bound'],status=first['status'])

if __name__=='__main__':
    rotate='--leftmost' not in sys.argv
    if not rotate:sys.argv.remove('--leftmost')
    dst=Path('tmp/central' if rotate else 'tmp/runs')
    dst.mkdir(parents=True,exist_ok=True)
    records=list(csv.DictReader(open('results/instances.csv')))
    with zipfile.ZipFile('data/SRRP-instances.zip') as archive:
        for i in (list(map(int,sys.argv[1:])) or range(120,160)):
            assert 120<=i<160
            target=dst/f'{i}.json'
            name=records[i]['path']
            r=run(i,name,archive.read(name),rotate)
            target.write_text(json.dumps(r))
            print(i,r['seconds'],r['rerouted']['cost']/2-int(records[i]['cost']),flush=True)
