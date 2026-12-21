using static System.Math;
sealed partial class Engine {
    readonly int passes;
    void LoadRoutes(Batch b){
        provisional=new List<List<int>>[zones];loads=new List<int>[zones];
        for(int z=0;z<zones;z++){provisional[z]=new();loads[z]=new();}
        foreach(var r in b.Routes){
            int z=items[r[0]].Zone;provisional[z].Add(r);loads[z].Add(r.Sum(Vol));
        }
    }
    void SaveRoutes(Batch b){
        b.Routes.Clear();
        foreach(var group in provisional)foreach(var r in group)if(r.Count>0)b.Routes.Add(r);
    }
    int Quote(Job o,Span<Put> plan,bool keep=false){
        int sum=0;
        for(int p=0;p<o.Articles.Length;p++){
            Put best=new(-1,-1,-1,0,9999);
            foreach(int j in available[o.Articles[p]]){
                if(o.Repeat){
                    bool used=false;for(int q=0;q<p;q++)if(plan[q].Item==j)used=true;
                    if(used)continue;
                }
                var opt=Position(j);
                if(opt.Cost<best.Cost)best=opt;
            }
            plan[p]=best;Apply(best);sum+=best.Cost;
        }
        if(!keep)for(int p=o.Articles.Length-1;p>=0;p--)Undo(plan[p]);
        return sum;
    }
    void Exchange(List<Batch> batches){
        var byId=jobs.ToDictionary(o=>o.Id);
        Span<Put> plan=stackalloc Put[6], removed=stackalloc Put[6];
        for(int pass=0;pass<passes;pass++){
            foreach(var b in batches){
                LoadRoutes(b);
                var held=b.Routes.SelectMany(r=>r).GroupBy(j=>items[j].Sku)
                    .ToDictionary(g=>g.Key,g=>new Stack<int>(g));
                var assigned=b.Orders.ToDictionary(id=>id,id=>byId[id].Articles.Select(a=>held[a].Pop()).ToArray());
                var candidates=new List<(double,Job)>[7];
                for(int k=1;k<=6;k++)candidates[k]=new();
                var poolJobs=pool>0?reserves[b].ToArray():jobs;
                foreach(var o in poolJobs)if(!o.Done){
                    int q=Quote(o,plan);
                    candidates[o.Slots.Length].Add((q*o.Weight,o));
                }
                foreach(var list in candidates.Skip(1))list.Sort((a,b)=>a.Item1.CompareTo(b.Item1));
                for(int t=0;t<b.Orders.Count;t++){
                    int id=b.Orders[t];Job old=byId[id];
                    int k=old.Slots.Length;
                    int saved=0;
                    for(int e=0;e<k;e++){
                        int j=assigned[id][e],z=items[j].Zone;
                        int index=provisional[z].FindIndex(r=>r.Contains(j));
                        var route=provisional[z][index];int p=route.IndexOf(j);
                        int a=At(route,p-1),c=At(route,p+1);
                        saved+=Len(a,j)+Len(j,c)-Len(a,c);
                        removed[e]=new(j,z,index,p,0);Undo(removed[e]);available[items[j].Sku].Add(j);
                    }
                    double best=saved*old.Weight;
                    Job chosen=null;
                    if(best>0){
                        int q=Quote(old,plan);
                        if(q<saved){chosen=old;best=q*old.Weight;}
                        int count=0;
                        foreach(var (_,o) in candidates[k]){
                            if(o.Done)continue;
                            if(++count>12 || best==0)break;
                            double v=Quote(o,plan)*o.Weight;
                            if(v<best){chosen=o;best=v;}
                        }
                    }
                    if(chosen==null){
                        for(int e=k-1;e>=0;e--){
                            Apply(removed[e]);int j=removed[e].Item;available[items[j].Sku].Remove(j);
                        }
                    }else{
                        Quote(chosen,plan,true);
                        for(int e=0;e<k;e++){int j=plan[e].Item;available[items[j].Sku].Remove(j);}
                        old.Done=false;chosen.Done=true;b.Orders[t]=chosen.Id;
                    }
                }
                SaveRoutes(b);
            }
        }
    }
}
