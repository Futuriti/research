"""Report multi-phase results only after all five pairs are ready for a class."""
from pathlib import Path
import csv,json,sys,statistics as st
from multi import paper,digest,verify,limits
from collections import Counter
root=Path("013-multi")
policy=json.loads((root/'policy.json').read_text())
def load(name,seed,recheck):
    key=f'{name}-{seed}'
    p=json.loads((root/(key+'.pair')).read_text())
    assert p['seed']==seed and p['name']==name and p['policy']==policy[name]
    a,b=p['candidate'],p['control']
    assert a['algorithm']==policy[name]
    assert a['sha256']==b['sha256'] and a['binary']==b['binary']
    for row in (a,b):
        assert row['feasible'] and row['mode']=='multi' and row['phases']==len(row['phase_costs'])==101
        for category in ('cost','items','orders'):
            field='phase_costs' if category=='cost' else 'phase_'+category
            assert len(row[field])==101 and sum(row[field])==row['total_'+category]
        assert row['cost100']==sum(row['phase_costs'][:100])
        if recheck:
            path=Path(f'data/m-{key}.bin')
            method=row['algorithm'] if row['algorithm']!='Soft+CVRP' else 'cvrp'
            out=root/(key+'-101-'+method+'.jsonl')
            assert digest(path)==row['sha256'] and digest(out)==row['routes_hash']
            assert all(row[k]==v for k,v in verify(path,out).items())
    if p['certified']:
        assert 0<p['comparison']==b['lower_sum']==sum(b['lower'])<=b['total_cost']
        assert all(x<=y for x,y in zip(b['lower'],b['phase_costs']))
        assert a['total_cost']<=p['comparison']*.99
    else:
        assert b['algorithm']=='Soft+CVRP' and p['comparison']==b['total_cost']
    return p
def report(recheck=False):
    lines=['# Test wielofazowy','',
           'Wyniki obejmują fazę początkową i 100 uzupełnień. Każda klasa to pięć niezależnie wygenerowanych strumieni. Dodatnia oszczędność oznacza krótszą drogę. Niższa wartość odniesienia utrudnia wykazanie poprawy.',
           '', '| Klasa | Artykuł | Odniesienie lokalne | F1 | SD F1 | Zysk do artykułu | Zysk lokalny | Wygrane | Pary z granicą |',
           '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    more=['','## Obsługa i czas','',
          'W parach liczb pierwsza dotyczy kontroli, druga F1. Koszt na sztukę kontrolną liczony jest względem tego samego odniesienia co zysk lokalny. Wiek dotyczy zamówień otwartych po ostatniej fazie przed zwiększeniem wieku. Czasy obejmują rozwiązanie całego przebiegu, bez generowania strumienia i weryfikacji.',
          '', '| Klasa | Śr. sztuk | Droga na sztukę | Śr. wiek | Najwyższy wiek | Śr. s | Szczyt MiB | Limit spełniony |',
          '|---|---:|---:|---:|---:|---:|---:|---|']
    sensitivity=['','## Pierwsze 100 faz','',
                 'Dla tego przekroju podaję osiągalny koszt faktycznie zapisanych tras kontrolnych, również gdy dla 101 faz do porównania wystarczyła dolna granica.',
                 '', '| Klasa | Kontrola | F1 | Śr. sztuk F1 | SD różnicy kosztów na 101 fazach |',
                 '|---|---:|---:|---:|---:|']
    raw=[]
    passed=done=0
    for name in policy:
        if not all((root/f'{name}-{seed}.pair').exists() for seed in range(20261219,20261224)):continue
        pairs=[load(name,seed,recheck) for seed in range(20261219,20261224)]
        c=[p['candidate'] for p in pairs];b=[p['control'] for p in pairs]
        def avg(rows,key):return st.mean(r[key] for r in rows)
        def mx(rows,key):return max(r[key] for r in rows)
        C=avg(c,'total_cost');R=avg(pairs,'comparison');P=paper[name]
        gap=[p['comparison']-p['candidate']['total_cost'] for p in pairs]
        sd=st.stdev(r['total_cost'] for r in c)
        ok=max(mx(c,'seconds'),mx(b,'seconds'))<=limits[name]*101
        done+=1;passed+=int(ok and C<=.99*min(P,R))
        lines.append(f"| {name} | {P} | {R:.1f} | {C:.1f} | {sd:.1f} | {100*(1-C/P):.2f}% | {100*(1-C/R):.2f}% | {sum(g>0 for g in gap)}/5 | {sum(p['certified'] for p in pairs)}/5 |")
        more.append(f"| {name} | {avg(b,'total_items'):.1f} / {avg(c,'total_items'):.1f} | {R/avg(b,'total_items'):.3f} / {C/avg(c,'total_items'):.3f} | {avg(b,'open_order_age_mean'):.2f} / {avg(c,'open_order_age_mean'):.2f} | {mx(b,'open_order_age_max')} / {mx(c,'open_order_age_max')} | {avg(b,'seconds'):.1f} / {avg(c,'seconds'):.1f} | {mx(b,'peak_bytes')/2**20:.1f} / {mx(c,'peak_bytes')/2**20:.1f} | {'tak' if ok else 'nie'} |")
        sensitivity.append(f"| {name} | {avg(b,'cost100'):.1f} | {avg(c,'cost100'):.1f} | {st.mean(sum(v['phase_items'][:100]) for v in c):.1f} | {st.stdev(gap):.1f} |")
        for p,a,r in zip(pairs,c,b):
            raw.append([name,p['seed'],a['sha256'],p['certified'],p['comparison'],r['total_cost'],a['total_cost'],r['total_items'],a['total_items'],r['total_orders'],a['total_orders'],r['seconds'],a['seconds'],r['peak_bytes'],a['peak_bytes'],r['open_order_age_max'],a['open_order_age_max']])
    lines+=['',f'Próg 1% oraz limit spełnione w {passed} z {done} ukończonych klas. Zaplanowano sześć klas.',
            '', 'Odniesienie lokalne wykorzystuje tę samą sekwencję dostaw. Tam, gdzie granica wystarcza do wykazania poprawy o co najmniej 1%, podaję dolną granicę kosztu optymalnego trasowania dla zamówień i sztuk wybranych przez port FDGA-Soft. W pozostałych parach podaję wynik z trasowaniem CVRP. [Metoda i ograniczenia](README.md).']
    (root/'WYNIKI.md').write_text('\n'.join(lines+more+sensitivity)+'\n',encoding='utf8')
    with (root/'pairs.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow('class seed sha256 bounded comparison route_cost_ref cost_f1 items_ref items_f1 orders_ref orders_f1 seconds_ref seconds_f1 peak_ref peak_f1 max_age_ref max_age_f1'.split())
        writer.writerows(raw)
    print('\n'.join(lines))
if __name__=='__main__':report('--check' in sys.argv)

