"""Additional diagnostics, always separate from the locked primary experiment."""
from trees import *
import hashlib

def target(a):
    if a<90:
        return Y[:,a:a+7], S[:,a:a+7]
    d=panel(['sale_amount','stock_hour6_22_cnt'])
    return d['sale_amount'],d['stock_hour6_22_cnt']

def checked(a):
    y,s=target(a)
    def metric(p):
        assert p.shape==(50000,7) and np.isfinite(p).all()
        r=score(p,y,s)
        z=[100*np.sum(np.abs(p[s[:,k]==0,k]-y[s[:,k]==0,k]),dtype='d')/
             np.sum(y[s[:,k]==0,k],dtype='d') for k in range(7)]
        assert abs(np.mean(z)-r['wape'])<1e-8
        return r
    rows={}
    if a<90:
        A,B,C,L=[np.load(f'{p}/p{a}.npy') for p in ['004-rabat','006-profil','007-rynek','005-historia']]
        for k,p in [('A',A),('B',B),('C',C),('BC',(B+C)/2),('AC',(A+C)/2),
                    ('AB',(A+B)/2),('ABC',(A+B+C)/3)]:
            rows[k]=metric(p)
        linear=.34*B+.34*C+.34*A
        scaled=np.mean([B,C,A],axis=0)*1.02
        rows['allgrid']=metric(scaled.round(1))
        rows['scaled']=metric(scaled)
        full=np.where(discrete(a)[:,None],linear.round(1),linear)
        ref=json.loads(Path('008-kalibracja/selective.json').read_text())[str(a)]
    else:
        L=np.load('010-test/strict.npy')
        full=np.load('010-test/primary.npy')
        ref=json.loads(Path('010-test/result.json').read_text())['primary']
    rows['full']=metric(full)
    assert abs(rows['full']['wape']-ref['wape'])<1e-8
    rows['control']=metric(L)
    inv=folder/f'{a}_3_inv.npy'
    if inv.exists():
        rows['inv']=metric(np.load(inv))
    for variant in ['d','w','dw']:
        names=[folder/f'{a}_{j}_{variant}.npy' for j in range(3)]
        if all(x.exists() for x in names):
            A,B,C=map(np.load,names)
            z=.34*A+(.34*B+.34*C) if a==90 else .34*B+.34*C+.34*A
            pred=np.where(discrete(a)[:,None],z.round(1),z)
            rows[variant]=metric(pred)
    return rows

def invariance():
    rng=np.random.default_rng(42)
    a=76
    i=np.arange(0,len(Y),19)
    h=rng.integers(0,7,len(i))
    known={k:get(k)[:,a:a+7].copy() for k in ('holiday_flag','activity_flag','discount','precpt','avg_temperature','avg_humidity','avg_wind_level')}
    for j in range(3):
        base,scale=features(a,i,h,modes[j])
        for variant in ['d','w','dw']:
            perturbed={k:v.copy() for k,v in known.items()}
            if 'd' in variant:
                perturbed['discount']=rng.random((len(Y),7),dtype='f')
            if 'w' in variant:
                for k in ('precpt','avg_temperature','avg_humidity','avg_wind_level'):
                    perturbed[k]=rng.random((len(Y),7),dtype='f')
            alt,m=features(a,i,h,modes[j],perturbed)
            ix=cols(j,variant)
            assert np.array_equal(scale,m)
            assert np.array_equal(base[:,ix],alt[:,ix]),(j,variant)
            assert not np.array_equal(base,alt)
    print('All nine column masks invariant to changes in the omitted inputs.')

if __name__=='__main__':
    check_lock(Path('010-test'))
    out={a:checked(a) for a in origins}
    for a,r in out.items():
        print(a,{k:round(v['wape'],5) for k,v in r.items()})
    if '--partial' not in sys.argv:
        assert all({'control','inv','full','d','w','dw'}<=set(r) for r in out.values())
        invariance()
        out['digests']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.glob('*.npy'))}
        assert len(out['digests'])==30
        save(folder/'scores.json',out)
    else:
        (folder/'partial.json').write_text(json.dumps(out,indent=2))
