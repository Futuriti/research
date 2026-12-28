"""Run one sequential queue. Two processes may share a fresh output directory."""
import os,sys,subprocess,csv,json,zipfile,hashlib
from pathlib import Path
from argparse import ArgumentParser

HARD=(138,137,139,147,130,136,121)
def solve(i,dst,limit):
    from tie_search import exact,parse
    from replay import check
    record=json.loads(Path('results/paired.json').read_text())['central'][i-120]
    sample=json.loads(Path('results/sensitivity.json').read_text())[str(i)]['local']
    cost=list(csv.DictReader(open('results/instances.csv')))[i]
    assert record['path']==cost['path'] and int(cost['id'])==record['id']==i
    with zipfile.ZipFile('data/SRRP-instances.zip') as archive:raw=archive.read(record['path'])
    check(raw,sample['first'])
    assert sample['first']['cost']==record['first']['cost']
    check(raw,sample['rerouted'])
    bounds=[2*int(cost['cost']),sample['rerouted']['cost']] if i in HARD else None
    r=exact(parse(raw),record,limit,bounds)
    r.update(path=record['path'],sha256=hashlib.sha256(raw).hexdigest(),
             order=record['order'],ceiling=record['first']['cost'],objective_rows=bounds,
             threads=1,seed=0)
    target=dst/f'{i}.json'
    target.with_suffix('.partial').write_text(json.dumps(r,indent=2))
    target.with_suffix('.partial').replace(target)
    print(i,r['status'],r.get('objective'),r.get('bound'),r['seconds'],flush=True)

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--case',type=int)
    p.add_argument('--out',type=Path,default=Path('tmp/tie_runs'))
    p.add_argument('--seconds',type=int,default=10800)
    p.add_argument('ids',type=int,nargs='*')
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    if args.case is not None:
        solve(args.case,args.out,args.seconds)
    else:
        todo=args.ids or list(HARD)+[i for i in range(120,160) if i not in HARD]
        for i in todo:
            assert 120<=i<160
            if (args.out/f'{i}.json').exists():continue
            lock=args.out/f'{i}.lock'
            try:lock.touch(exist_ok=False)
            except FileExistsError:continue
            try:
                if (args.out/f'{i}.json').exists():continue
                with (args.out/f'{i}.log').open('wb') as log:
                    res=subprocess.run([sys.executable,'-B',__file__,'--case',str(i),'--out',str(args.out),
                                        '--seconds',str(args.seconds)],env=dict(os.environ,SRRP_LOG='1'),
                                       stdout=log,stderr=subprocess.STDOUT)
                print(i,res.returncode,flush=True)
                if res.returncode:raise SystemExit(res.returncode)
            finally:lock.unlink()
