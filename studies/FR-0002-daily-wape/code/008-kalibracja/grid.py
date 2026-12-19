from common import *
r={}
for a in (76,83):
    y=Y[:,:a]
    r[f'{a}_off_grid']=float((abs(y*10-np.rint(y*10))>=1e-4).mean())
    print(a,r[f'{a}_off_grid'])
    ps=[np.load(f'{mode}/p{a}.npy') for mode in ('006-profil','007-rynek','004-rabat')]
    p=np.mean(ps,0)*1.02
    for tag,q in [('linear',p),('grid',p.round(1))]:
        r[f'{a}_{tag}']=score(q,Y[:,a:a+7],S[:,a:a+7])
        print(a,tag,r[f'{a}_{tag}']['wape'])
save(Path(__file__).with_name('grid.json'),r)
