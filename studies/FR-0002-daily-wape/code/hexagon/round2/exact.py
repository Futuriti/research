"""Independent finite checks with rational arithmetic and full enumeration."""
from fractions import Fraction as F
from itertools import permutations,combinations_with_replacement as multisets
from pathlib import Path
import json

def loss(y,w,m):
    return sum(a*abs(m-b) for a,b in zip(w,y))
def med(y,w):
    return next(y[i] for i in range(len(y)) if 2*sum(w[:i+1])>=sum(w))
def check(y,d):
    n=len(y)
    all_w={tuple(F(1,t) for t in p) for p in permutations(d) if all(a<=b for a,b in zip(y,p))}
    opt={w:min(loss(y,w,v) for v in y) for w in all_w}
    def risk(w,m):return loss(y,w,m)-opt[w]
    lo=tuple(F(1,t) for t in d)
    remaining=list(range(n))
    w=[None]*n
    for t in d:
        j=max(i for i in remaining if y[i]<=t)
        w[j]=F(1,t)
        remaining.remove(j)
    hi=tuple(w)
    assert lo in all_w and hi in all_w
    l,r=med(y,lo),med(y,hi)
    assert l<=r
    def gap(x):return risk(lo,x)-risk(hi,x)
    roots=[]
    for a,b in zip(y,y[1:]):
        if l<=a<b<=r and gap(a)<0<gap(b):
            roots.append(a-gap(a)*(b-a)/(gap(b)-gap(a)))
    roots.extend(x for x in y if l<=x<=r and not gap(x))
    z=min(roots)
    assert gap(z)==0
    # Compare against all matchings at a grid, every knot and the crossing.
    for m in set(y)|{F(-1),F(3,2),F(5),z}:
        assert max(risk(q,m) for q in all_w)==max(risk(lo,m),risk(hi,m))
    active=[q for q in all_w if risk(q,z)==risk(lo,z)]
    left=min(sum(v*(1 if u<z else -1) for u,v in zip(y,q)) for q in active)
    right=max(sum(v*(1 if u<=z else -1) for u,v in zip(y,q)) for q in active)
    assert left<=0<=right
    if y[-1]<=d[0]:
        k=next(i for i in range(1,n+1) if 2*sum(lo[:i])>=sum(lo))
        def c(j):return 2*sum(lo[:j])-sum(lo)
        for t in [*y,z,*[(a+b)/2 for a,b in zip(y,y[1:])]]:
            if y[k-1]<=t<=y[n-k]:
                a=b=0
                for j in range(k,n-k+1):
                    h=y[j]-y[j-1]
                    s=min(h,max(0,t-y[j-1]))
                    a+=c(j)*s
                    b+=c(n-j)*(h-s)
                assert a==risk(lo,t) and b==risk(hi,t)
        if k==(n+1)//2:
            mid=(y[(n-1)//2]+y[n//2])/2
            assert risk(lo,mid)==risk(hi,mid)==risk(lo,z)
    return z,risk(lo,z)/n

def main():
    report={'instances':0,'constrained':0}
    for n in range(1,5):
        for y in multisets(map(F,[0,1,2,4]),n):
            for d in multisets(map(F,[1,2,3,5]),n):
                if any(a>b for a,b in zip(y,d)):continue
                check(y,d)
                report['instances']+=1
                report['constrained']+=int(y[-1]>d[0])
    z,val=check(tuple(map(F,[1,3,3])),tuple(map(F,[10,100,100])))
    assert (z,val)==(F(19,9),F(4,135))
    report.update(example=str(z),regret=str(val))
    print(report)
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
