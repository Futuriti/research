"""Recover an exact tour from the selected visits."""
from pathlib import Path
import sys,json,hashlib,zipfile,csv,time
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify import verify
from bath import parse
from routing import network
from model import plan

def prepare(d):
    layers,end=network(d,range(len(d['items'])))
    return [(frozenset(i for a in layer for i in a[3]),layer) for layer in layers],end

def route(d,graph,ids):
    if not ids:return []
    selected=set(ids)
    if len(selected)!=len(ids):raise ValueError(ids)
    layers,end=graph
    dist=[100000]*(end+1);pred=[None]*(end+1)
    dist[0]=0
    for keys,layer in layers:
        required=keys & selected
        for arc in layer:
            u,v,w,hits,e,count=arc
            if required and not required.issubset(hits):continue
            val=dist[u]+w
            if val<dist[v]:
                dist[v]=val;pred[v]=arc
    v=end
    adj=defaultdict(list)
    k=0
    while v:
        v,_,_,_,(a,b),c=pred[v]
        for j in range(c):
            adj[a].append((b,k));adj[b].append((a,k));k+=1
    stack=[(d['depot_x'],0)]
    todo=defaultdict(list)
    for i in ids:
        r=d['items'][i];todo[r['x'],r['y']].append(i)
    order=[];used=set()
    while stack:
        at=stack[-1]
        if adj[at]:
            pt,j=adj[at].pop()
            if j not in used:used.add(j);stack.append(pt)
        else:
            order.extend(todo.pop(stack.pop(),[]))
    if todo or k!=len(used) or plan(d,[order])['cost']!=dist[end]:
        raise ArithmeticError(ids)
    return order


