"""Check the service comparison, H55 and curve ordering from aggregate CSVs."""
import csv
from fractions import Fraction as F
from pathlib import Path
import sys

def read(name):
    with (directory / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def interpolate(points, x):
    for (a, u), (b, v) in zip(points, points[1:]):
        if a <= x <= b:
            return u + (v-u)*(x-a)/(b-a)
    raise ValueError('outside common range')

if __name__ == '__main__':
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit('Run python check_results.py RESULTS_DIRECTORY without -O')
    directory = Path(sys.argv[1])
    summary = {row['method']:row for row in read('summary.csv')}
    assert len(summary) == 42
    episodes = read('episodes.csv')
    assert len(episodes) == 42*13
    saved = {}
    for method in ('H55','H86'):
        saved[method] = sum(F(r['cost']) for r in episodes
                            if r['method']==method and r['origin']!='157') / 12
    assert saved['H55']-saved['H86']==F('33.65')
    assert F(summary['H55']['cost'])-F(summary['H86']['cost']) == -F('69.6')
    print('H55 minus H86, development mean and replay (EUR): +33.65, -69.60')
    def curve(prefix):
        return sorted((F(row['lost']),F(row['cost'])) for name,row in summary.items()
                      if name.startswith(prefix))
    b, p = curve('cover_'), curve('p_')
    left, right = max(b[0][0],p[0][0]), min(b[-1][0],p[-1][0])
    # Difference is affine between consecutive knots of the joint partition.
    knots = sorted({x for x,y in b+p if left <= x <= right})
    gaps = [interpolate(b,x)-interpolate(p,x) for x in knots]
    assert (left,right)==(834,1917) and min(gaps)>0
    print('Benchmark above H86 at all',len(knots),'joint knots from',left,'to',right)
    target=F(summary['H86']['lost'])
    trace=read('service.csv')
    assert [F(r['weeks']) for r in trace]==[F(i,1000) for i in range(3625,3751)]
    match=min(trace,key=lambda r:(abs(F(r['lost'])-target),F(r['weeks'])))
    assert F(match['lost'])==target==1329 and F(match['weeks'])==F('3.675')
    gap=F(match['cost'])-F(summary['H86']['cost'])
    assert gap==F('372.40')==F(match['holding'])-F(summary['H86']['holding'])
    print(f'At {target} lost units, interpolated benchmark EUR {float(interpolate(b,target)):.2f}')
    print(f"At {match['weeks']} weeks, replay EUR {match['cost']}, gap EUR {float(gap):.2f}")

