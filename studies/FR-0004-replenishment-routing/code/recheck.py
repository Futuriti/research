"""One-off verification of the remaining sparse instance. Run from the study directory."""
from pathlib import Path
import sys,zipfile,json,hashlib
from unittest.mock import patch
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here if (here/'model.py').exists() else here.parents[1]))
import model
from bath import parse,arcs
from routing import route
from verify import verify
def essential(item):
    choices=list(arcs(item))
    end=len(item['demand'])+1
    terminal={k for k,t,q in choices if t==end}
    for k,t,q in choices:
        if t==end or (k not in terminal and q>0):yield k,t,q
def main():
    name='Large instances/25 items per cycle, 20-40 demand/450-15_inst0004.txt'
    z=Path('data/SRRP-instances.zip')
    assert hashlib.sha256(z.read_bytes()).hexdigest()=='f23891bb98cb7baa1e51314995e74907f459503d895a0f5541668d9855c3c9be'
    with zipfile.ZipFile(z) as f:d=parse(f.read(name))
    ids=[i for i,r in enumerate(d['items']) if sum(r['demand'])>r['stock']]
    with patch.object(model,'arcs',essential):
        result=model.solve(dict(d,items=[d['items'][i] for i in ids]),'joint',900)
    if 'sets' in result:
        p=model.plan(d,[route(d,[ids[i] for i in g]) for g in result.pop('sets')])
        if verify(d,p)>result['objective']:raise ValueError(name)
        result.update(p)
    result.update(name=name,limit_seconds=900,active=len(ids))
    file=Path(sys.argv[1]) if len(sys.argv)>1 else Path('recheck-123.json')
    file.write_text(json.dumps(result,indent=2))
    print({k:v for k,v in result.items() if k!='routes'})
if __name__=='__main__':main()
