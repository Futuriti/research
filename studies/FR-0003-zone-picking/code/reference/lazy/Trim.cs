sealed partial class Engine {
    readonly int extra;
    // Restore stock and jobs after removing the most expensive detours.
    void Trim(List<Batch> batches,int surplus){
        var byId=jobs.ToDictionary(o=>o.Id);
        var selected=new Dictionary<int,List<int>>();
        var heap=new PriorityQueue<(int Batch,int Order,int Generation),(double,int)>();
        var versions=new int[batches.Count];
        for(int i=0;i<batches.Count;i++){
            var batchesBySku=batches[i].Routes.SelectMany(r=>r).GroupBy(j=>items[j].Sku)
                .ToDictionary(g=>g.Key,g=>new Stack<int>(g));
            foreach(int id in batches[i].Orders)
                selected[id]=byId[id].Articles.Select(a=>batchesBySku[a].Pop()).ToList();
            UpdateSavings(i);
        }
        void UpdateSavings(int i){
            int version=++versions[i];
            var b=batches[i];
            double max=-1;int arg=-1;
            var saving=new Dictionary<int,int>();
            foreach(var r in b.Routes){
                for(int p=0;p<r.Count;p++){
                    int a=At(r,p-1),j=r[p],c=At(r,p+1);
                    saving[j]=Len(a,j)+Len(j,c)-Len(a,c);
                }
            }
            foreach(int id in b.Orders){
                var sel=selected[id];if(sel.Count>surplus)continue;
                double val=0;
                foreach(int j in sel)val+=saving[j];
                val=val*byId[id].Weight/sel.Count;
                if(val>max){max=val;arg=id;}
            }
            if(arg>=0)heap.Enqueue((i,arg,version),(-max,arg));
        }
        while(surplus>0 && heap.TryDequeue(out var entry,out _)){
            var (i,id,v)=entry;if(versions[i]!=v)continue;
            var b=batches[i];
            var removed=selected[id];
            if(removed.Count<=surplus){
                surplus-=removed.Count;
                foreach(int j in removed)available[items[j].Sku].Add(j);
                byId[id].Done=false;
                b.Orders.Remove(id);
                foreach(var route in b.Routes)route.RemoveAll(removed.Contains);
                b.Routes.RemoveAll(r=>r.Count==0);
            }
            UpdateSavings(i);
        }
        batches.RemoveAll(b=>b.Orders.Count==0);
    }
}
