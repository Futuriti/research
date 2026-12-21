"""Generate the manuscript tables from paired measurements. No solver runs."""
import csv
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1] / "results"
sys.path.insert(0, str(ROOT))
from contrasts import singles, streams, effect

NAMES = {"medium":"M", "medium-longbatch":"M250", "medium-fewzones":"M10",
         "medium-fewerzones":"M3", "large":"L", "large-longbatch":"L250",
         "large-fewzones":"L10", "large-fewerzones":"L3"}

def data(name):
    with (ROOT / (name+".csv")).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))

def avg(group, field):
    return mean(float(row[field]) for row in group)

def ci(row, field, digits=2):
    return " ".join((f"{float(row[field]):.{digits}f}",
           f"[{float(row[field+'_ci95_low']):.{digits}f}, {float(row[field+'_ci95_high']):.{digits}f}]"))

def table(folder, name, headers, rows, size="small"):
    n = len(headers)
    def line(values):
        assert len(values)==n
        return " & ".join(map(str,values)) + r"\\"
    out = ["{\\"+size+r"\centering\setlength{\tabcolsep}{2.4pt}",
           r"\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}l"+"r"*(n-1)+"@{}}",
           r"\toprule",line(headers),r"\midrule"]
    for row in rows:
        if isinstance(row,str):
            if len(out)>5:
                out.append(r"\midrule")
            out.append(r"\multicolumn{"+str(n)+r"}{@{}l}{\textit{"+row+r"}}\\")
        else:
            out.append(line(row))
    out += [r"\bottomrule",r"\end{tabular*}\par}"]
    (folder/(name+".tex")).write_text("\n".join(out)+"\n", encoding="utf-8")

def main_tables(folder):
    scores=data("estimates")
    rescore=data("rescore")
    times=data("benchmarks")
    totals, intervals, gs, speed, age, symmetry = [],[],[],[],[],[]
    for s in ("single","multi"):
        label="Single phase" if s=="single" else "101 phases"
        for block in (totals,intervals,speed):
            block.append(label)
        original=data(s)
        for e in [x for x in scores if x["scenario"]==s]:
            name=e["class"]
            code=NAMES[name]
            b=[r for r in rescore if r["class"]==name and r["scenario"]==s]
            t=[r for r in original if r["class"]==name]
            assert len(b)==len(t)==5
            v=lambda key:float(e[key])
            c,f,p=map(v,["mean_cost_ref","mean_cost_f1","gs_mean_cost"])
            assert c==avg(b,"reference") and f==avg(b,"candidate")
            count=sum(100*int(r["candidate"])<=99*int(r["lower"]) for r in b)
            totals.append([code,f"{p:,.1f}",f"{c:,.1f}",f"{f:,.1f}",f"{100*(1-f/p):.2f}",
                           f"{avg(b,'lower'):,.1f}",f"{count}/5"])
            intervals.append([code,ci(e,"cost_reduction_pct"),
                              ci(e,"pooled_cost_per_item_reduction_pct"),ci(e,"pooled_cost_per_order_reduction_pct")])
            limit=next(float(r["limit_seconds"]) for r in times if r["class"]==name and r["scenario"]==s)
            speed.append([code,f"{avg(t,'seconds_ref'):,.2f}",f"{avg(t,'seconds_f1'):,.2f}",f"{limit:,.1f}",
                          f"{v('pooled_cost_per_item_ref'):.3f} / {v('pooled_cost_per_item_f1'):.3f}",
                          f"{v('pooled_cost_per_order_ref'):.3f} / {v('pooled_cost_per_order_f1'):.3f}"])
            if s=="multi":
                rates=[code]
                for k in ("item","order"):
                    rates.extend([f"{v('gs_mean_run_cost_per_'+k):.2f}",f"{v('mean_run_cost_per_'+k+'_f1'):.3f}",
                                  f"{v('gs_cost_per_'+k+'_advantage_pct'):.2f}"])
                gs.append(rates)
                age.append([code,f"{v('mean_orders_ref'):,.1f}",f"{v('mean_orders_f1'):,.1f}",
                            f"{v('orders_reduction_pct'):.2f}",ci(e,"final_age_change_f1_minus_ref",3),
                            f"{max(int(x['max_age_ref']) for x in t)} / {max(int(x['max_age_f1']) for x in t)}"])
                sr,sf=avg(b,"symmetric_ref"),avg(b,"symmetric_f1")
                symmetry.append([code,f"{sr:,.1f}",f"{sf:,.1f}",f"{100*(1-sf/sr):.4f}",f"{100*(1-f/c):.4f}"])
    table(folder,"totals",["ID","GS","Control","F1",r"vs. GS (\%)","Bound","Cert."],totals,"footnotesize")
    table(folder,"intervals",["ID","Total","Per picked unit","Per completed order"],intervals,"footnotesize")
    table(folder,"published",["ID","GS/unit","F1/unit",r"Gain (\%)","GS/order","F1/order",r"Gain (\%)"],gs)
    table(folder,"timing",["ID","Ctrl. s","F1 s","Limit s","Distance/unit","Distance/order"],speed,"footnotesize")
    table(folder,"age",["ID","Ctrl. orders","F1 orders",r"Drop (\%)","Change in mean age","Max age"],age,"footnotesize")
    table(folder,"symmetric",["ID","Sym. control","Sym. F1",r"Sym. (\%)",r"Original (\%)"],symmetry)

def rate(g, denom="items"):
    return avg(g, "cost") / avg(g, denom)


def reduction(a, b):
    return 100 * (1 - rate(b) / rate(a))


def interval(x, y):
    return f"$[{x:.3f}, {y:.3f}]$"


