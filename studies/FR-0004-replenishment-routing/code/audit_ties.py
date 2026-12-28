"""Replay both stages and compare numerical bounds with the raw matrix costs."""
import argparse, csv, hashlib, re, zipfile
from pathlib import Path
from sensitivity import parse, read, rows, make_order, replay

def audit(folder,partial=False):
    data=rows('instances')
    first=read('results/paired.json')['central']
    sample=read('results/sensitivity.json')
    out=[]
    with zipfile.ZipFile('data/SRRP-instances.zip') as archive:
        for i in range(120,160):
            path=folder/f'{i}.json'
            if partial and not path.exists():continue
            r=read(path)
            a=first[i-120]
            inst=data[i]
            name=inst['path']
            assert i==r['id']==a['id']==int(inst['id'])
            assert name==a['path']==r['path'] and inst['evidence']!='open'
            raw=archive.read(name)
            assert hashlib.sha256(raw).hexdigest()==r['sha256']
            d=parse(raw)
            seq=make_order(d,'lg_active')
            assert seq==a['order']==r['order']
            P,returned=replay(a,seq,raw,d)
            assert a['status']==0 and abs(a['bound']-2*P)<1e-4
            assert 2*P==r['ceiling']==a['first']['cost']
            controls=sample[str(i)]
            before,local=replay(controls['local'],seq,raw,d)
            assert before==P and local<=returned
            joint=int(inst['cost'])
            assert float(inst['lower'])==joint
            extra=i in (121,130,136,137,138,139,147)
            assert r['objective_rows']==([2*joint,2*local] if extra else None)
            assert r['status']==0 and abs(r['gap'])<1e-6,(i,r['message'])
            pre,tied=replay(r,seq,raw,d)
            assert pre==P and joint<=tied<=local
            assert 2*tied==r['objective']
            assert max(abs(2*tied-r[k]) for k in ('bound','raw_objective'))<1e-4
            log=path.with_suffix('.log').read_text()
            assert re.search(r'(?m)^  Status\s+Optimal\s*$',log)
            for label in ('Primal bound','Dual bound'):
                value=re.search(r'(?m)^  '+label+r'\s+(\S+)',log)
                assert value and abs(float(value[1])-2*tied)<1e-4
            assert log.splitlines()[-1].split()[:3]==[str(i),'0',str(2*tied)]
            active=set(seq)
            other=[]
            for key in ('lg_demand','rr_active','rr_demand'):
                c=controls[key]
                assert c['id']==i and c['status']==0
                order=[j for j in make_order(d,key) if j in active]
                assert order==c['order']
                price,cost=replay(c,order,raw,d)
                assert abs(2*price-c['bound'])<1e-4 and cost>=joint
                other.append(cost)
            best=min(tied,*other)
            out.append(dict(id=i,group=('20-40','20-60','20-80','uniform')[i//10-12],
                            file=name[-8:-4],joint=joint,first_stage=P,returned=returned,
                            local=local,favorable=tied,saving=tied-joint,best_four=best,
                            saving_four=best-joint,status=r['status'],bound=r['bound']/2,
                            seconds=r['seconds'],extra_rows=int(extra)))
    if not out:return
    if not partial:
        assert len(out)==40
        with (folder.parent/'ties.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=out[0].keys())
            w.writeheader()
            w.writerows(out)
    print('Files',len(out),'summed seconds',round(sum(a['seconds'] for a in out),4))
    for k in ('returned','local','favorable','best_four'):
        values=[a[k]-a['joint'] for a in out]
        total=sum(a[k] for a in out)
        print(k,total,sum(values),round(100*sum(values)/total,6),min(values),max(values),sum(x>0 for x in values))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--runs',type=Path,default=Path('results/tie_runs'))
    p.add_argument('--partial',action='store_true',help='Check available files without writing the table.')
    args=p.parse_args()
    audit(args.runs,args.partial)
