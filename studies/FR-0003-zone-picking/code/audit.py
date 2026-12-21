"""Audit only the reference side, leave test candidates locked."""
import os,sys,hashlib,time,subprocess,json
from pathlib import Path
from collections import defaultdict
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',DOTNET_PROCESSOR_COUNT='1')
from baseline import route,read_instance,verify
from batchingheuristics import Article,WarehouseItem,Instance
from batchingheuristics.instances.definitions import Parameters
from test_single import limits
root=Path('reference/audit')
root.mkdir(exist_ok=True)
def as_dga(path,raw,out):
    _,vol,it,sk,ix,cap,minimum,*_=read_instance(path)
    model=Instance()
    model.parameters=Parameters(minimum,cap,1000,-50,50,-50,50)
    allocation=json.loads(raw.read_text())
    for orders,groups in allocation:
        assigned=defaultdict(list)
        for group in groups:
            for j in group:
                idx,a,y,x,z=it[j].tolist()
                assigned[a].append(WarehouseItem(f'warehouse-item-{idx}',Article(f'article-{a}',int(vol[a])),y,x,z))
        picked=defaultdict(list)
        for order in orders:
            # Given the assignment in this batch, recompute the greedy choice within each order.
            new=set()
            for a in sk[ix[order]:ix[order+1]].tolist():
                def score(u):
                    return min([model.distance_to_conveyor(u)]+[model.distance(u,v) for v in picked[u.zone]]+
                               [model.distance(u,v) for v in new]),u.id
                u=min(assigned[a],key=score)
                assigned[a].remove(u)
                new.add(u)
            for u in new:picked[u.zone].append(u)
        assert not any(assigned.values())
        groups[:]=[[int(u.id.rsplit('-',1)[1]) for u in picked[z]] for z in sorted(picked)]
    out.write_text(json.dumps(allocation)+'\n')
def audit(name,i):
    stem=f'{name}-1-{i}'
    path=Path(f'data/{stem}.bin')
    original=Path('tmp')/(stem+'.raw')
    raw=root/(stem+'.raw')
    dest=root/(stem+'.jsonl')
    report=root/(stem+'.json')
    ref=json.loads(Path(f'reference/{stem}.json').read_text())
    assert hashlib.sha256(path.read_bytes()).hexdigest()==ref['sha256']
    if report.exists():return
    start=time.perf_counter()
    if name.startswith('medium'):
        p=subprocess.run(['dotnet','tmp/v6/F1.dll',str(path),str(raw),'skipraw','1'],check=True,capture_output=True,text=True)
        same=json.loads(raw.read_text())==json.loads(original.read_text())
        selection=float(p.stdout.split()[-2])
        method='v6 Skip'
    else:
        assert name=='large-fewzones'
        as_dga(path,original,raw)
        same=json.loads(raw.read_text())==json.loads(original.read_text())
        selection=ref['seconds']-ref['routing_seconds']+time.perf_counter()-start
        method='DGA order of items, Python hash seed 1'
    if same:
        data=dict(ref)
        data['seconds']=selection+ref['routing_seconds']
    else:
        start=time.perf_counter()
        route(path,raw,dest)
        elapsed=time.perf_counter()-start
        data=verify(path,dest)
        data.update(seconds=selection+elapsed,routing_seconds=elapsed,sha256=ref['sha256'])
    data.update(same_raw=same,method=method,delta=data['total_cost']-ref['total_cost'])
    report.write_text(json.dumps(data,indent=2))
    print(stem,method,same,data['delta'],data['seconds'],flush=True)
if __name__=='__main__':
    assert os.environ.get('PYTHONHASHSEED')=='1'
    for name in sys.argv[1:]:
        for i in range(5):audit(name,i)

