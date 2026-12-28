"""Exhaustive enumeration for Appendix D, including independent stock replay."""
import itertools,json
from verify import verify
w=json.load(open('results/witness.json'))
d=w['data']
coords=[(r['x'],r['y']) for r in d['items']]+[(0,0)]
def distance(i,j):
    x,y=coords[i];a,b=coords[j]
    return abs(y-b) if x==a else abs(x-a)+min(y+b,20-y-b)
def shortest(ids):
    return min(sum(distance(i,j) for i,j in itertools.pairwise((-1,)+p+(-1,))) for p in itertools.permutations(ids))
for tag,expected in [('layer_plan',[48,30,0]),('cheaper_plan',[30,44,0])]:
    p=w[tag]
    lengths=[shortest(g) for g in p['routes']]
    if lengths!=expected or verify(d,p)!=sum(lengths)+180:raise ValueError(tag)
    print(tag,lengths,'service-inclusive at 2 m/s',sum(lengths)/2+180)

# Check all 16^3 schedules after minimizing over permutations of each set.
choices={}
for mask in range(16):
    selected=tuple(i for i in range(4) if mask>>i&1)
    choices[selected]=shortest(selected)
best=10**9
for sched in itertools.product(choices,repeat=3):
    stock=[r['stock'] for r in d['items']]
    reserve=[0]*4
    for t,visits in enumerate(sched):
        load=0
        for i,r in enumerate(d['items']):
            q=r['cap']-stock[i] if i in visits else 0
            load+=q
            reserve[i]+=r['arrivals'][t]-q
            stock[i]+=q-r['demand'][t]
        if min(stock+reserve)<0 or load>d['load'] or choices[visits]+30*len(visits)>d['limit']:
            break
    else:
        best=min(best,sum(choices[v] for v in sched))
assert best==74
print('All 4096 schedules checked, minimum travel',best)
