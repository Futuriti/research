using static System.Math;
sealed partial class Engine {
    int Len(int a,int b)=>a<0?(b<0?0:items[b].D):b<0?items[a].D:D(items[a],items[b]);
    int Vol(int j)=>volume[items[j].Sku];
    static int At(List<int> r,int p)=>p<0||p>=r.Count?-1:r[p];
    void Route(List<int> group,List<List<int>> output){
        if(greedy){
            int load=0;List<int> route=new();
            foreach(int j in group.OrderBy(j=>items[j].X).ThenBy(j=>items[j].Y)){
                if(load+Vol(j)>1000){output.Add(route);route=new();load=0;}
                route.Add(j);load+=Vol(j);
            }
            output.Add(route);return;
        }
        if(group.Count<=2 && group.Sum(Vol)<=1000){output.Add(new(group));return;}
        List<List<int>> routes=new();
        List<int> loads=new();
        foreach(int j in group.OrderByDescending(j=>items[j].D)){
            int best=2*items[j].D,which=-1,pos=0;
            for(int i=0;i<routes.Count;i++){
                if(loads[i]+Vol(j)>1000)continue;
                var r=routes[i];
                for(int p=0;p<=r.Count;p++){
                    int a=At(r,p-1),b=At(r,p);
                    int delta=Len(a,j)+Len(j,b)-Len(a,b);
                    if(delta<=best){best=delta;which=i;pos=p;}
                }
            }
            if(which<0){routes.Add(new(){j});loads.Add(Vol(j));}
            else {routes[which].Insert(pos,j);loads[which]+=Vol(j);}
        }
        for(int pass=0;pass<15;pass++){
            bool changed=false;
            for(int i=0;i<routes.Count;i++){
                var r=routes[i];
                for(int x=0;x<r.Count;x++){
                    int a=At(r,x-1),j=r[x],b=At(r,x+1);
                    for(int y=x+1;y<r.Count;y++){
                        int c=r[y],d=At(r,y+1);
                        if(Len(a,c)+Len(j,d)<Len(a,j)+Len(c,d)){
                            r.Reverse(x,y-x+1);changed=true;break;
                        }
                    }
                    if(r[x]!=j)continue;
                    int saved=Len(a,j)+Len(j,b)-Len(a,b);
                    if(saved==0)continue;
                    int which=-1,pos=0;
                    for(int k=0;k<routes.Count;k++){
                        if(i!=k && loads[k]+Vol(j)>1000)continue;
                        var s=routes[k];
                        for(int y=0;y<=s.Count;y++){
                            if(i==k && (y==x || y==x+1))continue;
                            int c=At(s,y-1),d=At(s,y);
                            int delta=Len(c,j)+Len(j,d)-Len(c,d);
                            if(delta<saved){saved=delta;which=k;pos=y;}
                        }
                    }
                    if(which<0)continue;
                    r.RemoveAt(x);
                    routes[which].Insert(which==i && pos>x?pos-1:pos,j);
                    loads[i]-=Vol(j);loads[which]+=Vol(j);
                    changed=true;
                }
            }
            if(!changed)break;
        }
        foreach(var route in routes)if(route.Count>0)output.Add(route);
    }
}