def trim_tables(folder):
    groups = singles()
    classes = ("M", "M250", "M10", "M3")
    variants = [("Fill, CVRP","skip_fill_cvrp"), ("Stop, CVRP","skip_stop_cvrp"),
                ("Stop, route","skip_stop_f1_route"), ("Stop, repack","skip_stop_f1_repack"),
                ("Stop, exchange (SX)","skip_stop_f1_exchange_repack"),
                ("F1, neither","f1_no_exchange_no_repack"),
                ("F1, no exchange","f1_no_exchange"), ("F1","f1_original")]
    costs, rates, paired = [], [], []
    for n in (5, 12):
        label = "Benchmark inputs ($n=5$)" if n == 5 else "Separate seeds ($n=12$)"
        rates.append(label)
        paired.append(label)
        for cls in classes:
            g = groups[cls,n]
            fill, stop, route, repack, exchange, neither, no_ex, policy = [g[v] for _, v in variants]
            rates.append([cls, *[f"{rate(z):.3f}" for z in (fill,stop,repack,exchange,policy)],
                          f"{reduction(repack,exchange):.2f}", f"{reduction(no_ex,policy):.2f}"])
            delta, lo, hi, low, high, wins = effect(exchange, policy)
            paired.append([cls,f"{reduction(stop,exchange):.2f}",f"{reduction(stop,policy):.2f}",
                           f"{delta:.2f}",interval(lo,hi),interval(low,high),f"{wins}/{n}"])
    for label, variant in variants:
        costs.append([label] + [f"{avg(groups[c,n][variant],'cost'):,.1f}" for n in (5,12) for c in classes])
    table(folder,"ablation",["Variant", *classes, *[c+"*" for c in classes]],costs,"scriptsize")
    table(folder,"trimrates",["ID","Fill","Stop","Repack","SX","F1",r"$\Delta_{\rm exch}$ Stop",r"$\Delta_{\rm exch}$ F1"],rates,"footnotesize")
    table(folder,"singlepaired",["ID","SX / Stop","F1 / Stop","F1 / SX","Pointwise","Adjusted","Wins"],paired,"footnotesize")


def arrival_tables(folder):
    groups = streams()
    fixed, contrasts, levels = [], [], []
    arms = [("fill","Fill"), ("stop","Stop"), ("exchange","SX"),
            ("exchange_r","SXR"), ("no_reassign","F1 without R"), ("f1","F1")]
    for cls in ("M","M250"):
        for scenario,label in [("endogenous","Picks"),("quota","2,500"),("fixed","2,700")]:
            g = groups[cls,scenario]
            stop, x, xr, policy = [g[k] for k in ("stop","exchange","exchange_r","f1")]
            if scenario != "endogenous":
                fixed.append(f"{cls}, {label} incoming units per replenishment")
                for arm, name in arms:
                    if arm not in g:
                        continue
                    a = g[arm]
                    fixed.append([name, f"{rate(a):.3f}",f"{rate(a,'orders'):.3f}",
                                  f"{avg(a,'orders'):,.1f}", f"{avg(a,'open'):,.1f}", f"{avg(a,'mean_age'):.3f}"])
            delta, lo, hi, low, high, wins = effect(xr, policy)
            contrasts.append([cls,label,f"{reduction(stop,policy):.2f}",f"{reduction(x,policy):.2f}",
                              f"{delta:.2f}",interval(lo,hi),interval(low,high),f"{wins}/5"])
            levels.append([cls,label,*[f"{rate(z):.3f}" for z in (stop,x,xr,policy)],
                           f"{reduction(stop,x):.2f}", f"{reduction(x,xr):.2f}"])
    table(folder,"arrivals",["Policy","Per unit","Per order","Done","Open","Age"],fixed,"footnotesize")
    table(folder,"streamrates",["ID","Inflow","Stop","SX","SXR","F1",r"$\Delta_{\rm exch}$",r"$\Delta_{\rm realloc}$"],levels,"footnotesize")
    table(folder,"streampaired",["ID","Inflow","vs. Stop","vs. SX","vs. SXR","Pointwise","Adjusted","Wins"],contrasts,"footnotesize")


def fleet_table(folder):
    results=data("fleet")
    assert len(results)==25
    verify={(r["scenario"],r["class"],r["id"]):r for r in data("rescore")}
    rows=[]
    for label in ("single","multi"):
        for cls in ("medium-fewerzones","large-fewzones","large-fewerzones"):
            part=[r for r in results if r["class"]==cls and r["scenario"]==label]
            if not part: continue
            assert len(part)==5
            for r in part:
                v=verify[label,cls,r["id"]]
                assert r["f1"]==v["candidate"] and r["control"]==v["reference"]
                assert int(r["fleet"])<=min(int(r["alternative"]),int(r["control"]))
            f=avg(part,"fleet")
            est,=[r for r in data("estimates") if r["scenario"]==label and r["class"]==cls]
            def gain(unit):
                ratio=avg(part,"f1")/f*float(est[f"mean_{unit}_ref"])/float(est[f"mean_{unit}_f1"])
                return f"{100*(1-ratio):.2f}"
            rows.append([NAMES[cls],label,f"{avg(part,'control'):,.1f}",f"{f:,.1f}",
                         sum(int(r["groups_replaced_more_carts"]) for r in part),
                         f"{100*(1-avg(part,'f1')/f):.2f}",gain("items"),gain("orders")])
    table(folder,"fleet",["ID","Model","CVRP","Combined","More","Total","Per unit","Per order"],rows,"footnotesize")

def write_tables(folder):
    main_tables(folder)
    trim_tables(folder)
    arrival_tables(folder)
    fleet_table(folder)

