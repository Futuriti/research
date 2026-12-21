sealed partial class Engine {
    readonly int rounds;
    // Keep the orders. Relocate a physical copy or substitute another copy of the same SKU.
    void Reassign(List<Batch> batches){
        for(int iter=0;iter<rounds;iter++){
            bool changed=false;
            foreach(var b in batches){
                LoadRoutes(b);
                foreach(int j in b.Routes.SelectMany(r=>r).ToArray()){
                    int z=items[j].Zone,sku=items[j].Sku;
                    int i=provisional[z].FindIndex(r=>r.Contains(j));
                    var r=provisional[z][i];int pos=r.IndexOf(j);
                    int left=At(r,pos-1),right=At(r,pos+1);
                    int saved=Len(left,j)+Len(j,right)-Len(left,right);
                    if(saved==0)continue;
                    var old=new Put(j,z,i,pos,saved);Undo(old);
                    var best=old;
                    foreach(int h in available[sku]){
                        Put p=Position(h);
                        if(p.Cost<best.Cost)best=p;
                    }
                    var relocate=Position(j);
                    if(relocate.Cost<best.Cost)best=relocate;
                    if(best.Item!=j){
                        available[sku].Remove(best.Item);
                        available[sku].Add(j);
                    }
                    Apply(best);
                    changed|=best.Cost<saved;
                }
                SaveRoutes(b);
            }
            if(!changed)break;
            Repack(batches);
        }
    }
}
