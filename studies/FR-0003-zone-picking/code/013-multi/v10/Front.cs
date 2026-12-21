using static System.Math;
sealed partial class Engine {
    readonly int width;
    List<List<int>>[] provisional;
    List<int>[] loads;
    readonly record struct Put(int Item,int Zone,int R,int P,int Cost);
    readonly List<int> shortlist=new();
    Put Position(int j){
        int z=items[j].Zone;
        Put best=new(j,z,-1,0,2*items[j].D);
        var routes=provisional[z];
        for(int i=0;i<routes.Count;i++){
            if(loads[z][i]+Vol(j)>1000)continue;
            var r=routes[i];
            for(int p=0;p<=r.Count;p++){
                int a=At(r,p-1),b=At(r,p);
                int delta=Len(a,j)+Len(j,b)-Len(a,b);
                if(delta<=best.Cost)best=new(j,z,i,p,delta);
            }
        }
        return best;
    }
    void Apply(Put put){
        int z=put.Zone;
        if(put.R<0){
            provisional[z].Add(new(){put.Item});loads[z].Add(Vol(put.Item));
        }else{
            provisional[z][put.R].Insert(put.P,put.Item);
            loads[z][put.R]+=Vol(put.Item);
        }
    }
    void Undo(Put put){
        int z=put.Zone;
        if(put.R<0){
            provisional[z].RemoveAt(provisional[z].Count-1);
            loads[z].RemoveAt(loads[z].Count-1);
        }else{
            provisional[z][put.R].RemoveAt(put.P);
            loads[z][put.R]-=Vol(put.Item);
        }
    }
    int Next(Span<int> choice){
        shortlist.Clear();
        double minimum=double.PositiveInfinity;
        int winner=-1;
        Span<Put> plan=stackalloc Put[6],best=stackalloc Put[6];
        Span<int> trial=stackalloc int[6];
        while(shortlist.Count<Max(1,width) && queue.TryDequeue(out int i,out var priority)){
            Job o=jobs[i];
            if(o.Done || Key(o,o.Stamp==stamp?o.Sum:o.Base)!=priority || shortlist.Contains(i))continue;
            if(width==0){Choose(o,true,true,choice);return i;}
            shortlist.Add(i);
            int sum=0;
            int k=o.Slots.Length;
            for(int p=0;p<k;p++){
                Put put=new(-1,-1,-1,0,9999);
                foreach(int j in available[o.Articles[p]]){
                    if(o.Repeat && trial[..p].Contains(j))continue;
                    var opt=Position(j);
                    if(opt.Cost<put.Cost)put=opt;
                }
                trial[p]=put.Item;
                plan[p]=put;Apply(put);sum+=put.Cost;
            }
            for(int p=k-1;p>=0;p--)Undo(plan[p]);
            double cost=(sum+(price>0?price*.01*o.Articles.Sum(a=>volume[a]):0))*o.Weight/k;
            if(cost<minimum){
                minimum=cost;winner=i;
                plan[..k].CopyTo(best);trial[..k].CopyTo(choice);
            }
        }
        if(winner<0)throw new Exception("empty");
        foreach(int i in shortlist)if(i!=winner){
            Job o=jobs[i];queue.Enqueue(i,Key(o,o.Stamp==stamp?o.Sum:o.Base));
        }
        foreach(var put in best[..jobs[winner].Slots.Length])Apply(put);
        return winner;
    }
    int RouteCost(List<int> r){
        int d=0;
        for(int p=0;p<=r.Count;p++)d+=Len(At(r,p-1),At(r,p));
        return d;
    }
}
