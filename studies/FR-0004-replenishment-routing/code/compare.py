"""Paired arithmetic only. The operator must first establish a common evaluation protocol."""
from pathlib import Path
import csv,sys,hashlib,zipfile
from decimal import Decimal
def compare(source):
    benchmark=list(csv.DictReader(open(source,encoding='utf-8-sig')))
    byname={r['path']:r for r in benchmark}
    ours=list(csv.DictReader(open('results/instances.csv')))[:320]
    if len(benchmark)!=320 or set(byname)!={r['path'] for r in ours}:raise ValueError('Need 320 distinct, matching paths')
    with zipfile.ZipFile('data/SRRP-instances.zip') as archive:
        results=[]
        for row in ours:
            f=row['path'];r=byname[f]
            if hashlib.sha256(archive.read(f)).hexdigest()!=r['sha256'].lower():raise ValueError(f)
            ref=Decimal(r['lgplus_cost'])
            if not ref.is_finite() or ref<=0:raise ValueError(f)
            results.append([f,ref,Decimal(row['cost']),ref-Decimal(row['cost'])])
    Path('tmp').mkdir(exist_ok=True)
    with open('tmp/paired.csv','w',newline='') as f:
        out=csv.writer(f);out.writerow(['path','LGplus','joint_or_search','difference']);out.writerows(results)
    base=sum(r[1] for r in results);gain=sum(r[-1] for r in results)
    print('Reference',base,'Difference',gain,'Percent',100*gain/base)
    print('Wins, ties, losses',*[sum((r[-1]>0)-(r[-1]<0)==v for r in results) for v in [1,0,-1]])
    print('Hash match and arithmetic only. Verify reference feasibility and scoring separately.')
if __name__=='__main__':compare(sys.argv[1])
