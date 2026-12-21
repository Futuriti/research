"""Adapted from Grosz/Schnaars (MIT, LICENSE-GS). Matrix instead of callbacks."""
from ortools.constraint_solver import pywrapcp as cp, routing_enums_pb2
from itertools import permutations
from verify import distance

def optimize(ids,items,volumes,top):
    points=[(0,0)]
    demand=[0]
    for j in ids:
        _,a,y,x,z=items[j].tolist()
        points.append((y,x))
        demand.append(int(volumes[a]))
    dist=[[distance(*u,*v,top) for v in points] for u in points]
    if len(ids)<=5 and sum(demand)<=1000:
        def cost(p):
            return sum(dist[a][b] for a,b in zip((0,)+p,p+(0,)))
        path=min(permutations(range(1,len(points))),key=cost)
        return [[ids[i-1] for i in path]]
    options=cp.DefaultRoutingSearchParameters()
    options.first_solution_strategy=routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    options.time_limit.seconds=10
    for vehicles in range(max(1,(sum(demand)+999)//1000),len(points)):
        manager=cp.RoutingIndexManager(len(points),vehicles,0)
        model=cp.RoutingModel(manager)
        model.SetArcCostEvaluatorOfAllVehicles(model.RegisterTransitMatrix(dist))
        model.AddDimension(model.RegisterUnaryTransitVector(demand),0,1000,True,'Capacity')
        result=model.SolveWithParameters(options)
        if result is None:continue
        routes=[]
        for vehicle in range(vehicles):
            idx=model.Start(vehicle)
            route=[]
            while not model.IsEnd(idx):
                idx=result.Value(model.NextVar(idx))
                if not model.IsEnd(idx):route.append(ids[manager.IndexToNode(idx)-1])
            if route:routes.append(route)
        return routes
    raise RuntimeError("no CVRP solution")

