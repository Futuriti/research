// A posteriori certificate for the routing subproblem with fixed zone allocations.
// Distances are integers. Use an integer dual throughout to avoid rounding issues.
using static System.Math;
using System.Numerics;
sealed partial class Engine {
    public long Lower {get;private set;}
    readonly bool boundMode;
    readonly int[] dp=new int[11<<11];
    int TourBound(List<int> points,int upper){
        int n=points.Count;
        if(n<=2){
            if(n==1)return 2*items[points[0]].D;
            return items[points[0]].D+items[points[1]].D+Len(points[0],points[1]);
        }
        var cost=new int[n*n];
        for(int i=0;i<n;i++)for(int j=0;j<i;j++)
            cost[i*n+j]=cost[j*n+i]=Len(points[i],points[j]);
        if(n<=10){
            // Exact shortest tour after relaxing the capacity.
            for(int mask=1;mask<(1<<n);mask++){
                for(int bit=mask;bit!=0;bit&=bit-1){
                    int j=BitOperations.TrailingZeroCount((uint)bit);
                    int prev=mask^(1<<j);
                    int val=prev==0?items[points[j]].D:int.MaxValue;
                    for(int more=prev;more!=0;more&=more-1){
                        int i=BitOperations.TrailingZeroCount((uint)more);
                        val=Min(val,dp[prev*n+i]+cost[j*n+i]);
                    }
                    dp[mask*n+j]=val;
                }
            }
            int ans=int.MaxValue;
            for(int j=0;j<n;j++)ans=Min(ans,dp[((1<<n)-1)*n+j]+items[points[j]].D);
            return ans;
        }
        // Every closed collection can be shortcut to a Hamiltonian cycle.
        // Removing the depot leaves a spanning tree and two different depot neighbours.
        const int scale=128;
        var price=new int[n];var degree=new int[n];var key=new int[n];var parent=new int[n];
        int best=0;
        for(int step=0;step<40;step++){
            Array.Fill(key,int.MaxValue);Array.Clear(degree);
            int a=-1,b=-1,first=int.MaxValue,second=int.MaxValue;
            int value=0;
            for(int j=0;j<n;j++){
                int edge=items[points[j]].D*scale+price[j];
                if(edge<first){second=first;b=a;first=edge;a=j;}
                else if(edge<second){second=edge;b=j;}
                value-=2*price[j];
            }
            degree[a]++;degree[b]++;value+=first+second;
            int u=0;
            for(int iter=1;iter<n;iter++){
                key[u]=int.MinValue;
                int next=-1,minimum=int.MaxValue;
                for(int v=0;v<n;v++){
                    if(key[v]==int.MinValue)continue;
                    int w=cost[u*n+v]*scale+price[u]+price[v];
                    if(w<key[v]){key[v]=w;parent[v]=u;}
                    if(key[v]<minimum){minimum=key[v];next=v;}
                }
                value+=minimum;
                degree[next]++;degree[parent[next]]++;u=next;
            }
            best=Max(best,value);
            if(best>=upper*scale)break;
            int norm=0;foreach(int d in degree)norm+=(d-2)*(d-2);
            if(norm==0)break;
            int delta=Max(1,Min(10*scale,(upper*scale-value)/norm)*(40-step)/40);
            for(int v=0;v<n;v++)price[v]+=delta*(degree[v]-2);
        }
        return (best+scale-1)/scale;
    }
    void Certify(List<Batch> batches){
        foreach(var b in batches)foreach(var group in b.Routes.GroupBy(r=>items[r[0]].Zone)){
            int up=group.Sum(RouteCost);
            var stops=group.SelectMany(r=>r).ToList();
            int lower=TourBound(stops,up);
            // GS uses last_row=49 for the outgoing depot arc even to row -50.
            // Each such stop can get a discount of 2 at most once.
            if(top==49)lower=Max(0,lower-2*stops.Count(j=>items[j].Y==-50));
            if(lower>up)throw new Exception("invalid lower bound");
            Lower+=lower;
        }
    }
}
