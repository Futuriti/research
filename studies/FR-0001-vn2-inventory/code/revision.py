"""Post-replay controls. No H86 parameters are updated."""
import argparse
from datetime import date, timedelta
from pathlib import Path
import hashlib
import json
import os
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from run import ROOT, POLICY, ARCHIVE_ROOT, require_equal
for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[var] = "1"
sys.dont_write_bytecode = True
sys.path.insert(0, str(POLICY))
import numpy as np
import pandas as pd
from scipy.special import pdtrik, ndtri, pdtr
from scipy.stats import qmc
from precompetition import ORIGINS, H86_COSTS
from mix import mix
from volume import segment
from exactloss import lost
from project import project, Z
from rules import decision, loss
import exactnet

COVERS = np.arange(20, 37) / 8
PROBS = np.arange(24, 37) / 40
METHODS = ['H86','zero','pooled','no_scenarios','no_level','no_may','bare','exact','H55']
def cover(w):
    return f'cover_{w:.3f}'


def predictions(x, b, m, k):
    t = x.shape[1]
    obs = np.where(b, x, np.nan)
    weeks = np.arange(t) % 52
    seasonal = np.bincount(weeks, np.nanmean(obs, axis=0)) / np.bincount(weeks)
    level = np.nansum(obs[:, -13:] / seasonal[weeks[-13:]], axis=1) / b[:, -13:].sum(1).clip(1)
    base = level[:, None] * seasonal[np.arange(t, t+5) % 52]
    raw = mix(x, b, m, k, 'bayes')
    f = raw.copy()
    mask = m[:, 1] == 23
    y = x[mask]
    f[mask] *= .75 + .25*(np.median(y[:, -26:].sum(0))+1)/(y[:, -13:].sum()/13+1)
    # May adjustments act only on groups excluded from the second share blend.
    plain = f.copy()
    dt = date(2021, 4, 12) + timedelta(weeks=t)
    d = (dt-date(dt.year, 5, 10)).days + 7*np.arange(3)
    plain[segment(m) & ~mask] /= np.select(
        [(-14<d)&(d<=-7), (-7<d)&(d<=0), (0<d)&(d<=7)], [1.08,1.24,.87], 1.)
    from features import model
    eligible = segment(m) & ~mask
    np.testing.assert_allclose(plain[eligible], model(x,b,m,k,'calendar')[eligible], atol=1e-12)
    bare = plain.copy()
    bare[mask] = raw[mask]
    return dict(base=base, H86=f, no_may=plain, bare=bare, no_level=raw, H55=raw)


def scenarios(v, a, c, k, p, z):
    samples = v[:,:,None] + np.sqrt(v+(.45*v)**2)[:,:,None]*z.T
    return project(np.rint(samples.clip(0)), a, c, k, p)


def quantity(method, pred, a, c, k, mask, diagnostic):
    if method.startswith('cover'):
        w = float(method.split('_')[1])
        return np.rint((pred['base'] @ (w-np.arange(5)).clip(0,1)-a-c).clip(0))
    p = float(method[2:]) if method.startswith('p_') else .75
    f = pred.get(method, pred['H86'])
    if method.startswith('swap_'):
        f = pred['H86'].copy()
        if 'base' in method:
            f[~mask] = pred['base'][~mask,:3]
    if method == 'H55':
        return decision(f, a, c, k, 'adjusted')
    if method == 'zero':
        correction = 0
    elif method == 'pooled':
        correction = loss(a+c, f[:, :2].sum(1))
    else:
        correction = lost(a, c, f[:, 0], f[:, 1])
    target = pdtrik(5/6 if k == 5 else p, f.sum(1).clip(1e-8))
    q = (np.ceil(target-correction)-a-c).clip(0)
    if method.endswith('_three'):
        q[~mask] = np.rint((f[~mask].sum(1)-a[~mask]-c[~mask]).clip(0))
    if method == 'exact':
        q[~mask] = exactnet.order(f[~mask], a[~mask], c[~mask], k)
    if method not in ('no_scenarios', 'bare'):
        q[mask] = scenarios(f[mask], a[mask], c[mask], k, p, Z)
    if diagnostic is not None and k == 5 and method == 'H86':
        diagnostic.update(exactnet.diagnostic(f[~mask],a[~mask],c[~mask],q[~mask]))
    return q


