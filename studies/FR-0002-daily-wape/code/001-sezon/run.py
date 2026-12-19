from common import *
r={}
for a in (76,83):
    for weeks in (1,4):
        p=np.mean([Y[:,a-j*7:a-j*7+7] for j in range(1,weeks+1)],0)
        q=r[f'{a}_{weeks}']=score(p,Y[:,a:a+7],S[:,a:a+7])
        print(a,weeks,q)
save(Path(__file__).with_name('result.json'),r)
