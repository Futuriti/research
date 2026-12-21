"""Run from F1. Baseline FDGA + CVRP with original OR-Tools routing."""
import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','DOTNET_PROCESSOR_COUNT'):
    os.environ[v]='1'
import sys,json,time,subprocess,hashlib,random,psutil
from pathlib import Path
sys.path[:0]=['lib','sources/gs']
from single import make
from verify import read_instance,verify
from cvrp import optimize
root=Path('reference')
def route(path,raw,out):
    inst=read_instance(path)
    single,vol,it,_,_,cap,minimum,*_=inst
    with raw.open() as f,out.open('w') as w:
        for line in f:
            solution=json.loads(line)
            for batch in solution:
                routes=[]
                for zone in batch[1]:
                    if len(zone)<=2 and sum(int(vol[it[j,1]]) for j in zone)<=1000:
                        routes.append(zone)
                        continue
                    routes.extend(optimize(zone,it,vol,50 if single else 49))
                batch[1]=routes
            w.write(json.dumps(solution,separators=(',',':'))+'\n')
def run(path,mode):
    dest=root/(path.stem+'.jsonl')
    report=dest.with_suffix('.json')
    if report.exists():return
    raw=Path('tmp')/(path.stem+'.raw')
    proc=subprocess.run(['dotnet','tmp/lazy/F1.dll' if path.stem.startswith('large') else 'tmp/ref/F1.dll',str(path),str(raw),mode, '1'],capture_output=True,text=True,check=True)
    stats=proc.stdout.splitlines()[-1].split()
    start=time.perf_counter()
    route(path,raw,dest)
    elapsed=time.perf_counter()-start
    peak=max(psutil.Process().memory_info().peak_wset,int(stats[-1]))
    data=verify(path,dest)
    data.update(engine="lazy",algorithm=mode,seconds=float(stats[-2])+elapsed,routing_seconds=elapsed,peak_bytes=peak,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    report.write_text(json.dumps(data,indent=2))
    print(path,'validated',flush=True)
if __name__=='__main__':
    for name in sys.argv[1:]:
        random.seed(1)
        for i in range(5):
            path=Path(f'data/{name}-1-{i}.bin')
            scratch=Path('tmp')/(path.name+'.partial')
            make(name,scratch)
            if path.exists():
                assert hashlib.sha256(path.read_bytes()).digest()==hashlib.sha256(scratch.read_bytes()).digest()
                scratch.unlink()
            else:
                scratch.rename(path)
            run(path,'fullraw' if name.startswith('large') else 'skipraw')




