"""One-command reproduction entry point for the separate research archive."""
import argparse, hashlib, json, os, subprocess, sys
from pathlib import Path
from urllib.request import urlopen
from shutil import copyfileobj

root=Path(__file__).resolve().parents[1]
os.chdir(root)
if not (root/'prepare.py').is_file():
    raise SystemExit('Run this script at the root of the unpacked replication archive.')
parser=argparse.ArgumentParser()
parser.add_argument('--validation',action='store_true',help='Also rerun the model selection windows')
parser.add_argument('--revision',action='store_true',help='Include validation and all post-review diagnostics')
args=parser.parse_args()
os.environ.update(PYTHONPATH=str(root),PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',
                  OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
if not __debug__:
    raise RuntimeError('Assertions must be enabled.')
rev='c374e85975c82816c495acfa904cc55ab14a47d3'
data=Path('data')
def run(*a):
    subprocess.run([sys.executable,*a],check=True)
def obtain(part):
    file=data/(part+'.parquet')
    if not file.exists():
        url=f'https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K/resolve/{rev}/{file.as_posix()}'
        with urlopen(url,timeout=120) as resp, file.with_suffix('.partial').open('wb') as out:
            copyfileobj(resp,out)
        file.with_suffix('.partial').replace(file)
    expected=next(r['lfs']['oid'] for r in json.loads((data/'manifest.json').read_text()) if r['path']==file.as_posix())
    with file.open('rb') as stream:
        assert hashlib.file_digest(stream,'sha256').hexdigest()==expected
if Path('010-test/locked.json').exists():
    raise SystemExit('Use a fresh extraction. Existing locked forecasts are preserved.')
obtain('train')
run('prepare.py')
run('check_cutoff.py')
run('hexagon/sensitivity.py')
if args.validation or args.revision:
    for folder in sorted(root.glob('00[1-9]-*')):
        run(str(folder/'run.py'))
    for name in ['grid','selective']:
        run('008-kalibracja/'+name+'.py')
obtain('eval')
for worker in ('0','1'):
    run('010-test/run.py','forecast',worker)
run('010-test/run.py','freeze')
run('010-test/run.py','score')
run('verify.py','010-test')
run('010-test/diagnostics.py')
def table(path):
    return json.loads(Path(path).read_text())
got=table('010-test/result.json')
ref=table('reference/010-test/result.json')
for k in ('primary','strict','weekly','four'):
    assert got[k]['n']==ref[k]['n']
    for name in ('wape','wpe','pooled'):
        assert abs(got[k][name]-ref[k][name])<1e-6,(k,name,got[k][name],ref[k][name])
out=table('hexagon/sensitivity.json')
for k,v in table('reference/sensitivity.json').items():
    assert abs(out[k]-v)<1e-8,k
print('Verified primary WAPE, controls and training sensitivity results.')
if args.revision:
    run('hexagon/revision/medians.py')
    for worker in ('0','1'):
        run('hexagon/revision/trees.py',worker)
    run('hexagon/revision/score_revision.py')
    for report in ('medians','scores'):
        actual=table('hexagon/revision/'+report+'.json')
        expected=table('reference/revision/'+report+'.json')
        for origin in ('76','83','90'):
            for name,metrics in expected[origin].items():
                if isinstance(metrics,dict):
                    for k in ('wape','pooled','wpe','n'):
                        assert abs(actual[origin][name][k]-metrics[k])<1e-6,(report,origin,name,k)
                else:
                    assert actual[origin][name]==metrics
    print('Verified the post-review scores at all three origins.')
    run('hexagon/round2/replay.py')
