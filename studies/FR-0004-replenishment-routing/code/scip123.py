"""SCIP cutoff test for instance 123. Run from the study directory."""

import argparse
import csv
import json
import math
import os
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS",
             "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE / "local"), str(ROOT)]
sys.dont_write_bytecode = True

import pyscipopt
from pyscipopt import Model as ScipModel, quicksum

from bath import parse
from model import Model, plan, solve
from routing import route
from verify import verify



import zipfile
from recheck import essential
import model
def check(seconds=360.0):
    instance='123'
    logs=ROOT/'tmp'
    logs.mkdir(exist_ok=True)
    reference=json.loads((ROOT/'results'/'recheck-123.json').read_text())
    with zipfile.ZipFile(ROOT/'data'/'SRRP-instances.zip') as archive:
        data=parse(archive.read(reference['name']))
    cost=verify(data,reference)
    ids=[i for i,r in enumerate(data['items']) if sum(r['demand'])>r['stock']]
    cutoff=cost-2
    metadata={}
    def scip_solve(linear, time_limit):
        scip = ScipModel(instance)
        scip.setParam("parallel/minnthreads", 1)
        scip.setParam("parallel/maxnthreads", 1)
        scip.setParam("lp/threads", 1)
        scip.setParam("limits/time", time_limit)
        scip.setParam("limits/gap", 0.0)
        scip.setParam("limits/absgap", 0.0)
        scip.setParam("randomization/randomseedshift", 0)
        scip.setLogfile(str(logs / f"{instance}.log"))
        scip.hideOutput()
        variables = [
            scip.addVar(name=f"x{index}", vtype="B" if binary else "C", lb=0, ub=1)
            for index, binary in enumerate(linear.integer)
        ]
        rows = [[] for _ in linear.lb]
        for row, col, coefficient in linear.rows:
            rows[row].append(coefficient * variables[col])
        for index, (terms, low, high) in enumerate(zip(rows, linear.lb, linear.ub)):
            expression = quicksum(terms)
            if low == high:
                scip.addCons(expression == low, name=f"r{index}")
            else:
                if math.isfinite(low):
                    scip.addCons(expression >= low, name=f"r{index}l")
                if math.isfinite(high):
                    scip.addCons(expression <= high, name=f"r{index}u")

        objective = quicksum(c * var for c, var in zip(linear.cost, variables) if c)
        scip.addCons(objective <= cutoff, name="strictly_better")
        scip.setObjective(objective, "minimize")
        scip.optimize()
        status = scip.getStatus()
        best = scip.getBestSol()
        bound = scip.getDualbound()
        metadata.update(
            scip_status=status,
            scip_seconds=round(scip.getSolvingTime(), 4),
            scip_nodes=scip.getNNodes(),
            scip_version=f"{scip.getMajorVersion()}.{scip.getMinorVersion()}.{scip.getTechVersion()}",
            pyscipopt_version=pyscipopt.__version__,
            scip_bound=None if scip.isInfinity(abs(bound)) else bound,
        )
        return SimpleNamespace(
            status={"optimal": 0, "infeasible": 2}.get(status, 1),
            x=None if best is None else [scip.getSolVal(best, var) for var in variables],
            fun=None if best is None else scip.getSolObjVal(best),
            message=status,
        )

    with patch.object(Model, "solve", scip_solve), patch.object(model,"arcs",essential):
        result = solve(dict(data,items=[data["items"][i] for i in ids]), "joint", seconds)
    found = None
    if "sets" in result:
        proposal = plan(data, [route(data, [ids[i] for i in items]) for items in result["sets"]])
        found = verify(data, proposal)
        if found > cutoff or found > result["objective"]:
            raise ValueError(f"{instance} has an inconsistent SCIP plan")
        (logs / f"{instance}.json").write_text(json.dumps(proposal, indent=2) + "\n")
    return dict(instance=instance, reference_ticks=cost, cutoff_ticks=cutoff,
                better_plan_ticks=found, seconds_limit=seconds, total_seconds=result["elapsed"],
                variables=result["variables"], **metadata)



if __name__=='__main__':
    r=check()
    print(r)
    (ROOT/'tmp'/'scip-123.json').write_text(json.dumps(r,indent=2))
