"""Standard-library review of the primal plans and the reported aggregate arithmetic."""
import json,zipfile,hashlib,csv,math,sys
from itertools import chain
from pathlib import Path
from replay import check
from bath import parse
from collections import defaultdict
from itertools import product,pairwise
def rows(name):return list(csv.DictReader(open('results/'+name+'.csv',encoding='utf-8-sig')))
def require(test,info):
    if not test:raise ValueError(info)
def orders(d):
    a=defaultdict(list)
    for i,r in enumerate(d['items']):a[r['x']].append((r['y'],i))
    xs=sorted(a)
    for col in a.values():col.sort()
    options={}
    for x in xs[1:-1]:
        ys=[0]+[y for y,i in a[x]]+[d['height']]
        lengths=[q-p for p,q in pairwise(ys)]
        options[x]=[j for j,v in enumerate(lengths) if v==max(lengths)]
    for v in product(*options.values()):
        parts=dict(zip(options,v))
        order=list(a[xs[0]])
        for x in xs[1:-1]:order.extend(reversed(a[x][parts[x]:]))
        order.extend(reversed(a[xs[-1]]))
        for x in reversed(xs[1:-1]):order.extend(a[x][:parts[x]])
        yield tuple((x,j) for x,j in parts.items() if len(options[x])>1),[i for y,i in order]
def supply(raw):
    lines=raw.split(b'Distance matrix')[0].splitlines()
    n,t,l,q=[int(r.split(b':')[-1]) for r in lines[:4]]
    a=iter(map(int,chain.from_iterable(r.split() for r in lines[4:] if r[:1].isdigit())))
    stock=[next(a) for i in range(n)]
    cap=[next(a) for i in range(n)]
    arrival=[[next(a) for j in range(t)] for i in range(n)]
    visits=volume=0
    for i,s in enumerate(stock):
        b=cap[i]-s
        data=[next(a) for j in range(t)]
        require(b>0 and max(data)<=2*b and cap[i]<=4*b,'base or demand')
        volume+=max(0,sum(data)-s)
        total=0
        for j,d in enumerate(data):
            require(arrival[i][j]==(0 if j%3 else 6*b),'receipt schedule')
            require(b+total<=5*b*(1+j//3),'reserve sensitivity')
            total+=d
            if s<d:visits+=1;s=cap[i]
            s-=d
            require(s>=0,'unservable')
    return n,t,q,l,visits,volume
def main():
    src=Path('data/SRRP-instances.zip')
    require(hashlib.sha256(src.read_bytes()).hexdigest()=='f23891bb98cb7baa1e51314995e74907f459503d895a0f5541668d9855c3c9be','input ZIP')
    table=rows('instances')
    inputs={r['name']:r['sha256'] for r in rows('inputs')}
    costs={};exact=[];periods=nsku=service=volume=0
    with zipfile.ZipFile(src) as z,zipfile.ZipFile('results/routes.zip') as plans,zipfile.ZipFile('results/solver.zip') as logs:
        files=sorted(k for k in z.namelist() if k.endswith(('.txt','.dat')))
        require(len(files)==len(table)==len(plans.namelist())==620,'size')
        for k,name in enumerate(files):
            r=table[k];raw=z.read(name)
            require(name==r['path'] and int(r['id'])==k and inputs[name]==hashlib.sha256(raw).hexdigest(),k)
            p=json.loads(plans.read(str(k)+'.json'))
            cost=check(raw,p)[0]
            require(cost==int(r['cost']) and cost>=int(r['lower'])>=int(r['integer_lower']),k)
            costs[name]=int(cost)
            n,t,q,l,v,b=supply(raw)
            periods+=t;nsku+=n;service+=v>t*(l//30)
            volume+=k<320 and b>22500
            require((k in range(120,160))==bool(k<320 and q==1500 and l==500),k)
            if r['evidence']=='HiGHS':
                s=json.loads(logs.read(str(k)+'.json'))
                if k==124:
                    require(s['status']==2 and s['cutoff']==2*cost-2,k)
                else:
                    require(s['status']==0 and abs(s['bound']-2*cost)<.0001 and s['objective']==2*cost,k)
                    require(check(raw,s)[0]==cost,k)
                exact.append(k)
        for k in range(570,580):
            raw=z.read(files[k]);tag=Path(files[k]).stem
            ties=[json.loads(logs.read(f)) for f in logs.namelist() if f.startswith('ties/'+tag+'-')]
            require(len(ties)==ties[0]['count'],tag)
            pending=dict(orders(parse(raw)))
            for r in ties:
                require(abs(check(raw,r)[0]*2-r['bound'])<.0001 and abs(check(raw,r['first'])[0]*2-r['first_bound'])<.0001,tag)
                order=pending.pop(tuple(sorted((int(x),j) for x,j in r['splits'].items())))
                for first,best in zip(r['first']['routes'],r['routes']):
                    require(first==[i for i in order if i in set(best)],tag)
            require(not pending,tag)
            expected=next(r for r in rows('small30') if r['id']==tag)
            require(min(a['cost'] for a in ties)==2*float(expected['bestLGplus']),tag)
    require((periods,nsku,service,volume)==(7500,170250,515,236),'counts')
    require(len(exact)==94 and set(range(120,160)).issubset(exact),'solver record')
    print('620 plans verified, 7500 periods, 170250 SKU rows, 94 matching solver records.')
    print('Visits alone exclude',service,'files at 30 s. Net volume excludes',volume,'large files at Q=1500.')
    trace=rows('trace');ctrl=rows('controls')
    require(len(trace)==4800,'trace size')
    require(sum(int(r['Demand_slots'])<int(r['path'].split('/')[1].split()[0]) for r in trace)==330,'nominal sizes')
    require(sum(int(r['Demand_slots'])<25 for r in trace if 120<=int(r['id'])<160)==8,'sparse counts')
    for col,expected in [('zero',0),('demand',15)]:
        require(sum(abs(float(r[col])-float(r['ref_'+col]))<.05 for r in ctrl)==expected,col)
    overload={int(r['id']) for r in trace if int(r['T0_qty'])>int(r['Q'])}
    require(len(overload)==174 and len(overload&set(range(120,160)))==16,'T0')
    base=us=0
    for f in rows('figure8'):
        prefix='Large instances/'+f['count']+' items per cycle, '+f['skew']+' demand/'
        g=[cost for name,cost in costs.items() if name.startswith(prefix)]
        tr=[r for r in trace if r['path'].startswith(prefix)]
        require(len(tr)==150 and len(g)==10 and sum(g)<9.99*(float(f['lgplus'])-.05),prefix)
        c=next(r for r in ctrl if r['count']==f['count'] and r['skew']==f['skew'])
        for col,field in [('zero','T0_cost'),('demand','Demand_cost')]:
            require(sum(int(r[field]) for r in tr)==round(float(c[col])*10),prefix)
        base+=round(float(f['lgplus'])*10);us+=sum(g)
    print('Large',us,'Figure 8 estimate',base,'relative difference',100*(1-us/base))
    print('Sparse',sum(costs[files[i]] for i in range(120,160)),'Small',sum(costs[f] for f in files[320:]))
    print('The audit reads the solver records. It does not rerun or certify the MILP.')
if __name__=='__main__':main()
