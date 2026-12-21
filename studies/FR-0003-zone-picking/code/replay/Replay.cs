// Post-test audit. Read stored control routes and reapply the frozen v10 bound.
// This utility never selects orders. Verify route feasibility with report_multi.py first.
using System.Runtime.InteropServices;
using System.Text.Json;

sealed partial class Engine {
    public long Recompute(List<Batch> groups){
        Lower=0;
        Certify(groups);
        return Lower;
    }
}
class Replay {
    static void Check(string file){
        using var pair=JsonDocument.Parse(File.ReadAllText(file));
        var row=pair.RootElement;
        string stem=Path.GetFileNameWithoutExtension(file);
        using var reader=new BinaryReader(File.OpenRead(Path.Combine("data","m-"+stem+".bin")));
        int[] h=Enumerable.Range(0,8).Select(_=>reader.ReadInt32()).ToArray();
        reader.BaseStream.Position+=4L*(h[0]+h[2]);
        var stock=new Item[h[1]+h[6]];
        reader.BaseStream.ReadExactly(MemoryMarshal.AsBytes(stock.AsSpan()));
        var engine=new Engine(stock,[],[],[],h[3],h[4],h[5],0,true,"certskipv0");
        var path=Path.Combine(Path.GetDirectoryName(file)!,stem+"-101-certskipv0");
        using var metadata=JsonDocument.Parse(File.ReadAllText(path+".json"));
        var expected=metadata.RootElement.GetProperty("lower");
        long total=0;
        int phase=0;
        foreach(var line in File.ReadLines(path+".jsonl")){
            using var doc=JsonDocument.Parse(line);
            var batches=new List<Batch>();
            foreach(var batch in doc.RootElement.EnumerateArray())
                batches.Add(new Batch([],batch[1].Deserialize<List<List<int>>>()!));
            long value=engine.Recompute(batches);
            if(value!=expected[phase].GetInt64()) throw new InvalidDataException($"{stem}, phase {phase}");
            total+=value;
            phase++;
        }
        if(phase!=101 || total!=row.GetProperty("reference_lower").GetInt64())
            throw new InvalidDataException(stem);
        Console.WriteLine($"{stem},{phase},{total}");
    }
    static void Main(){
        var inputs=Directory.GetFiles("013-multi","*.pair").Order().ToArray();
        if(inputs.Length==0) throw new InvalidDataException("No multi-phase pairs");
        foreach(var file in inputs)Check(file);
    }
}
