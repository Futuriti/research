"""Independent replay of orders, first-stage ties, conditional bounds and source comparisons.
Run from the package root. --collect archives completed outputs of the two experiments.
"""
from pathlib import Path
import json,csv,sys,zipfile,math
from check import check,parse,orders,rows
from routing import route

def write(file,fields,data):
    with open('results/'+file+'.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(fields.split())
        out.writerows(data)

def read(name):return json.loads(Path(name).read_text())
def money(d,ids):
    seq=[0]+[j+1 for j in ids]+[0]
    return sum(d['matrix'][a][b] for a,b in zip(seq,seq[1:]))//2

def make_order(d,kind):
    ids=[i for i,a in enumerate(d['items']) if sum(a['demand'])>(a['stock'] if kind.endswith('_active') else 0)]
    if kind.startswith('rr'):
        full=route(d,ids)
    else:
        _,target=next(orders(dict(d,items=[d['items'][j] for j in ids])))
        full=[ids[j] for j in target]
        pivot=len(full)
        while pivot and full[pivot-1]//15<=14:pivot-=1
        full=full[pivot:]+full[:pivot]
    assert set(full)==set(ids) and len(ids)==len(full)
    return full

def replay(rec,seq,raw,d):
    assert len(set(seq))==len(seq)
    pre,post=[check(raw,rec[key])[0] for key in ('first','rerouted')]
    for a,b in zip(rec['first']['routes'],rec['rerouted']['routes'],strict=True):
        assert a==[j for j in seq if j in b] and len(a)==len(b) and set(a)==set(b)
        assert money(d,b)==money(d,route(d,a))
    assert pre>=post and post==int(post)
    return int(pre),int(post)

def collect():
    records={}
    for i in range(120,160):
        record={k:read(f'tmp/orders/{k}-{i}.json') for k in ('lg_demand','rr_active','rr_demand')}
        record['local']=read(f'tmp/ties/{i}.json')
        records[str(i)]=record
    assert all(r[k]['status']==0 for r in records.values() for k in ('rr_active','lg_demand','rr_demand'))
    Path('results/sensitivity.json').write_text(json.dumps(records,separators=(',',':')))

def main():
    original=read('results/paired.json')['central']
    sample=read('results/sensitivity.json')
    instances=rows('instances')
    policies=['lg_active','lg_demand','rr_active','rr_demand','local']
    output=[]
    with zipfile.ZipFile('data/SRRP-instances.zip') as archive:
        for i in range(120,160):
            name=instances[i]['path']
            record=sample[str(i)]
            record['lg_active']=original[i-120]
            raw=archive.read(name)
            d=parse(raw)
            active=[j for j,a in enumerate(d['items']) if sum(a['demand'])>a['stock']]
            cost=int(instances[i]['cost'])
            assert instances[i]['evidence']!='open' and name==record['lg_active']['path']
            values=[i,cost]
            for k in policies:
                r=record[k]
                assert r['id']==i
                if k=='local':
                    seq=record['lg_active']['order']
                else:
                    full=make_order(d,k)
                    if k!='lg_active':assert full==r['full'] and k==r['tag']
                    seq=[j for j in full if j in active]
                    assert seq==r['order'] and r['status']==0 and abs(r['bound']-r['first']['cost'])<1e-4
                before,after=replay(r,seq,raw,d)
                assert after>=cost
                if k=='local':
                    assert before==values[2] and after<=values[3]
                values.extend([before,after])
            values.extend([min(values[3:10:2]),record['local']['steps']])
            output.append(values)
    write('sensitivity','id joint '+' '.join(k+'_first '+k+'_plus' for k in policies)+' best_order local_edits',output)
    joint=sum(r[1] for r in output)
    assert joint==34254
    totals=[]
    for j,k in enumerate(policies):
        idx=3+2*j
        col=[r[idx]-r[1] for r in output]
        base=sum(col)+joint
        totals.append([k,sum(r[idx-1] for r in output),base,sum(col),round(100*sum(col)/base,5),
                       min(col),max(col),sum(x>0 for x in col)])
    write('policy_totals','policy stage_one rerouted difference percent minimum maximum wins',totals)
    print(totals)
    print('Best of four per file',sum(r[12] for r in output))
    scenarios=[]
    for skew,start,g in [('uniform',150,5.24),('20-40',120,5.42),('20-60',130,5.20),('20-80',140,4.34)]:
        group=output[start-120:start-110]
        from_plot=next(r for r in rows('figure8') if r['skew']==skew and r['count']=='25')
        H=round(10*float(from_plot['lgplus']))
        C=sum(r[1] for r in group)
        high=max(r[1] for r in group)
        reconstruction=sum(r[5] for r in group)
        # Worst-case displacement of ten copies of a rounded mean.
        lb=10*(H-C-.5)/high
        scenarios.append([skew,H,C,reconstruction,round(100*(reconstruction/H-1),5),high,g,lb])
    write('scenario','skew plotted joint lg_demand delta_pct max_joint appendix_G lower_pp',scenarios)
    print('Conditional contribution',sum(r[-1] for r in scenarios)/4,sum(r[-1] for r in scenarios)/sum(r[-2]+.005 for r in scenarios))
    print('Largest group deviation',max(abs(r[4]) for r in scenarios))
if __name__=='__main__':
    if '--collect' in sys.argv:collect()
    main()
