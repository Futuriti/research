// Sparse distance updates for FDGA/FDGA-Skip and the insertion heuristic.
// Reference: Grosz and Schnaars, 2026. See LICENSE-GS.
using static System.Math;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;

sealed partial class Engine {
    readonly Item[] items;
    readonly int[] volume;
    readonly List<int>[] available;
    readonly Job[] jobs;
    readonly int cap, goal, top, zones;
    readonly bool raw;
    readonly bool insert,full,soft,greedy;
    readonly int[] skuSlot;
    readonly List<int>[] owners;
    readonly int[] baseDist,dist,seen;
    readonly List<int>[] picked;
    readonly List<int> touched=new();
    int stamp;
    readonly List<Entry>[] lines;
    readonly int[] bounds;
    readonly List<int> dirty=new();
    readonly PriorityQueue<int,(double,long)> queue=new();
    readonly record struct Entry(int Slot,int Index,int Threshold);
    public static long Lex(long i){
        if(i==0)return 0;
        while(i<100000000000L)i*=10;
        // A prefix must sort before all its extensions, even zeros.
        return i;
    }
    static int Compare(long a,long b){
        long x=Lex(a),y=Lex(b);
        return x==y?a.CompareTo(b):x.CompareTo(y);
    }
    public Engine(Item[] data,int[] volumes,List<int>[] stock,List<Job> orders,int z,int limit,int target,int phase,bool multi,string mode){
        items=data;volume=volumes;available=stock;cap=limit;goal=target;zones=z;
        top=multi?49:50;
        passes=mode.Contains("x")?int.Parse(mode.Split("x")[1]):0;
        mode=mode.Split("x")[0];
        extra=mode.Contains("+")?int.Parse(mode.Split("+")[1]):0;
        mode=mode.Split("+")[0];
        width=mode.StartsWith("edge")?int.Parse(mode[4..]):0;
        insert=mode.StartsWith("ins");
        raw=mode.EndsWith("raw");
        greedy=mode.EndsWith("greedy");
        full=mode.StartsWith("full");
        soft=multi;
        skuSlot=new int[stock.Length];
        int k=0;
        double gamma=z==3 || (z==10 && target==25000) ? .90 : .95;
        var demand=new int[stock.Length];
        foreach(var o in orders){
            o.Weight=Pow(gamma,phase-o.Arrival);
            o.Slots=new int[o.Articles.Length];
            o.Stamp=0;
            for(int p=0;p<o.Slots.Length;p++){
                int a=o.Articles[p];
                demand[a]++;
                if(skuSlot[a]==0)skuSlot[a]=++k;
                o.Slots[p]=skuSlot[a];
            }
            o.Repeat=o.Slots.Length>1 && HasRepeat(o.Slots);
        }
        owners=new List<int>[k+1]; baseDist=new int[k+1];dist=new int[k+1];seen=new int[k+1];
        lines=new List<Entry>[z*404];bounds=new int[lines.Length];
        Array.Fill(bounds,999);
        picked=new List<int>[z];
        for(int i=0;i<z;i++)picked[i]=new();
        for(int a=0;a<stock.Length;a++){
            int s=skuSlot[a];if(s==0)continue;
            owners[s]=new(1);
            var candidates=stock[a];
            int b=1000;
            foreach(int i in candidates)b=Min(b,items[i].D);
            baseDist[s]=b;
            dist[s]=b;
            int limitDist=demand[a]==1 ? b : candidates.Select(j=>items[j].D).Order().ElementAt(demand[a]-1);
            foreach(int i in candidates){
                var u=items[i]; int line=(101*u.Zone+50+u.X)*4;
                AddLine(line+3,new(s,i,u.Y));
                // Upper bound remains valid after stock depletion.
                int bound=limitDist;
                if(insert)bound=2*bound-u.D;
                AddLine(line,new(s,i,bound-Abs(u.Y)));
                AddLine(line+(u.Y<0?1:2),new(s,i,bound-(u.Y<0?50+u.Y:top-u.Y)));
            }
        }
        for(int l=0;l<lines.Length;l++)if(l%4!=3 && lines[l]!=null)
            lines[l].Sort((a,b)=>b.Threshold.CompareTo(a.Threshold));
        jobs=orders.ToArray();
        for(int i=0;i<jobs.Length;i++){
            Job o=jobs[i];
            foreach(int s in o.Slots)owners[s].Add(i);
            o.Sum=o.Base=Cost(o,false);
        }
    }
    bool HasRepeat(int[] x){
        for(int i=1;i<x.Length;i++)for(int j=0;j<i;j++)if(x[i]==x[j])return true;
        return false;
    }
    void AddLine(int l,Entry e)=>(lines[l]??=new()).Add(e);
    [MethodImpl(MethodImplOptions.AggressiveInlining)]
    int D(Item u,Item v){
        if(u.X==v.X)return Abs(u.Y-v.Y);
        int d=Abs(u.Y)+Abs(v.Y);
        if(u.Y*v.Y>0)d=Min(d,(u.Y<0?100:2*top)-d);
        return Abs(u.X-v.X)+d;
    }
    int Choose(Job o,bool batch,bool intra,Span<int> answer){
        int sum=0;
        for(int p=0;p<o.Articles.Length;p++){
            int best=9999,arg=-1;
            foreach(int j in available[o.Articles[p]]){
                if(o.Repeat && answer[..p].Contains(j)) continue;
                Item u=items[j];int d=u.D;
                if(batch)foreach(int h in picked[u.Zone]){
                    Item v=items[h];
                    d=Min(d,insert?(D(u,v)+u.D-v.D)/2:D(u,v));
                }
                if(intra)for(int q=0;q<p;q++){
                    Item v=items[answer[q]];
                    if(v.Zone==u.Zone)d=Min(d,insert?(D(u,v)+u.D-v.D)/2:D(u,v));
                }
                if(d<best || d==best && Compare(u.Key,items[arg].Key)<0){best=d;arg=j;}
            }
            if(arg<0)throw new Exception("stock");
            answer[p]=arg;sum+=best;
        }
        return sum;
    }
    int Cost(Job o,bool batch){
        if(full||o.Repeat)return Choose(o,batch,full,stackalloc int[6]);
        int sum=0;foreach(int s in o.Slots)sum+=(batch?dist:baseDist)[s];
        return sum;
    }
    (double,long) Key(Job o,int sum){
        double v=soft?sum*o.Weight/o.Articles.Length:Round((double)sum/o.Articles.Length,3);
        return(v,o.Rank*2000000+(soft?-o.Id:o.Id));
    }
    void Mark(int s){
        if(seen[s]!=stamp){seen[s]=stamp;touched.Add(s);}
    }
    void Refresh(int s){
        foreach(int i in owners[s]){
            Job o=jobs[i];if(o.Done)continue;
            int value=Cost(o,true);
            if(o.Stamp==stamp && value==o.Sum)continue;
            o.Sum=value;o.Stamp=stamp;
            queue.Enqueue(i,Key(o,value));
        }
    }
    [MethodImpl(MethodImplOptions.AggressiveInlining)]
    void Relax(Entry e,int val){
        int s=e.Slot;
        if(insert)val=(val+items[e.Index].D)/2;
        if(val>=dist[s])return;
        if(owners[s].Count==1 && jobs[owners[s][0]].Done)return;
        // An item removed by a previous order is no longer a valid candidate.
        if(!available[items[e.Index].Sku].Contains(e.Index))return;
        Mark(s);dist[s]=val;Refresh(s);
    }
    void Update(int j){
        Item u=items[j];int line=(101*u.Zone+50+u.X)*4;
        int offset=insert?-u.D:0;
        foreach(var e in lines[line+3])Relax(e,Abs(e.Threshold-u.Y)+offset);
        for(int c=0;c<3;c++){
            if(c==1 && u.Y>0 || c==2 && u.Y<0)continue;
            int start=offset+(c==0?Abs(u.Y):c==1?50+u.Y:top-u.Y);
            for(int dir=-1;dir<=1;dir+=2){
                for(int dx=dir==1?1:0;dx<=50-dir*u.X;dx++){
                    int l=line+c+4*dir*dx, v=start+dx;
                    if(v>=bounds[l])break;
                    if(bounds[l]==999)dirty.Add(l);
                    bounds[l]=v;
                    var list=lines[l];if(list==null)continue;
                    foreach(var e in list){
                        if(e.Threshold<=v)break;
                        Item w=items[e.Index];
                        Relax(e,v+(c==0?Abs(w.Y):c==1?50+w.Y:top-w.Y));
                    }
                }
            }
        }
    }
    public List<Batch> Solve(){
        int total=0;
        List<Batch> result=new();
        Span<int> choice=stackalloc int[6];
        int target=goal+goal*extra/100;
        while(total<target){
            queue.Clear();stamp++;
            foreach(var l in dirty)bounds[l]=999;
            dirty.Clear();
            foreach(int s in touched)dist[s]=baseDist[s];
            touched.Clear();
            foreach(var group in picked)group.Clear();
            for(int i=0;i<jobs.Length;i++){
                var o=jobs[i];if(!o.Done)queue.Enqueue(i,Key(o,o.Base));
            }
            List<int> ids=new();
            if(width>0){
                provisional=new List<List<int>>[zones];loads=new List<int>[zones];
                for(int l=0;l<zones;l++){provisional[l]=new();loads[l]=new();}
            }
            while(ids.Count<cap && (!insert && width==0 || total<target)){
                int i=Next(choice);
                Job o=jobs[i];o.Done=true;ids.Add(o.Id);
                total+=o.Articles.Length;
                foreach(int j in choice[..o.Articles.Length]){
                    Item u=items[j];picked[u.Zone].Add(j);available[u.Sku].Remove(j);
                }
                foreach(int j in choice[..o.Articles.Length]){
                    int a=items[j].Sku,s=skuSlot[a];Mark(s);
                    int b=999,d=999;
                    foreach(int h in available[a]){
                        Item w=items[h];b=Min(b,w.D);d=Min(d,w.D);
                        foreach(int e in picked[w.Zone])d=Min(d,insert?(D(w,items[e])+w.D-items[e].D)/2:D(w,items[e]));
                    }
                    baseDist[s]=b;dist[s]=d;
                    foreach(int h in owners[s])if(!jobs[h].Done)jobs[h].Base=Cost(jobs[h],false);
                    Refresh(s);
                    Update(j);
                }
            }
            var routes=new List<List<int>>();
            for(int z=0;z<zones;z++)if(picked[z].Count>0){
                if(raw){routes.Add(new(picked[z]));continue;}
                if(width==0){Route(picked[z],routes);continue;}
                var candidate=new List<List<int>>();
                Route(picked[z],candidate);
                routes.AddRange(candidate.Sum(RouteCost)<provisional[z].Sum(RouteCost)?candidate:provisional[z]);
            }
            result.Add(new(ids,routes));
        }
        if(extra>0)Trim(result,total-goal);
        if(passes>0)Exchange(result);
        return result;
    }
}

