"""Aggregate only complete, validated pairs. No parameter tuning."""
from pathlib import Path
import json, statistics as stats, csv
from test_single import limits,work,modes
from verify import verify
import hashlib,sys
paper={'medium':61215.6,'medium-longbatch':53597.6,'medium-fewzones':38881.2,'medium-fewerzones':25474.,
       'large':515961.6,'large-longbatch':425062.8,'large-fewzones':273636.,'large-fewerzones':175394.4}
greedy={'medium':62203.2,'medium-longbatch':56940,'medium-fewzones':41682.4,'medium-fewerzones':28498.4,
        'large':524925.2,'large-longbatch':441973.2,'large-fewzones':293734.,'large-fewerzones':198824.8}
def load(name,i,check):
    stem=f'{name}-1-{i}'
    def get(root):
        return json.loads((Path(root)/(stem+'.json')).read_text())
    r=get('reference'); c=get(work)
    ref_out=Path('reference')/(stem+'.jsonl')
    if name=='large-fewzones':
        dga=get('reference/audit')
        assert dga['sha256']==r['sha256']
        dga['peak_bytes']=r['peak_bytes']
        if not dga['same_raw']:ref_out=Path('reference/audit')/(stem+'.jsonl')
        r=dga
    assert c['sha256']==r['sha256']
    assert [a['algorithm'] for a in c['attempts']]==modes(name)
    assert c['total_cost']==min(a['total_cost'] for a in c['attempts'])
    assert abs(c['seconds']-sum(a['seconds'] for a in c['attempts']))<1e-5
    assert r['feasible'] and c['feasible']
    if check:
        path=Path(f'data/{stem}.bin')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256']
        for info,output in [(r,ref_out)]+[(a,Path(a['output'])) for a in c['attempts']]:
            v=verify(path,output)
            assert all(info[k]==v[k] for k in v)
        assert all(c[k]==v for k,v in min(c['attempts'],key=lambda x:x['total_cost']).items()
                   if k not in ('seconds','peak_bytes'))
    return r,c
def report(check=False):
    data=[]
    lines=['# Test jednofazowy','',
           'Średnie z pięciu instancji na klasę. Im krótsza droga, tym lepiej. Dodatnia oszczędność oznacza poprawę. Kolumna SD dotyczy kosztu nowej metody. Kontrola to port metody autorów z CVRP.',
           '', '| Klasa | Artykuł | Kontrola | F1 | SD | Zysk do artykułu | Zysk do kontroli | Wygrane | Limit spełniony |',
           '|---|---:|---:|---:|---:|---:|---:|---:|---|']
    more=['','## Koszt obliczeń i obsłużone sztuki','',
          '| Klasa | Śr. s kontrola / F1 | Maks. s kontrola / F1 | Limit s | Szczyt MiB kontrola / F1 | Śr. szt. kontrola / F1 | Droga na szt. kontrola / F1 | SD różnicy kosztów |',
          '|---|---:|---:|---:|---:|---:|---:|---:|']
    successes=0
    for name in limits:
        if not all((work/f'{name}-1-{i}.json').exists() for i in range(5)): continue
        pairs=[load(name,i,check) for i in range(5)]
        r,c=zip(*pairs)
        for i,(ref,row) in enumerate(pairs):
            data.append([name,i,ref['sha256'],paper[name],ref['total_cost'],row['total_cost'],ref['total_items'],row['total_items'],
                         ref['seconds'],row['seconds'],ref['peak_bytes'],row['peak_bytes'],row['output']])
        def avg(rows,key):return stats.mean(v[key] for v in rows)
        def mx(rows,key):return max(v[key] for v in rows)
        R=avg(r,'total_cost');C=avg(c,'total_cost');P=paper[name]
        diff=[x['total_cost']-y['total_cost'] for x,y in pairs]
        wins=sum(d>0 for d in diff)
        sd=stats.stdev(x['total_cost'] for x in c)
        ok=max(mx(r,'seconds'),mx(c,'seconds'))<=limits[name]
        successes+=int(ok and C<=.99*min(P,R))
        lines.append(f"| {name} | {P:.1f} | {R:.1f} | {C:.1f} | {sd:.1f} | {100*(1-C/P):.2f}% | {100*(1-C/R):.2f}% | {wins}/5 | {'tak' if ok else 'nie'} |")
        more.append(f"| {name} | {avg(r,'seconds'):.2f} / {avg(c,'seconds'):.2f} | {mx(r,'seconds'):.2f} / {mx(c,'seconds'):.2f} | {limits[name]} | {mx(r,'peak_bytes')/2**20:.1f} / {mx(c,'peak_bytes')/2**20:.1f} | {avg(r,'total_items'):.1f} / {avg(c,'total_items'):.1f} | {R/avg(r,'total_items'):.3f} / {C/avg(c,'total_items'):.3f} | {stats.stdev(diff):.1f} |")
    lines+=['',f'Próg 1% i limity spełnione w {successes} z {len(data)//5} zamkniętych klas. Zaplanowano osiem klas. Wynik lokalny. Identyczność z plikami z artykułu pozostaje niepotwierdzona.']
    more+=['','Dla large-fewzones kontrolą jest DGA z odtworzoną kolejnością sztuk. FDGA uzyskał 273 649,6. Czas DGA obejmuje wybór FDGA, rekonstrukcję kolejności i ponowne trasowanie. Pamięć tej kontroli pochodzi z pierwszego przebiegu FDGA. Różne wersje przyspieszenia kontroli opisano w [instrukcji](README.md).', '', 'W pliku [pairs.csv](pairs.csv) każda para ma własny skrót wejścia. [Reguła wyboru](../test_single.py) była ustalona przed testem.']
    (work/'WYNIKI.md').write_text('\n'.join(lines+more)+'\n',encoding='utf8')
    with (work/'pairs.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('class index sha256 paper reference candidate items_ref items_f1 seconds_ref seconds_f1 peak_ref peak_f1 output'.split())
        w.writerows(data)
    print('\n'.join(lines))
if __name__=='__main__':report('--check' in sys.argv)

