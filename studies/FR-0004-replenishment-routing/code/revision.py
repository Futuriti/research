"""Audit the fixed-order comparators, matched percentages and reported gaps."""
import csv, json, zipfile, sys
from pathlib import Path
from check import rows, orders, check, parse
from routing import route

def write(name,fields,records):
    with open('results/'+name+'.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(fields.split())
        out.writerows(records)

records=rows('instances')
with zipfile.ZipFile('data/SRRP-instances.zip') as archive:
    byname={r['file']:r for r in rows('overlap')}
    overlap=[]
    calibration=json.loads(Path('results/calibration.json').read_text())
    for r in rows('small30'):
        if r['id'] not in byname:continue
        ref=byname[r['id']]
        opt=int(r['opt'].split('.')[0])
        assert opt==int(ref['joint'])
        cost=int(float(r['LGplus']))
        log=calibration[r['id']]
        raw=archive.read('Small instances/'+r['id']+'.dat')
        d=parse(raw)
        _,sequence=next(orders(d))
        assert log['status']==0 and abs(log['bound']-log['cost'])<1e-4
        assert check(raw,log)[0]==float(r['LG'])
        assert all(g==[i for i in sequence if i in g] for g in log['routes'])
        post=dict(routes=[route(d,g) for g in log['routes']],cost=2*cost)
        assert check(raw,post)[0]==cost
        gap=100*(cost-opt)/opt
        printed=float(ref['printed_pct'])
        sign='equal' if abs(gap-printed)<=.005 else 'lower' if gap<printed else 'higher'
        overlap.append([r['id'],opt,cost,ref['printed_pct'],f'{gap:.2f}',sign,round(opt*(1+printed/100))])
    assert [sum(a[5]==s for a in overlap) for s in ('equal','lower','higher')]==[12,4,1]
    write('overlap','file joint local_LGplus printed_pct local_pct local_gap inferred_if_same_opt',overlap)
    gaps=[]
    for group,part in [('large',records[:320]),('small',records[320:])]:
        op=[x for x in part if x['evidence']=='open']
        u=sum(int(x['cost']) for x in op)
        l=sum(float(x['lower']) for x in op)
        assert all(0<=float(x['lower'])<=int(x['cost']) for x in op)
        gaps.append([group,len(op),u,int(l),round(100*(1-l/u),5),round(max(100*(1-float(x['lower'])/int(x['cost'])) for x in op),5)])
    write('open_gaps','group files upper lower gap_pct max_pct',gaps)
    print(gaps)
    if '--collect' in sys.argv:
        data={kind:[json.loads(Path(f'tmp/{kind}/{i}.json').read_text()) for i in range(120,160)] for kind in ('central','runs')}
        Path('results/paired.json').write_text(json.dumps(data,separators=(',',':')))
    data=json.loads(Path('results/paired.json').read_text())
    output=[]
    for i in range(120,160):
        record=records[i]
        raw=archive.read(record['path'])
        d=parse(raw)
        ids=[j for j,a in enumerate(d['items']) if sum(a['demand'])>a['stock']]
        _,order=next(orders(dict(d,items=[d['items'][j] for j in ids])))
        left=[ids[j] for j in order]
        k=len(left)
        while k and left[k-1]//15<=14:k-=1
        central=left[k:]+left[:k]
        values=[i,record['path'],int(record['cost'])]
        for kind,sequence in [('central',central),('runs',left)]:
            s=data[kind][i-120]
            assert s['id']==i and s['path']==record['path'] and sequence==s['order']
            assert s['status']==0 and abs(s['bound']-s['first']['cost'])<1e-4
            pre=check(raw,s['first'])[0]
            post=check(raw,s['rerouted'])[0]
            assert post<=pre and post>=values[2]
            for a,b in zip(s['first']['routes'],s['rerouted']['routes'],strict=True):
                assert a==[j for j in sequence if j in b] and route(d,a)==b
            values.extend([int(pre),int(post),int(post)-values[2],s['seconds']])
        output.append(values)
    write('paired','id path joint central_first central_plus saving seconds left_first left_plus saving_left seconds_left',output)
    for k in (4,8):
        diffs=[v[k+1] for v in output]
        base=sum(v[k] for v in output)
        print(k,base,sum(diffs),100*sum(diffs)/base,min(diffs),max(diffs),sum(v[k+2] for v in output))
    assert sum(v[2] for v in output)==34254
    assert sum(v[4] for v in output)==35208 and sum(v[8] for v in output)==36790
    assert sum(min(v[4],v[8]) for v in output)==35196 and sum(v[8]<v[4] for v in output)==2
    assert min(v[5] for v in output)==6 and max(v[5] for v in output)==44
    assert all(min(v[5],v[9])>0 for v in output)
    counts=[]
    for part in [records[:320],records[320:]]:
        ns=[]
        for r in part:
            raw=archive.read(r['path']).split(b'Distance matrix')[0].splitlines()
            n=int(raw[0].split(b':')[1])
            ns.append(sum(int(x)<int(y.split()[0]) for x,y in zip(raw[5:5+n],raw[8+3*n:8+4*n],strict=True)))
        counts.append([sum(ns),sum(v>0 for v in ns)])
    print('First-cycle deficits',counts)
    assert counts[0][0]==7135 and counts[1][0]==0
    tr=rows('thresholds')
    assert len(tr)==320
    for p in ['zero','quarter','half']:
        for skip,ceil in [(0,0),(1,0),(1,1),(0,1)]:
            q=[r for r in tr if (r['policy'],r['skip'],r['ceil'])==(p,str(skip),str(ceil))]
            if p=='zero' and ceil:continue
            assert len(q)==32
            if skip:
                assert [sum(int(r[col]) for r in q) for col in ('short_slots','short_files')]==counts[0]
            x=[round(10*float(r['excess'])) for r in q]
            print(p,skip,ceil,sum(x),x.count(0),min(x)/10,max(x)/10)