def simulate(a, c, outcomes, decide):
    held = np.zeros_like(a)
    missed = np.zeros_like(a)
    orders = []
    for k in range(8):
        q = decide(a, c, k) if k < 6 else np.zeros_like(a)
        if k < 6:
            if not np.all((q >= 0) & (q == np.rint(q))):
                raise ValueError('invalid order')
            orders.append(q)
        net = a-outcomes[:, k]
        if k >= 2:
            held += net.clip(0)
            missed += (-net).clip(0)
        a, c = net.clip(0)+c, q
    return np.column_stack((held/5, missed, (held+5*missed)/5, orders[-1])), orders


def forecast_check(pairs):
    f, y = (np.stack(t) for t in zip(*pairs))
    e = y.sum(-1)-f.sum(-1)
    mu = f.sum(-1)
    first = (y-f)[:,:,:,0]
    threshold = np.ceil(pdtrik(.75, mu.clip(1e-8)))
    return dict(n=e.size, bias=e.mean(), mae=np.abs(e).mean(), rmse=np.sqrt((e**2).mean()),
                wape=np.abs(e).sum()/y.sum(), dispersion=(e**2).sum()/mu.sum(),
                lag1=np.corrcoef(first[:,:-1].ravel(), first[:,1:].ravel())[0,1],
                within=np.corrcoef((y-f)[:,:,:,:-1].ravel(),(y-f)[:,:,:,1:].ravel())[0,1],
                coverage=np.mean(y.sum(-1) <= threshold), implied=pdtr(threshold,mu).mean())


def boot(m, scores, methods):
    rng = np.random.default_rng(86)
    delta = np.stack([scores[name][:,2] - scores['H86'][:,2] for name in methods], axis=1)
    rows = []
    for j, unit in enumerate(['store','product']):
        groups = np.unique(m[:,j])
        totals = np.stack([delta[m[:,j]==g].sum(0) for g in groups])
        draws = np.vstack([totals[rng.integers(len(groups),size=(250,len(groups)))].sum(1)
                           for _ in range(40)])
        for name, point, sample in zip(methods, delta.sum(0), draws.T):
            rows.append([name, unit, len(groups), point, sample.std(ddof=1),
                         *np.quantile(sample, [.025,.975])])
    return pd.DataFrame(rows,columns=['method','cluster','n','delta','sd','lo','hi'])


