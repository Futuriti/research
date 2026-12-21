"""Streaming replay and verification of multi-phase experiments. Use one process per worker."""
import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','DOTNET_PROCESSOR_COUNT'):
    os.environ[v]='1'
import hashlib,sys,json,subprocess,time
from pathlib import Path
from verify import verify
from chain import write_chain
from test_single import limits
paper={'medium':8697709,'medium-fewzones':5299643,'medium-fewerzones':3476141,'medium-longbatch':6397924,
       'large':82055044,'large-fewzones':40298227}
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def getinput(name,seed):
    path=Path(f'data/m-{name}-{seed}.bin')
    if not path.exists():
        part=path.with_suffix('.partial')
        with part.open('wb') as f:write_chain(f,name,seed)
        part.rename(path)
    return path
def solve(folder,exe,name,seed,steps,mode):
    path=getinput(name,seed)
    out=folder/f'{name}-{seed}-{steps}-{mode}.jsonl'
    report=out.with_suffix('.json')
    timing=out.with_suffix('.time')
    manifest=dict(algorithm=mode,seed=seed,phases=steps,sha256=digest(path),binary=digest(exe))
    if report.exists():
        existing=json.loads(report.read_text())
        if not all(existing[k]==v for k,v in manifest.items()) or existing['routes_hash']!=digest(out):
            raise ValueError(f'Changed data, code or solution: {report}')
        return existing
    print('start',time.strftime('%F %T'),out,flush=True)
    with timing.open('w') as f:
        subprocess.run(['dotnet',str(exe),str(path),str(out),mode,str(steps)],stdout=f,check=True)
    lines=[x.split() for x in timing.read_text().splitlines()]
    assert len(lines)==steps and [int(x[0]) for x in lines]==list(range(steps))
    v=verify(path,out)
    assert v['mode']=='multi' and len(v['phase_costs'])==steps and v['phase_items']==[int(x[1]) for x in lines]
    lower=[int(x[5]) for x in lines]
    assert all(0<=a<=b for a,b in zip(lower,v['phase_costs']))
    duration=float(lines[-1][3])
    v.update(manifest,seconds=duration,limit=limits[name]*steps,peak_bytes=max(int(x[4]) for x in lines),
             routes_hash=digest(out),lower=lower,lower_sum=sum(lower),cost100=sum(v['phase_costs'][:100]))
    report.write_text(json.dumps(v,indent=2))
    print('done',time.strftime('%F %T'),out,round(duration,2),flush=True)
    return v
if __name__=='__main__':
    folder,version,name,seed,n,*modes=sys.argv[1:]
    d=Path(folder);d.mkdir(exist_ok=True)
    for mode in modes:
        v=solve(d,Path('tmp')/version/'F1.dll',name,int(seed),int(n),mode)
        print(mode,v['total_cost'],v['total_items'],round(v['total_cost']/v['total_items'],3),v['lower_sum'],v['open_order_age_max'],flush=True)

