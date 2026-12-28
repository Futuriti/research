"""Read the public figures. Match centres of shelf cells, never dashed route lines."""
from zipfile import ZipFile
from itertools import product, permutations
from collections import Counter
import csv, sys, fitz, numpy as np, hashlib
from bath import parse
from walk import route, prepare, plan, verify

raw=open(sys.argv[1],'rb').read()
assert hashlib.sha256(raw).hexdigest()=='6de7cfef29c386d7f5c20fac84479aa94fc7eb9e41b381d084fc13a63d2871e8'
pdf=fitz.open(stream=raw,filetype='pdf')
assert '1051, 1023, 1145, 1078, 1047, and 993' in pdf[8].get_text()
d=parse(ZipFile('data/SRRP-instances.zip').read('Small instances/i50-t03-07.dat'))
coords=[(i['x']//5,i['y']//2) for i in d['items']]
# Top left shelf corner in each raster, identified from the grid lines.
# Row index counts from the front. Map both aisle-10 markers down one row.
cells=[]
for n in range(9,18):
 for x in pdf[n].get_images():
  m=fitz.Pixmap(pdf,x[0]);a=np.frombuffer(m.samples,dtype=np.uint8).reshape(m.height,m.width,3)[:,:,0];
  dx=12.5 if n<=11 else 14
  left=[10,11,9,10,10,15,12,6,5,11,12,9,12,9,8,6,6,7][len(cells)]
  top=[7,21,35,22,27,30,29,18,21,18,35,34,22,23,17,20,43,36][len(cells)]
  selected=[];filled=[]
  for i in range(30):
   for j in range(1,31):
    for side in (.5,3.5):
     xx=round(left+dx*(4*i+side));yy=round(top+dx*(30.5-j))
     col=np.median(a[yy-2:yy+3,xx-2:xx+3])
     if col<100:selected.append((i,j-(i==9),side))
     if col<240:filled.append((i,j-(i==9),side))
  cells.append(selected)
  assert Counter(coords)==Counter((i,j) for i,j,side in filled)+Counter({(1,26):1})
  assert {j for i,j,s in filled if i==9}=={21,25}
  assert set(selected)<=set(filled)
assert len(cells)==18
for k in (0,6,12):
    assert cells[k:k+3]==cells[k+3:k+6]
g=prepare(d)
groups={c:tuple(i for i,p in enumerate(coords) if p==c) for c in sorted(set(coords))}
passed=[]
for vals in product(*(permutations(v) for v in groups.values())):
    lookup=dict(zip(groups,vals))
    records=[]
    for k,method,ref in [(0,'RR+',1023),(6,'S+',1078),(12,'LG+',993)]:
        # A single painted side at a duplicated location leaves one SKU unmarked.
        routes=[route(d,g,sorted(lookup[i,j][int(side>1 and len(lookup[i,j])==2)] for i,j,side in s)) for s in cells[k:k+3]]
        try:
            verify(d,plan(d,routes))
        except ValueError:
            break
        assert plan(d,routes)['cost']==ref*2
        stock=[i['stock'] for i in d['items']]
        for t,r in enumerate(routes):
            qty=sum(d['items'][j]['cap']-stock[j] for j in r)
            for j in r:stock[j]=d['items'][j]['cap']
            for j,i in enumerate(d['items']):stock[j]-=i['demand'][t]
            records.append([method,k+14+t,t+1,len(r),qty,min(stock),plan(d,[r])['cost']//2,' '.join(str(i+1) for i in r)])
    else:
        passed.append(records)
assert len(passed)==2 and passed[0]==passed[1]
with open('results/appendix_e.csv','w',newline='') as f:
    out=csv.writer(f)
    out.writerow(['method','figure','cycle','visits','load','min_stock','cost','route_1based'])
    out.writerows(passed[0])
print('All 18 panels checked, two equivalent assignments of eight. RR+ 1023, S+ 1078, LG+ 993.')
