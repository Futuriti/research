"""Execute frozen multi-phase comparisons in F1. Do not select a solver after reading test costs."""
from multi import solve,getinput,paper,digest,limits,verify
import sys,json,time,subprocess
from pathlib import Path
from baseline import route

def compare(folder,exe,name,seed,policy):
    path=getinput(name,seed)
    soft=solve(folder,exe,name,seed,101,'certskipv0')
    candidate=solve(folder,exe,name,seed,101,policy)
    assert soft['sha256']==candidate['sha256'] and soft['phases']==candidate['phases']==101
    # The reference order and item sequence is independent of the routing routine.
    # If the routing bound certifies the target, full OR-Tools is unnecessary.
    key=f'{name}-{seed}'
    result=folder/(key+'.pair')
    bound=soft['lower_sum']
    reference=soft
    if candidate['total_cost']>.99*bound:
        raw=folder/(key+'-101-skipraw.jsonl')
        perf=raw.with_suffix('.time')
        out=folder/(key+'-101-cvrp.jsonl')
        info=out.with_suffix('.json')
        if not info.exists():
            if not (raw.exists() and perf.exists() and len(perf.read_text().splitlines())==101):
                with perf.open('w') as f:
                    subprocess.run(['dotnet',str(exe),str(path),str(raw),'skipraw','101'],stdout=f,check=True)
            data=perf.read_text().splitlines()
            assert len(data)==101
            start=time.perf_counter()
            route(path,raw,out)
            routing=time.perf_counter()-start
            reference=verify(path,out)
            assert reference['phase_items']==soft['phase_items'] and reference['phase_orders']==soft['phase_orders']
            assert all(lo<=hi for lo,hi in zip(soft['lower'],reference['phase_costs']))
            import psutil
            reference.update(algorithm='Soft+CVRP',seed=seed,phases=101,sha256=soft['sha256'],binary=digest(exe),
                             routes_hash=digest(out),seconds=float(data[-1].split()[3])+routing,limit=limits[name]*101,
                             peak_bytes=max(int(data[-1].split()[4]),psutil.Process().memory_info().peak_wset),
                             cost100=sum(reference['phase_costs'][:100]))
            info.write_text(json.dumps(reference,indent=2))
        else:
            reference=json.loads(info.read_text())
            assert reference['binary']==digest(exe) and reference['sha256']==soft['sha256'] and reference['routes_hash']==digest(out)
        bound=reference['total_cost']
    row=dict(name=name,seed=seed,policy=policy,certified=reference is soft,comparison=bound,
             candidate=candidate,control=reference,reference_lower=soft['lower_sum'])
    result.write_text(json.dumps(row,indent=2))
    print('validated',name,seed,flush=True)
if __name__=='__main__':
    folder,version,name,policy,*seeds=sys.argv[1:]
    assert name in paper
    directory=Path(folder)
    directory.mkdir(exist_ok=True)
    for seed in list(map(int,seeds)) or range(20261219,20261224):
        compare(directory,Path('tmp')/version/'F1.dll',name,seed,policy)

