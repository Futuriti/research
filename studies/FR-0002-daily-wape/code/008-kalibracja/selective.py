from common import *
r={}
for a in (76,83):
    p=sum(np.load(f'{mode}/p{a}.npy')*.34 for mode in ('006-profil','007-rynek','004-rabat'))
    mask=discrete(a)
    out=np.where(mask[:,None],p.round(1),p)
    r[a]=score(out,Y[:,a:a+7],S[:,a:a+7])
    print(a,mask.sum(),r[a]['wape'])
save(Path(__file__).with_name('selective.json'),r)
