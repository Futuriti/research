"""Arrival and policy sensitivity experiment. Run in a writable copy of code/.
The v10 source is read-only. Build a disposable variant with an exogenous
reveal count, plus a separate switch to stop Skip at the first whole order
meeting the quota. Adapt the validator's reveal rule, not its cost model.
"""
from pathlib import Path
import argparse, csv, hashlib, subprocess
from chain import write_chain
import verify

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
group = parser.add_mutually_exclusive_group()
group.add_argument("--endogenous", action="store_true")
group.add_argument("--quota", action="store_true")
parser.add_argument("--exchange", action="store_true", help="Run both stopped exchange policies only")
parser.add_argument("--fill", action="store_true", help="Test full batches under quota-matched arrivals")
parser.add_argument("--class-name", choices=("medium","medium-longbatch"))
parser.add_argument("--wide", action="store_true", help="M250 only, quota inflow and 120 insertion candidates")
parser.add_argument("--seeds", nargs="+", type=int, choices=range(20261219,20261224))
args = parser.parse_args()
if args.wide:
    if args.fill or args.exchange or args.endogenous or args.class_name:
        parser.error("--wide is a separate M250 experiment")
    args.quota = True
    args.class_name = "medium-longbatch"
if args.seeds and not args.wide:
    parser.error("--seeds requires --wide")
if args.fill and (not args.quota or args.exchange):
    parser.error("Use --fill with --quota only")
ENDOGENOUS = args.endogenous
SCENARIO = "endogenous" if ENDOGENOUS else "quota" if args.quota else "fixed"
LABEL = SCENARIO + ("_wide" if args.wide else "_exchange" if args.exchange else "_fill" if args.fill else "")
WORK = Path("tmp") / (LABEL + ("_"+args.class_name if args.class_name else ""))
if args.wide:
    WORK = Path("tmp") / (LABEL + (f"_{args.seeds[0]}" if args.seeds else ""))
RATE, PHASES = (2500 if args.quota else 2700), 101
ARMS = {
    "fill": "skipv0",
    "stop": "stopskipv0",
    "no_reassign": "edge24x1v0@192",
    "f1": "edge24x1v0r-2@192",
}
if args.wide:
    ARMS = {"wide": "edge120x1v0r-2@192"}
elif args.fill:
    ARMS = {"fill": "skipv0"}
elif args.exchange:
    ARMS = {"exchange": "stopskipx1v0@192", "exchange_r": "stopskipx1v0r-2@192"}
elif args.quota:
    ARMS = {k:v for k,v in ARMS.items() if k in ("stop","f1")}
elif ENDOGENOUS:
    ARMS = {k:v for k,v in ARMS.items() if k in ("stop","no_reassign")}

def sub(text, source, replacement):
    if text.count(source) != 1:
        raise ValueError(f"Unexpected source: {source}")
    return text.replace(source, replacement)

def build():
    src = ROOT/"013-multi/v10"
    dest = WORK/"src"
    dest.mkdir(exist_ok=True, parents=True)
    for path in [*src.glob("*.cs"),src/"F1.csproj"]:
        s=path.read_text(encoding="utf-8-sig")
        if path.name=="Program.cs" and not ENDOGENOUS:
            s=sub(s,"count=batches.Sum(b=>b.Routes.Sum(p=>p.Count));",f"count={RATE};")
            if args.fill:
                s=sub(s,"var batches=engine.Solve();", """var batches=engine.Solve();
            if(batches==null) break;""")
        if path.name=="Engine.cs":
            if args.fill:
                # This copy runs only full batches. Discard a partial phase if
                # too few released orders remain to form its next required batch.
                s=sub(s,"while(total<target){", """while(total<target){
                int left=jobs.Length-result.Count*cap;
                if(left<cap){
                    Console.Error.WriteLine($"{result.Count} {left} {total} {cap}");
                    return null!;
                }""")
            s=sub(s,"trimSurplus=mode.StartsWith", 'stopAtQuota=mode.StartsWith("stop"); if(stopAtQuota) mode=mode[4..]; trimSurplus=mode.StartsWith')
            s=sub(s,"readonly bool raw,trimSurplus;", "readonly bool raw,trimSurplus,stopAtQuota;")
            s=sub(s,"!insert && width==0 || total<target","!stopAtQuota && !insert && width==0 || total<target")
        (dest/path.name).write_text(s,encoding="utf-8")
    subprocess.run(["dotnet","build",str(dest),"-c","Release","-m:1","-o",str(WORK/"bin"),"-p:NuGetAudit=false","-v:q"],check=True)
    if ENDOGENOUS:
        return verify.verify
    text=(ROOT/"verify.py").read_text(encoding="utf-8-sig")
    text=sub(text,"chain_end += phase_items[-1]",f"chain_end += {RATE}")
    import importlib.util
    path=WORK/"fixed_verify.py"
    path.write_text(text,encoding="utf-8")
    spec=importlib.util.spec_from_file_location("fixed_verify",path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.verify

def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def run():
    verify_fixed=build()
    with (WORK/(LABEL+".csv")).open("w",newline="",encoding="utf-8") as f:
        out=csv.writer(f)
        audit = " full_batches_next remaining_orders_next picked_next capacity" if args.fill else ""
        out.writerow(("class seed sha256 arm phases arrivals_per_step cost items orders open mean_age max_age first_cost seconds"+audit).split())
        for name in ("medium","medium-longbatch"):
            if args.class_name and name != args.class_name:
                continue
            for seed in args.seeds or range(20261219,20261224):
                path=Path(f"data/m-{name}-{seed}.bin")
                if not path.exists():
                    path=WORK/path.name
                    with path.open("wb") as target:
                        write_chain(target,name,seed)
                sha=digest(path)
                released=set()
                for arm,mode in ARMS.items():
                    routes=WORK/f"{name}-{seed}-{arm}.jsonl"
                    proc=subprocess.run(["dotnet",str(WORK/"bin/F1.dll"),str(path),str(routes),mode,str(PHASES)],check=True,text=True,capture_output=True)
                    v=verify_fixed(path,routes)
                    phases=len(v["phase_costs"])
                    assert v["feasible"] and phases==len(proc.stdout.splitlines())
                    detail=[""]*4 if args.fill else []
                    if args.fill and phases<PHASES:
                        batches,left,count,capacity=map(int,proc.stderr.split())
                        assert 0<=left<capacity and 0<=count<2500
                        offsets=verify.read_instance(path)[4]
                        revealed=int(offsets[5000])+RATE*phases
                        eligible=int(offsets.searchsorted(revealed,side="right"))-1
                        assert eligible-v["total_orders"]==batches*capacity+left
                        detail=[batches,left,count,capacity]
                    else:
                        assert phases==PHASES
                    assert arm=="fill" or max(v["phase_items"])<=2505
                    released.add(v["total_orders"]+v["open_orders"])
                    assert ENDOGENOUS or len(released)==1
                    seconds=float(proc.stdout.splitlines()[-1].split()[3])
                    out.writerow([name,seed,sha,arm,phases,"" if ENDOGENOUS else RATE,v["total_cost"],v["total_items"],v["total_orders"],v["open_orders"],v["open_order_age_mean"],v["open_order_age_max"],v["phase_costs"][0],seconds,*detail])
                    f.flush()
                    print(name,seed,arm,v["total_cost"],seconds,flush=True)
if __name__=="__main__":
    run()
