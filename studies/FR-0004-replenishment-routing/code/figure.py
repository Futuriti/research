"""python -B code/figure.py path/to/accepted_manuscript.pdf"""
import csv,fitz,hashlib,sys
from pathlib import Path
pdf=Path(sys.argv[1])
if hashlib.sha256(pdf.read_bytes()).hexdigest()!='5f70c08b14969814977c7ba0acf6b968a18f22a9440ded98b8c3d2acdb2a4d9f':raise ValueError("Unexpected PDF edition")
d=fitz.open(pdf)
p=d[25]
assert 'Figure 8:' in p.get_text()
draw=p.get_drawings()
rows=[]
for j,skew in enumerate(['uniform','20-40','20-60','20-80']):
    block=draw[j*61:(j+1)*61]
    xs=[line[1].x for line in block[0]['items']]
    ys=[line[1].y for line in block[1]['items']]
    assert len(ys)==5 and len(xs)==4
    for i,y in enumerate(ys):
        assert abs(8000*(ys[0]-y)/(ys[0]-ys[4])-2000*i)<0.01
    series=[]
    for k in range(5):
        lines=block[5+k]['items']
        pts=[lines[0][1]]+[t[2] for t in lines]
        assert len(pts)==8
        values=[]
        for i,(pt,count) in enumerate(zip(pts,[25,50,75,100,150,200,250,300])):
            assert abs(300*(pt.x-xs[0])/(xs[3]-xs[0])-count)<0.01
            if k==4:
                rect=block[42+i]['rect']
                assert abs((rect.y0+rect.y1)/2-pt.y)<0.001
            values.append(round(8000*(ys[0]-pt.y)/(ys[0]-ys[4]),4))
        series.append(values)
    for count,values in zip([25,50,75,100,150,200,250,300],zip(*series)):
        rows.append([skew,count,*values])

reference=list(csv.reader(open('results/figure8.csv')))[1:]
assert [[str(v) for v in row] for row in rows]==reference
print('32 groups and 160 coordinates matched')
import re
from decimal import Decimal
parts=re.split(r'(i\d+-t\d+-\d+)', ' '.join(d[20].get_text().split()).replace('Infeasible','- - -'))
observed={}
for name,row in zip(parts[1::2],parts[2::2]):
    for method,k in zip(['RR','RR+','S','S+','LG','LG+'],[1,2,4,5,7,8]):
        v=row.split()[k]
        if v!='-':
            observed[name,method]=Decimal(v)
assert len(observed)==238
with open('results/overlap.csv') as f:
    for row in csv.DictReader(f):
        assert observed[row['file'],'LG+']==Decimal(row['printed_pct'])
Path('tmp').mkdir(exist_ok=True)
with open('tmp/table3.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['name','method','published_pct'])
    w.writerows((n,m,v) for (n,m),v in sorted(observed.items()))
print('Table 3 extracted to tmp/table3.csv. All 17 matched LG+ observations verified.')