def evaluate(dataset, checks, out):
    sys.path.insert(0,str(dataset))
    from vn2_simulate import load, read_table, sales_file
    data = load(dataset/'Data')
    start = read_table(sales_file(0, data['folder']))
    idx = start.index
    m = data['master'].loc[idx].reset_index().to_numpy(int)
    mask = m[:,1] == 23
    methods = METHODS+[cover(w) for w in COVERS]+[f'p_{p:.3f}' for p in PROBS]
    methods += ['swap_base_three','swap_h86_three','swap_base_proxy']
    records = []
    forecasts = {'base':[], 'H86':[]}
    diagnostic = {}
    for o in (*ORIGINS,157):
        live = o == 157
        if live:
            hist = pd.DataFrame(records).groupby('method').cost.mean()
            chosen = min(COVERS, key=lambda w: hist[cover(w)])
            print('Coverage selected on 12 episodes:', chosen)
            state = data['initial'].loc[idx]
            a = (state['End Inventory']+state['In Transit W+1']).to_numpy(float)
            c = state['In Transit W+2'].to_numpy(float)
            from vn2_benchmark import policy as original
            from vn2_play import play
            official, _ = play(original, data)
            table = data['sales'].loc[idx]
        else:
            table = start
            level = table.iloc[:,o-13:o].to_numpy(float).mean(1)*1.1
            a, c = np.ceil(level), np.rint(level)
        x = table.to_numpy(float)
        b = data['in_stock'].loc[idx,table.columns].to_numpy(bool)
        preds = []
        for k in range(6):
            t = o+k
            if live:
                require_equal('sales prefix', read_table(sales_file(k,data['folder'])).equals(table.iloc[:,:t]), True)
            preds.append(predictions(x[:,:t].copy(), b[:,:t].copy(), m, k))
        outcomes = x[:,o:o+8]
        if not live:
            actual = np.stack([outcomes[~mask,k:k+3] for k in range(6)])
            for name in forecasts:
                forecasts[name].append((np.stack([f[name][~mask,:3] for f in preds]),actual))
        scores = {}
        for name in methods:
            def decide(available, later, k):
                return quantity(name, preds[k], available, later, k, mask, diagnostic if live else None)
            matrix, orders = simulate(a, c, outcomes, decide)
            if live and name == cover(4):
                for current, reference in zip(orders, official, strict=True):
                    np.testing.assert_array_equal(current,reference.loc[idx].to_numpy())
            scores[name] = matrix
            h,l,cost,last = matrix.sum(0)
            records.append(dict(origin=o,method=name,holding=h,lost=l,cost=round(cost,1),last=last))
            if name == 'H86':
                if live:
                    for q, check in zip(orders,checks['orders'],strict=True):
                        raw = pd.Series(q.astype(int), index=idx, name='Orders').to_frame().to_csv(lineterminator='\n')
                        require_equal('order digest',hashlib.sha256(raw.encode()).hexdigest(),check['lf'])
                else:
                    require_equal('H86 history', round(cost,1), H86_COSTS[ORIGINS.index(o)])
        np.testing.assert_array_equal(scores['p_0.750'],scores['H86'])
    # After the replay, trace the benchmark in the interval bracketing
    # H86's missed units. Choose by service distance only, then coverage.
    trace = []
    for steps in range(3625,3751):
        weeks = steps / 1000
        def at_cover(available, later, k):
            return quantity(cover(weeks), preds[k], available, later, k, mask, None)
        ledger, _ = simulate(a, c, outcomes, at_cover)
        h, l, total, _ = ledger.sum(0)
        trace.append((weeks, round(h,1), int(l), round(total,1)))
    service = pd.DataFrame(trace, columns=['weeks','holding','lost','cost'])
    service.to_csv(out/'service.csv', index=False)
    target = int(scores['H86'][:,1].sum())
    closest = min(trace,key=lambda row:(abs(row[2]-target),row[0]))
    lo, hi = trace[0], trace[-1]
    assert lo[2] >= target >= hi[2]
    estimate = lo[3] + (target-lo[2])*(hi[3]-lo[3])/(hi[2]-lo[2])
    print("Service match (weeks, holding, missed, cost):", closest)
    print("Interpolated cost:", estimate)
    frame = pd.DataFrame(records)
    avg = frame[frame.origin!=157].groupby('method').cost.agg(['mean','std'])
    summary = frame[frame.origin==157].set_index('method').drop(columns='origin').join(avg)
    require_equal('benchmark',summary.loc[cover(4),'cost'],4334.)
    require_equal('H55',round(summary.loc['H55','mean'],2),4335.68)
    frame.to_csv(out/'episodes.csv', index=False, float_format='%.1f')
    summary.to_csv(out/'summary.csv',float_format='%.6f')
    print(summary.round(2))
    intervals = boot(m,scores,[cover(4),cover(chosen),'zero','pooled','no_scenarios','bare','exact','H55'])
    intervals.to_csv(out/'bootstrap.csv',index=False,float_format='%.6f')
    print(intervals.round(2))
    fixed = scores['H86'][~mask,2].sum()
    seeds = []
    for seed in range(200):
        normals = ndtri(qmc.Sobol(3,scramble=True,seed=seed).random_base2(8))
        def alternative(available, later, k):
            return scenarios(preds[k]['H86'][mask], available, later, k, .75, normals)
        mat, _ = simulate(a[mask], c[mask], outcomes[mask], alternative)
        seeds.append(round(fixed+mat[:,2].sum(),1))
    pd.DataFrame(dict(seed=range(200),cost=seeds)).to_csv(out/'seeds.csv',index=False)
    report = dict(cover=chosen,final=diagnostic,forecast={n:forecast_check(p) for n,p in forecasts.items()},
                  seeds=dict(mean=np.mean(seeds),sd=np.std(seeds,ddof=1),
                             quantiles=np.quantile(seeds,[0,.025,.5,.975,1]).tolist(),
                             at_most_3669=int(np.sum(np.array(seeds)<=3669))))
    result = json.dumps(report,indent=2)
    print(result)
    (out/'diagnostics.json').write_text(result+'\n',encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',required=True,type=Path)
    parser.add_argument('--out',required=True,type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    checks = json.loads((ROOT/'checks.json').read_text(encoding='utf-8'))
    for name, expected in checks['policy'].items():
        require_equal(name,hashlib.sha256((POLICY/name).read_bytes()).hexdigest(),expected)
    with args.archive.open('rb') as stream, TemporaryDirectory(prefix='vn2-revision-') as tmp:
        require_equal('ZIP',hashlib.file_digest(stream,'sha256').hexdigest(),checks['archive'])
        stream.seek(0)
        with ZipFile(stream) as z:
            z.extractall(tmp)
        evaluate(Path(tmp)/ARCHIVE_ROOT,checks,args.out)




