// Input adapter and runner. See LICENSE-GS for the reference model.
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text.Json;
using static System.Math;

readonly record struct Item(int Id,int Sku,int Y,int X,int Zone) {
    public int D => Abs(X)+Abs(Y);
    public long Key => Id<0 ? 99999999999L-Id : Id;
}
record Batch(List<int> Orders,List<List<int>> Routes);

class Runner {
    public static void Main(string[] args) {
        using var r=new BinaryReader(File.OpenRead(args[0]));
        int Read()=>r.ReadInt32();
        int a=Read(), n=Read(), m=Read(), z=Read(), cap=Read(), goal=Read(), init=Read(), first=Read();
        bool multi=init>0;
        var volumes=new int[a]; var end=new int[m+1];
        for(int i=0;i<a;i++) volumes[i]=Read();
        for(int i=0;i<m;i++) end[i+1]=end[i]+Read();
        var stock=new Item[n+init];
        long start=r.BaseStream.Position;
        if(!multi)r.BaseStream.ReadExactly(MemoryMarshal.AsBytes(stock.AsSpan()));
        var demand=new int[end[m]];
        if(!multi) for(int j=0;j<demand.Length;j++) demand[j]=Read();
        var available=new List<int>[a];
        for(int i=0;i<a;i++) available[i]=new(4);
        var open=new List<Job>();
        int head=0, issued=0, count=multi?end[first]:n;
        void AddStock(int j)=>available[stock[j].Sku].Add(j);
        if(multi){
            r.BaseStream.Position=start+20L*n;
            r.BaseStream.ReadExactly(MemoryMarshal.AsBytes(stock.AsSpan(n,init-count)));
            for(int i=0;i<init-count;i++)AddStock(n+i);
            r.BaseStream.Position=start;
        }
        string mode=args[2];
        int phases=int.Parse(args[3]);
        if(!multi && phases!=1) throw new Exception("single");
        using var output=new StreamWriter(args[1]);
        var elapsed=new Stopwatch();
        for(int t=0;t<phases;t++){
            if(head+count>n) throw new Exception("chain too short");
            if(multi)r.BaseStream.ReadExactly(MemoryMarshal.AsBytes(stock.AsSpan(head,count)));
            for(int j=head;j<head+count;j++){
                AddStock(j);
                if(multi) demand[j]=stock[j].Sku;
            }
            head+=count;
            while(issued<m && (!multi || end[issued+1]<=head)){
                int i=issued++;
                open.Add(new Job(i,multi?m-1-i:i,demand[end[i]..end[i+1]],t));
            }
            elapsed.Start();
            var engine=new Engine(stock,volumes,available,open,z,cap,goal,t,multi,mode);
            var batches=engine.Solve();
            elapsed.Stop();
            count=batches.Sum(b=>b.Routes.Sum(p=>p.Count));
            open.RemoveAll(o=>o.Done);
            output.WriteLine(JsonSerializer.Serialize(batches.Select(b=>new object[]{b.Orders,b.Routes})));
            output.Flush();
            Console.WriteLine($"{t} {count} {batches.Count} {elapsed.Elapsed.TotalSeconds:F5} {Process.GetCurrentProcess().PeakWorkingSet64} {engine.Lower}");
        }
    }
}

sealed class Job(int id,int key,int[] articles,int arrival) {
    public readonly int Id=id, Arrival=arrival;
    public readonly long Rank=Engine.Lex(key);
    public int[] Articles=articles;
    public bool Done;
    public double Weight;
    public int[] Slots;
    public int Base,Sum,Stamp;
    public bool Repeat,Linked;
}



