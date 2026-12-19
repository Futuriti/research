"""Numerical cross-checks of the paper's statements. No competition files required."""
import os
from pathlib import Path
import sys
from itertools import product

for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[var] = "1"
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "h86"))
import numpy as np
from scipy.stats import poisson
from exactloss import lost

if not __debug__:
    raise RuntimeError("Run without -O")

def ledger(a, c, x, y):
    residual = np.maximum(0, a-x) + c
    return np.maximum(0, x-a) + np.maximum(0, y-residual), np.maximum(0, residual-y)

def cost(n, q, h=.2, b=1.):
    return h*np.maximum(0, q-n) + b*np.maximum(0, n-q)

def check():
    count = 0
    for a,c,x,y in product(range(9), repeat=4):
        loss,r = ledger(a,c,x,y)
        assert r == a+c-x-y+loss
        assert loss == max(0,x+y-a-c)+min(max(x-a,0),max(c-y,0))
        if a:
            assert ledger(a-1,c+1,x,y)[0]-loss == int(x>=a and y<=c)
        count += 1
    print("Integer path checks:",count)
    # Independent reference, direct Poisson sums truncated far beyond the largest mean of 8.
    d = np.arange(90)
    x,y = d[:,None],d[None,:]
    worst = 0.
    for u,v in product((0.,.2,1.,3.,8.),repeat=2):
        prob = poisson.pmf(x,u)*poisson.pmf(y,v)
        states = list(product(range(9),repeat=2))
        a,c = np.array(states).T
        pred = lost(a,c,u+np.zeros(len(a)),v+np.zeros(len(c)))
        ref = np.array([np.sum(prob*ledger(i,j,x,y)[0]) for i,j in states])
        worst = max(worst,float(np.max(np.abs(pred-ref))))
    assert worst<1e-11
    print("Poisson states:",len(states)*25,"maximum absolute difference:",worst)
    increments = poisson.sf(4-np.arange(5),2)*poisson.cdf(np.arange(5),1)
    np.testing.assert_array_equal(np.round(increments,3),[.019,.105,.297,.583,.862])
    print("Figure 1:",increments)
    x,y,z = np.mgrid[0:4,0:4,0:4]
    # Product measures with atoms, including concentrated distributions.
    laws = np.array([[1.,0.,0.,0.],[.25,.25,.25,.25],[.6,.1,.1,.2],[0.,.5,0.,.5]])
    ntests = 0
    for px,py,pz in product(laws,repeat=3):
        mass = px[x]*py[y]*pz[z]
        for a,c in product(range(5),repeat=2):
            l,r = ledger(a,c,x,y)
            centered = l - np.sum(l*mass)
            net = z-r
            upper = .6*np.sum(mass*np.abs(centered))
            q = np.arange(5)[:,None,None,None]
            error = np.sum(mass*(cost(net+centered,q)-cost(net,q)),axis=(1,2,3))
            assert np.all(error>=-1e-12) and np.all(error<=upper+1e-12)
            if a==c==0 and pz[0]==1:
                assert abs(error[0]-upper)<1e-12
            ntests+=len(q)
    print("Independent cost checks:",ntests)

    # X, Y, Z increase in the same latent Bernoulli variable and in
    # their own independent shocks, hence their joint law is associated.
    common, ex, ey, ez = np.indices((2,2,2,2)).reshape(4,-1)
    tests = 0
    for i,j,k in product(range(1,4),repeat=3):
        x,y,z = i*common+ex, j*common+ey, k*common+ez
        for a,c in product(range(5),repeat=2):
            l,r = ledger(a,c,x,y)
            n = z-r
            d = l-l.mean()
            q = np.arange(6)[:,None]
            change = (cost(n+d,q)-cost(n,q)).mean(1)
            assert np.all(change >= -1e-12)
            assert np.all(change <= .6*np.abs(d).mean()+1e-12)
            tests += len(q)
    print("Associated cost checks:",tests)
    x,y,z = np.array([[2,0],[0,0],[0,2]])
    l,r = ledger(0,0,x,y)
    assert np.isclose(cost(z-r,1).mean(),.6)
    assert cost(z-r+l-l.mean(),1).mean()==0
    # Convolution and cost diagnostics versus direct independent summation.
    from exactnet import order, diagnostic
    support = np.arange(50)
    x,y = support[:,None], support[None,:]
    cases = 0
    for u,v,w in [(0,0,0),(.3,1,2),(4,0,.1),(1,3,5),(2,2,2)]:
        prob = poisson.pmf(x,u)*poisson.pmf(y,v)
        for a,c in product(range(4),repeat=2):
            l,r = ledger(a,c,x,y)
            pmass = np.bincount(r.ravel(),weights=prob.ravel(),minlength=a+c+1)
            net = support[None,:]-np.arange(len(pmass))[:,None]
            mass = pmass[:,None]*poisson.pmf(support,w)
            args = np.array([[u,v,w]]),np.array([a]),np.array([c])
            for k,p in [(0,.75),(5,5/6)]:
                q = next(q for q in range(50) if mass[net<=q].sum()>=p)
                assert order(*args,k)[0] == q
            check = diagnostic(*args,np.array([2]))
            assert abs(check["optimal_cost"]-(mass*cost(net,q)).sum())<1e-11
            assert abs(check["h86_cost"]-(mass*cost(net,2)).sum())<1e-11
            assert abs(check["loss_bound"]-.6*(prob*abs(l-(l*prob).sum())).sum())<1e-11
            cases += 1
    print("Exact net-demand states:",cases,"with two quantiles each")

if __name__=="__main__":
    check()


