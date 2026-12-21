using static System.Math;
sealed partial class Engine {
    readonly int price;
    void Repack(List<Batch> batches){
        foreach(var b in batches){
            var output=new List<List<int>>();
            foreach(var group in b.Routes.GroupBy(r=>items[r[0]].Zone)){
                var routes=group.ToList();
                for(int pass=0;pass<16;pass++){
                    bool changed=false;
                    for(int i=0;i<routes.Count;i++){
                        var r=routes[i];
                        for(int x=0;x<r.Count;x++){
                            int a=At(r,x-1),u=r[x];
                            for(int y=x+1;y<r.Count;y++){
                                int v=r[y],d=At(r,y+1);
                                if(Len(a,v)+Len(u,d)<Len(a,u)+Len(v,d)){
                                    r.Reverse(x,y-x+1);changed=true;break;
                                }
                            }
                        }
                    }
                    for(int i=0;i<routes.Count;i++){
                        var r=routes[i];int load=r.Sum(Vol);
                        for(int k=0;k<routes.Count;k++){
                            var s=routes[k];int other=s.Sum(Vol);
                            int best=0,bx=-1,by=-1,bl=0;
                            int left=0;
                            for(int x=0;x<r.Count;x++){
                                int a=At(r,x-1),u=r[x],mass=0;
                                if(k!=i){
                                    int right=0;
                                    for(int y=0;y<=s.Count;y++){
                                        int c=At(s,y-1),d=At(s,y);
                                        int delta=Len(a,d)+Len(c,u)-Len(a,u)-Len(c,d);
                                        if(delta<best && left+other-right<=1000 && right+load-left<=1000)
                                            (best,bx,by,bl)=(delta,x,y,-1);
                                        if(y<s.Count)right+=Vol(s[y]);
                                    }
                                }
                                left+=Vol(u);
                                for(int l=1;l<=4 && x+l<=r.Count;l++){
                                    mass+=Vol(r[x+l-1]);if(i!=k && other+mass>1000)break;
                                    int v=r[x+l-1],w=At(r,x+l);
                                    int diff=Len(a,w)-Len(a,u)-Len(v,w);
                                    for(int y=0;y<=s.Count;y++){
                                        if(k==i && y>=x && y<=x+l)continue;
                                        int c=At(s,y-1),d=At(s,y);
                                        int delta=diff+Len(c,u)+Len(v,d)-Len(c,d);
                                        if(delta<best)(best,bx,by,bl)=(delta,x,y,l);
                                    }
                                }
                            }
                            if(best>=0)continue;
                            changed=true;
                            if(bl<0){
                                var first=r.GetRange(bx,r.Count-bx);
                                var second=s.GetRange(by,s.Count-by);
                                r.RemoveRange(bx,first.Count);s.RemoveRange(by,second.Count);
                                r.AddRange(second);s.AddRange(first);
                            }else{
                                var chunk=r.GetRange(bx,bl);r.RemoveRange(bx,bl);
                                s.InsertRange(i==k && by>bx?by-bl:by,chunk);
                            }
                            load=r.Sum(Vol);
                        }
                    }
                    routes.RemoveAll(r=>r.Count==0);
                    if(!changed)break;
                    foreach(var r in routes)r.Reverse();
                }
                output.AddRange(routes);
            }
            b.Routes.Clear();b.Routes.AddRange(output);
        }
    }
}
