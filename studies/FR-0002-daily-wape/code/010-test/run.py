"""Jeden wariant główny. Proces prognozowania nie odczytuje etykiet."""
from fit import *
from holdout import predictors,check_lock,evaluate
from hashlib import sha256
import sys
folder=Path('010-test')
def forecast(job):
    if (folder/'locked.json').exists():
        raise FileExistsError('Istnieje zamrożony zestaw prognoz.')
    plan=json.loads((folder/'plan.json').read_text())
    known=predictors()
    if job==0:
        np.save(folder/'weekly',Y[:,-7:].astype('d'))
        np.save(folder/'four',Y[:,-28:].reshape(len(Y),4,7).mean(1,dtype='d'))
    for tag in ('strict','primary'):
        out=np.zeros((len(Y),7))
        for spec in plan[tag]:
            if spec['job']!=job:
                continue
            model=train(90,**spec['model'])
            k=known if tag=='primary' else {'holiday_flag':known['holiday_flag']}
            out+=spec['factor']*predict(model,90,spec['model']['mode'],k)
            print(tag,spec['model'],time.perf_counter()-start,flush=True)
        assert np.isfinite(out).all() and (out>=0).all()
        if tag=='strict':
            if job==0:
                np.save(folder/'strict',out)
        else:
            np.save(f'data/primary{job}',out)
    save(folder/f'resources{job}.json',{})

def freeze():
    if (folder/'locked.json').exists():
        raise FileExistsError('Istnieje zamrożony zestaw prognoz.')
    plan=json.loads((folder/'plan.json').read_text())
    primary=np.load('data/primary0.npy')+np.load('data/primary1.npy')
    if plan['round']:
        primary=np.where(discrete(90)[:,None],primary.round(1),primary)
    np.save(folder/'primary',primary)
    files=[*folder.glob('*.npy'),*Path('.').glob('*.py'),folder/'run.py',folder/'plan.json']
    lock={str(p):sha256(p.read_bytes()).hexdigest() for p in files}
    (folder/'locked.json').write_text(json.dumps(lock,indent=2))
    check_lock(folder)
if __name__=='__main__':
    if sys.argv[1]=='forecast':
        forecast(int(sys.argv[2]))
    elif sys.argv[1]=='freeze':
        freeze()
    elif sys.argv[1]=='score':
        evaluate(folder)
    else:
        raise ValueError('forecast 0 | forecast 1 | freeze | score')
