// Every queued key is a lower bound, including after removing copies from stock.
// Only accept a winner once no remaining lower key can improve the exact pair.
sealed partial class Engine {
    readonly List<(int,(double,long))> retry=new();
    int ExactNext(Span<int> choice){
        retry.Clear();
        int arg=-1;
        (double,long) best=(double.PositiveInfinity,long.MaxValue);
        Span<int> trial=stackalloc int[6];
        while(queue.TryPeek(out int i,out var key) && key.CompareTo(best)<0){
            queue.Dequeue();
            var o=jobs[i];
            if(o.Done || Key(o,sums[i])!=key)continue;
            retry.Add((i,key));
            var exact=Key(o,Choose(o,true,full,trial));
            if(exact.CompareTo(key)<0)throw new Exception("inconsistent lower bound");
            if(exact.CompareTo(best)<0){
                best=exact;arg=i;trial.CopyTo(choice);
            }
        }
        foreach(var (i,key) in retry)if(arg!=i)queue.Enqueue(i,key);
        if(arg<0 || best.Item1>=cutoff){
            // A cutoff is an accelerator only. If it cannot certify the minimum, scan everything.
            for(int i=0;i<jobs.Length;i++){
                var o=jobs[i];if(o.Done)continue;
                var exact=Key(o,Choose(o,true,full,trial));
                if(exact.CompareTo(best)<0){best=exact;arg=i;trial.CopyTo(choice);}
            }
        }
        if(arg<0)throw new Exception("empty");
        return arg;
    }
}
