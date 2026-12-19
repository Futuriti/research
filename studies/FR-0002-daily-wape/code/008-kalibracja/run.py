"""H7, H9. Wybór w oparciu o train. Zostawiamy dodatkową tabelę różnic tygodni."""
from common import *
r={}
modes=['006-profil','007-rynek','004-rabat']
for a in (76,83):
    ps=[np.load(f'{mode}/p{a}.npy') for mode in modes]
    for name,p in zip(modes+['blend','blend3'],ps+[(ps[0]+ps[1])/2,(ps[0]+ps[1]+ps[2])/3]):
        for coef in (.97,1.,1.02,1.04,1.06,1.08):
            q=score(p*coef,Y[:,a:a+7],S[:,a:a+7])
            r.setdefault(f'{name}_{coef}',[]).append([q['wape'],q['wpe']])
for k,v in r.items():
    print(k,np.round(np.mean(v,0),4),np.round(v,3).tolist())
save(Path(__file__).with_name('result.json'),r)
