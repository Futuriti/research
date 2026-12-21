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
    readonly bool raw,trimSurplus;
    readonly int pool;
    readonly Dictionary<Batch,List<Job>> reserves=new();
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
    readonly record struct Entry(int Slot,int Index,int Threshold,int Extra=0);
    readonly int[] sole;
    readonly bool[] linked,used;
    readonly int[] work;
    readonly double[] factors;
    double cutoff;
    readonly double[] basePrice;
    readonly int[] bins;
    readonly int[] sums;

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
        pool=mode.Contains("@")?int.Parse(mode.Split("@")[1]):0;
        mode=mode.Split("@")[0];
        trimSurplus=mode.StartsWith("trim");
        if(trimSurplus)mode=mode[4..];
        boundMode=mode.StartsWith("cert");
        if(boundMode)mode=mode[4..];
        rounds=mode.Contains("r") && mode.Contains("r-")?int.Parse(mode.Split("r-")[1]):0;
        mode=mode.Split("r-")[0];
        price=mode.Contains("v")?int.Parse(mode.Split("v")[1]):-1;
        mode=mode.Split("v")[0];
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
        sole=new int[k+1];Array.Fill(sole,-1);
        linked=new bool[k+1];used=new bool[data.Length];
        work=new int[orders.Count];factors=new double[orders.Count];basePrice=new double[orders.Count];
        bins=new int[110];sums=new int[orders.Count];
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
                AddLine(line,new(s,i,bound-Abs(u.Y),Abs(u.Y)));
                AddLine(line+(u.Y<0?1:2),new(s,i,bound-(u.Y<0?50+u.Y:top-u.Y),u.Y<0?50+u.Y:top-u.Y));
            }
        }
        for(int l=0;l<lines.Length;l++)if(l%4!=3 && lines[l]!=null)
            lines[l].Sort((a,b)=>b.Threshold.CompareTo(a.Threshold));
        jobs=orders.ToArray();
        for(int i=0;i<jobs.Length;i++){
            Job o=jobs[i];
            foreach(int s in o.Slots)owners[s].Add(i);
            o.Linked=o.Repeat || full && SharesZone(o);
            if(o.Linked)foreach(int s in o.Slots)linked[s]=true;
            o.Sum=o.Base=Cost(o,false);
            factors[i]=o.Weight/o.Slots.Length;
            basePrice[i]=o.Base*factors[i];work[i]=o.Base;
        }
        for(int s=1;s<=k;s++)if(owners[s].Count==1)sole[s]=owners[s][0];
    }
    bool SharesZone(Job o){
        UInt128 mask=0;
        foreach(int a in o.Articles){
            UInt128 add=0;
            foreach(int j in available[a])add|=(UInt128)1<<items[j].Zone;
            if((mask&add)!=0)return true;
            mask|=add;
        }
        return false;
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
        if(o.Linked)return Choose(o,batch,full,stackalloc int[6]);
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
            int value=Cost(o,true);sums[i]=value;
            if(o.Stamp==stamp && value==o.Sum)continue;
            o.Sum=value;o.Stamp=stamp;
            if(value*factors[i]<=cutoff)queue.Enqueue(i,Key(o,value));
        }
    }
    [MethodImpl(MethodImplOptions.AggressiveInlining)]
    void Relax(Entry e,int val){
        int s=e.Slot;
        if(insert)val=(val+items[e.Index].D)/2;
        int old=dist[s];
        if(val>=old && !linked[s])return;
        if(used[e.Index])return;
        int i=sole[s];
        if(i>=0 && work[i]<0)return;
        if(val>=old){
            if(full && val==old || linked[s] && owners[s].Count>1)Refresh(s);
            return;
        }
        Mark(s);dist[s]=val;
        if(i<0 || linked[s]){Refresh(s);return;}
        int next=sums[i]+=val-old;
        if(next*factors[i]>cutoff)return;
        var o=jobs[i];o.Stamp=stamp;o.Sum=next;
        queue.Enqueue(i,Key(o,next));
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
                        if(e.Threshold<v)break;
                        Relax(e,v+e.Extra);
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
            Array.Clear(bins);
            for(int i=0;i<jobs.Length;i++)if(work[i]>=0)bins[(int)basePrice[i]]++;
            int remaining=3*cap+width+50;
            cutoff=0;
            while(cutoff<bins.Length && remaining>0)remaining-=bins[(int)cutoff++];
            for(int i=0;i<jobs.Length;i++){
                if(work[i]<0)continue;
                sums[i]=work[i];
                if(basePrice[i]<=cutoff){var o=jobs[i];queue.Enqueue(i,Key(o,o.Base));}
            }
            List<int> ids=new();
            if(width>0){
                provisional=new List<List<int>>[zones];loads=new List<int>[zones];
                for(int l=0;l<zones;l++){provisional[l]=new();loads[l]=new();}
            }
            while(ids.Count<cap && (!insert && width==0 || total<target)){
                int i=Next(choice);
                Job o=jobs[i];o.Done=true;work[i]=-1;ids.Add(o.Id);
                total+=o.Articles.Length;
                foreach(int j in choice[..o.Articles.Length]){
                    Item u=items[j];picked[u.Zone].Add(j);available[u.Sku].Remove(j);used[j]=true;
                }
                foreach(int j in choice[..o.Articles.Length]){
                    int a=items[j].Sku,s=skuSlot[a];Mark(s);
                    int b=999,d=999;
                    foreach(int h in available[a]){
                        Item w=items[h];b=Min(b,w.D);d=Min(d,w.D);
                        foreach(int e in picked[w.Zone])d=Min(d,insert?(D(w,items[e])+w.D-items[e].D)/2:D(w,items[e]));
                    }
                    baseDist[s]=b;dist[s]=d;
                    foreach(int h in owners[s])if(!jobs[h].Done){work[h]=jobs[h].Base=Cost(jobs[h],false);basePrice[h]=work[h]*factors[h];}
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
            if(pool>0){
                var offers=new List<Job>(pool);
                var seenJobs=new HashSet<int>();
                while(offers.Count<pool && queue.TryDequeue(out int i,out var p)){
                    var o=jobs[i];
                    if(!o.Done && p==Key(o,sums[i]) && seenJobs.Add(i))offers.Add(o);
                }
                reserves[result[^1]]=offers;
            }
        }
        if(extra>0 || trimSurplus)Trim(result,total-goal);
        if(price>=0)Repack(result);
        if(passes>0)Exchange(result);
        if(price>=0)Repack(result);
        if(rounds>0)Reassign(result);
        if(boundMode)Certify(result);
        return result;
    }
}



