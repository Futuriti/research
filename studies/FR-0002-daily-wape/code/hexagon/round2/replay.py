"""Replay all second-round diagnostics on an existing, complete first revision."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,math

root=Path(__file__).resolve().parents[2]
os.chdir(root)
here=Path('hexagon/round2')
reference=Path('reference')
rev=Path('hexagon/revision')
if not __debug__:raise RuntimeError('Assertions must be enabled.')
os.environ.update(PYTHONPATH=str(root)+os.pathsep+os.getenv('PYTHONPATH',''),
                  PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='1',
                  MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
def verify(a,b,path):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),path
        for k in a:
            if k not in ('seconds','peak_MB'):verify(a[k],b[k],path+'/'+k)
    elif isinstance(a,list):
        assert len(a)==len(b),path
        for j,(u,v) in enumerate(zip(a,b)):verify(u,v,path+'/'+str(j))
    elif isinstance(a,float):
        assert math.isclose(a,b,abs_tol=1.e-7,rel_tol=0), (path,a,b)
    else:assert a==b,(path,a,b)

def main():
    report=json.loads((reference/'revision/scores.json').read_text())
    for name,digest in report['digests'].items():
        assert hashlib.sha256((rev/name).read_bytes()).hexdigest()==digest,name
    for name in ['exact','stores','ranks','controls','shuffle']:
        subprocess.run([sys.executable,str(here/(name+'.py'))],check=True)
        a=json.loads((here/(name+'.json')).read_text())
        b=json.loads((reference/'round2'/(name+'.json')).read_text())
        verify(a,b,name)
    print('Verified all second-round results.')
if __name__=='__main__':main()
