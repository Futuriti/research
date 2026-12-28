"""Re-solve a Bath file or reconstruct the best-tie comparator on i75-t03."""
from pathlib import Path
import itertools,zipfile,sys,json,csv,argparse
from collections import defaultdict
from unittest.mock import patch
import model
from bath import parse
from routing import route
from verify import verify
from recheck import essential

def finish(d,r,ids):
    if 'sets' not in r:return r
    p=model.plan(d,[route(d,[ids[i] for i in g]) for g in r.pop('sets')])
    if verify(d,p)>r['objective']:raise ValueError('invalid route cost')
    r.update(p)
    return r
def ties(d):
    aisles=defaultdict(list)
    for r in d['items']:aisles[r['x']].append(r['y'])
    middle=sorted(aisles)[1:-1]
    choices=[]
    for x in middle:
        heights=[0]+sorted(aisles[x])+[d['height']]
        gaps=[b-a for a,b in itertools.pairwise(heights)]
        choices.append([j for j,v in enumerate(gaps) if v==max(gaps)])
    for indexes in itertools.product(*choices):yield dict(zip(middle,indexes))
def largest_gap(d,seconds):
    answers=[]
    for splits in ties(d):
        o=model.fixed(d,'LG',splits)
        pre=model.solve(d,'LG',order=o,seconds=seconds)
        if pre['status']!=0 or verify(d,model.plan(d,pre['routes']))!=pre['objective']:
            raise ValueError('first stage unresolved')
        best=model.solve(d,'joint',order=o,ceiling=pre['objective'],seconds=seconds)
        if best['status']!=0:raise ValueError('second stage unresolved')
        restricted=model.plan(d,[[i for i in o if i in g] for g in best['sets']])
        if verify(d,restricted)!=pre['objective']:raise ValueError('first-stage ceiling')
        ans=finish(d,best,range(len(d['items'])))
        ans.update(first=restricted,splits=splits)
        answers.append(ans)
    return dict(orders=len(answers),cost=min(r['cost'] for r in answers),runs=answers)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('id',type=int,choices=range(620),metavar='ID')
    parser.add_argument('--ties',action='store_true')
    parser.add_argument('--seconds',type=int,default=900)
    args=parser.parse_args()
    row=list(csv.DictReader(open('results/instances.csv')))[args.id]
    with zipfile.ZipFile('data/SRRP-instances.zip') as z:d=parse(z.read(row['path']))
    if args.ties:
        if not 570<=args.id<580:raise ValueError('tie experiment requires IDs 570 to 579')
        r=largest_gap(d,args.seconds)
    else:
        ids=[i for i,a in enumerate(d['items']) if sum(a['demand'])>a['stock']]
        with patch.object(model,'arcs',essential):
            r=finish(d,model.solve(dict(d,items=[d['items'][i] for i in ids]),'joint',args.seconds),ids)
    target=Path('tmp');target.mkdir(exist_ok=True)
    file=target/(str(args.id)+('-ties' if args.ties else '-joint')+'.json')
    file.write_text(json.dumps(r,indent=2))
    print(file, 'cost in matrix units',r.get('cost',float('nan'))/2,'status',r.get('status','all ties solved'))
if __name__=='__main__':main()
