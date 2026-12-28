"""Reproduce the two appendices from archived inputs and extracted observations."""
import csv, zipfile
from decimal import Decimal as D
from collections import defaultdict
from bath import parse
from verify import verify

def rows(name):
    with open('results/'+name+'.csv',newline='') as f:
        return list(csv.DictReader(f))

def save(name,fields,records):
    with open('results/'+name+'.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(fields.split())
        w.writerows(records)

archive=zipfile.ZipFile('data/SRRP-instances.zip')
instances={r['path']:r for r in rows('instances')}
small=parse(archive.read('Small instances/i50-t03-07.dat'))
for method,expected in [('RR+',1023),('S+',1078),('LG+',993)]:
    panels=[r for r in rows('appendix_e') if r['method']==method]
    routes=[[int(x)-1 for x in r['route_1based'].split()] for r in panels]
    assert verify(small,dict(routes=routes,cost=2*expected))==2*expected
    stock=[r['stock'] for r in small['items']]
    for t,(r,order) in enumerate(zip(panels,routes)):
        assert int(r['cycle'])==t+1 and int(r['visits'])==len(order)
        seq=[0]+[j+1 for j in order]+[0]
        assert sum(small['matrix'][i][j] for i,j in zip(seq,seq[1:]))==2*int(r['cost'])
        assert sum(small['items'][j]['cap']-stock[j] for j in order)==int(r['load'])
        for j in order:stock[j]=small['items'][j]['cap']
        for j,item in enumerate(small['items']):stock[j]-=item['demand'][t]
        assert min(stock)==int(r['min_stock'])
print('Appendix E checked on original data')

groups=defaultdict(list)
for r in rows('trace'):
    groups[r['path'].split('/')[1]].append(r)
controls=[]
for f in rows('figure8'):
    group=groups[f['count']+' items per cycle, '+f['skew']+' demand']
    assert len(group)==len(set((r['path'],r['period']) for r in group))==150
    assert len(set(r['path'] for r in group))==10
    x=sum(D(r['T0_cost']) for r in group)/10
    n=sum(D(len(r['T0_slots_1based'].split())) for r in group)/10
    k=sum(D(bool(r['T0_slots_1based'])) for r in group)/10
    y=D(f['zero'])
    controls.append([f['skew'],int(f['count']),x,n,k,y])
    if (f['skew'],f['count'])==('uniform','25'):
        travel=sum(D(r['Demand_cost']) for r in group)/10
        assert travel==4546 and x==D('2295.4')
        assert (y+D('.05'))/x < (D(f['demand'])-D('.05'))/travel
a,b=([r[2:] for r in controls if r[:2]==pair][0] for pair in [['20-60',250],['uniform',200]])
assert [u-v for u,v in zip(a,b)]==list(map(D,['23.7','327.7','0','-3.1002']))
assert a[2]==15 and a[3]+D('.1')<b[3]
save('control_witness','skew count travel visits tours figure8_zero',controls)
print('Triggered-0 differences',*[u-v for u,v in zip(a,b)])

from pathlib import Path
if not Path('tmp/table3.csv').is_file():
    print('Optional source check skipped. Run code/figure.py on the accepted manuscript first.')
    raise SystemExit(0)
byname=defaultdict(dict)
with open('tmp/table3.csv') as f:
    table=list(csv.DictReader(f))
for r in table:
    gap=D(r['published_pct'])*100
    assert gap==int(gap)
    byname[r['name']][r['method']]=int(gap)
assert len(byname)==40 and sum(map(len,byname.values()))==238
result=[]
for name,methods in sorted(byname.items()):
    path='Small instances/'+name+'.dat'
    record=instances[path]
    opt=int(record['cost'])
    assert record['evidence']=='HiGHS' and D(record['lower'])==opt
    _,periods,limit,_=[int(line.split(b':')[1]) for line in archive.read(path).splitlines()[:4]]
    assert limit==500
    cap=periods*limit
    def compatible(z,g):
        m=(g*z+5000)//10000
        return z+m<=cap and 2*abs(10000*m-g*z)<=z
    possible=[z for z in range(1,cap+1) if all(compatible(z,g) for g in methods.values())]
    assert opt in possible
    if name=='i25-t03-08':assert possible==[641,962,1282]
    best=min(g for method,g in methods.items() if method.endswith('+'))
    result.append([name,opt,D(best)/100,len(possible),' '.join(map(str,possible))])
assert sum(row[3]==1 for row in result)==20
assert sum(row[2]>0 for row in result)==29
assert sum(row[2] for row in result)/40==D('.67775')
assert sum(max(0,row[2]-D('.005')) for row in result)/40==D('.674125')
save('public_gaps','name matrix_opt min_plus_pct n_candidates candidate_denominators',result)
print('40 rows, 29 positive minima, mean 0.67775%, 20 unique denominators under integer assumptions')
