"""Diagnostic controls only. Retain negative balances when cycle one is skipped."""
import csv,zipfile
from bath import parse
from routing import network

def prepare(d):
    layers,end=network(d,range(450))
    result=[]
    for layer in layers:
        all_ids=set(i for a in layer for i in a[3])
        result.append((all_ids,[(u,v,w) for u,v,w,*_ in layer],layer))
    return result,end

def cost(pre,ids):
    layers,end=pre
    dist=[100000]*(end+1)
    dist[0]=0
    s=set(ids)
    for keys,free,layer in layers:
        if keys.isdisjoint(s):
            options=free
        else:
            need=keys & s
            options=[(a[0],a[1],a[2]) for a in layer if need.issubset(a[3])]
        for u,v,w in options:
            t=dist[u]+w
            if t<dist[v]:
                dist[v]=t
    assert dist[end]<100000
    return dist[end]/2


def simulate(d,den,skip,ceil):
    sets=[set() for _ in range(15)]
    for i,r in enumerate(d['items']):
        s=r['stock']
        threshold=(r['cap']+(den-1 if ceil else 0))//den if den else 0
        for t,q in enumerate(r['demand']):
            if (t or not skip) and s-q<threshold:
                sets[t].add(i)
                s=r['cap']
            s-=q
    return sets

def main():
    variants=[('zero',0,False,False),('zero',0,True,False)]
    for name,q in [('half',2),('quarter',4)]:
        variants.extend([(name,q,True,False),(name,q,True,True),(name,q,False,False),(name,q,False,True)])
    graph=None
    with zipfile.ZipFile('data/SRRP-instances.zip') as archive,open('results/thresholds.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['skew','count','policy','skip','ceil','matrix','figure','excess','short_files','short_slots'])
        for row in csv.DictReader(open('results/figure8.csv')):
            folder=f"Large instances/{row['count']} items per cycle, {row['skew']} demand/"
            totals=[0]*len(variants)
            short=[]
            for path in sorted(p for p in archive.namelist() if p.startswith(folder) and p.endswith('.txt')):
                data=parse(archive.read(path))
                if graph is None:graph=prepare(data)
                short.append(sum(i['stock']<i['demand'][0] for i in data['items']))
                for j,(_,den,skip,ceil) in enumerate(variants):
                    totals[j]+=sum(cost(graph,s) for s in simulate(data,den,skip,ceil) if s)
            assert len(short)==10
            for total,(name,den,skip,ceil) in zip(totals,variants):
                ref=round(10*float(row[name]))
                out.writerow([row['skew'],row['count'],name,int(skip),int(ceil),total/10,ref/10,(total-ref)/10,sum(v>0 for v in short),sum(short)])
            f.flush()
    rows=list(csv.DictReader(open('results/thresholds.csv')))
    for name,_,skip,ceil in variants:
        group=[r for r in rows if (r['policy'],r['skip'],r['ceil'])==(name,str(int(skip)),str(int(ceil)))]
        diff=[round(float(r['excess'])*10) for r in group]
        print(name,skip,ceil,diff.count(0),sum(diff),min(diff)/10,max(diff)/10)
    print('Negative stocks',sum(int(r['short_files']) for r in group),sum(int(r['short_slots']) for r in group))
if __name__=='__main__':main()
