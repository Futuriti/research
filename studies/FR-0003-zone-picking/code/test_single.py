"""F1 single, preregistered rules. Run in F1 after compiling v6."""
import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','DOTNET_PROCESSOR_COUNT'):
    os.environ[v]='1'
import sys, subprocess, json, hashlib, time
from pathlib import Path
from verify import verify
limits={'medium':8.9,'medium-longbatch':8.8,'medium-fewzones':29.8,'medium-fewerzones':72.9,
        'large':603.6,'large-longbatch':418.5,'large-fewzones':3136.7,'large-fewerzones':7408.7}
work=Path('008-single')
def modes(name):
    if name.endswith('fewerzones'):return ['skipx2v0','edge24x2v18']
    return ['edge24x2v0']
def run(name,i):
    stem=f'{name}-1-{i}'
    path=Path(f'data/{stem}.bin')
    report=work/(stem+'.json')
    if report.exists():return
    ref=Path(f'reference/{stem}.json')
    while not ref.exists():
        time.sleep(10)
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest==json.loads(ref.read_text())['sha256']
    results=[]
    for mode in modes(name):
        out=work/(stem+'-'+mode+'.jsonl')
        proc=subprocess.run(['dotnet','tmp/v6/F1.dll',str(path),str(out),mode,'1'],capture_output=True,text=True,check=True)
        stats=proc.stdout.splitlines()[-1].split()
        row=verify(path,out)
        row.update(algorithm=mode,seconds=float(stats[-2]),peak_bytes=int(stats[-1]),output=str(out))
        results.append(row)
    result=min(results,key=lambda r:r['total_cost']).copy()
    result.update(seconds=sum(x['seconds'] for x in results),peak_bytes=max(x['peak_bytes'] for x in results),
                  limit=limits[name],sha256=digest,attempts=results)
    report.write_text(json.dumps(result,indent=2))
    print(stem,'validated',flush=True)
if __name__=='__main__':
    for name in sys.argv[1:] or limits:
        for i in range(5):run(name,i)

