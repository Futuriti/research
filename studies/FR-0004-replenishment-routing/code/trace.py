"""Reproduce the two controls. The 320-file trace allows a first-difference check."""
from pathlib import Path
import csv,zipfile,hashlib
from bath import parse
from model import triggered,plan
from walk import prepare,route
def main():
    graph=None
    with zipfile.ZipFile('data/SRRP-instances.zip') as archive,open('results/trace.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['id','path','sha256','period','T0_slots_1based','T0_qty','T0_cost','Q','L','Demand_slots','Demand_cost'])
        for key,name in enumerate(sorted(k for k in archive.namelist() if k.startswith('Large instances/') and k.endswith('.txt'))):
            raw=archive.read(name);d=parse(raw)
            if graph is None:graph=prepare(d)
            s=[r['stock'] for r in d['items']]
            for t,g in enumerate(triggered(d)):
                qty=sum(d['items'][i]['cap']-s[i] for i in g)
                for i in g:s[i]=d['items'][i]['cap']
                demand=[i for i,r in enumerate(d['items']) if r['demand'][t]>0]
                for i,r in enumerate(d['items']):s[i]-=r['demand'][t]
                assert min(s)>=0
                costs=[plan(d,[route(d,graph,ids)])['cost']//2 for ids in (g,demand)]
                out.writerow([key,name,hashlib.sha256(raw).hexdigest(),t+1,' '.join(str(i+1) for i in g),qty,costs[0],d['load'],d['limit']//2,len(demand),costs[1]])
    trace=list(csv.DictReader(open('results/trace.csv')))
    assert len(trace)==4800
    for row in csv.DictReader(open('results/controls.csv')):
        group=[r for r in trace if r['path'].split('/')[1]==row['count']+' items per cycle, '+row['skew']+' demand']
        assert len(group)==150
        for field,k in [('T0_cost','zero'),('Demand_cost','demand')]:
            assert sum(int(r[field]) for r in group)==round(10*float(row[k]))
    print('4800 controls agree with prior aggregate calculations')
if __name__=='__main__':main()
