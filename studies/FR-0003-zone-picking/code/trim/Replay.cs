using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text.Json;

sealed partial class Engine
{
    public List<Batch> RouteAllocation(List<Batch> allocation, string polish)
    {
        var result = new List<Batch>();
        foreach (var batch in allocation)
        {
            foreach (int id in batch.Orders)
                jobs[id].Done = true;
            var routes = new List<List<int>>();
            foreach (var group in batch.Routes)
            {
                foreach (int id in group)
                    if (!available[items[id].Sku].Remove(id))
                        throw new InvalidDataException($"Unavailable item {id}");
                Route(group, routes);
            }
            result.Add(new Batch(batch.Orders, routes));
        }

        if (polish != "route")
        {
            Repack(result);
            if (polish == "exchange")
                Exchange(result);
            Repack(result);
        }
        return result;
    }
}

class TrimReplay
{
    static void Main(string[] args)
    {
        if (args[0] != "replay")
        {
            Runner.Main(args);
            return;
        }

        using var reader = new BinaryReader(File.OpenRead(args[1]));
        int skuCount = reader.ReadInt32(), itemCount = reader.ReadInt32();
        int orderCount = reader.ReadInt32(), zones = reader.ReadInt32();
        int limit = reader.ReadInt32(), target = reader.ReadInt32();
        if (reader.ReadInt32() != 0 || reader.ReadInt32() != orderCount)
            throw new InvalidDataException("Expected a single-phase instance");
        var volumes = Enumerable.Range(0, skuCount).Select(_ => reader.ReadInt32()).ToArray();
        var lengths = Enumerable.Range(0, orderCount).Select(_ => reader.ReadInt32()).ToArray();
        var items = new Item[itemCount];
        reader.BaseStream.ReadExactly(MemoryMarshal.AsBytes(items.AsSpan()));
        var jobs = lengths.Select((length, id) =>
            new Job(id, id, Enumerable.Range(0, length).Select(_ => reader.ReadInt32()).ToArray(), 0)
        ).ToList();
        var available = Enumerable.Range(0, skuCount).Select(_ => new List<int>()).ToArray();
        for (int id = 0; id < itemCount; id++)
            available[items[id].Sku].Add(id);

        using var raw = JsonDocument.Parse(File.ReadAllText(args[2]));
        var allocation = raw.RootElement.EnumerateArray().Select(batch =>
            new Batch(batch[0].Deserialize<List<int>>()!, batch[1].Deserialize<List<List<int>>>()!)
        ).ToList();
        string polish = args[4];
        if (polish is not ("route" or "repack" or "exchange"))
            throw new ArgumentException("Expected route, repack or exchange");

        var elapsed = Stopwatch.StartNew();
        var engine = new Engine(items, volumes, available, jobs, zones, limit, target, 0, false, "skipx2v0");
        var result = engine.RouteAllocation(allocation, polish);
        elapsed.Stop();
        File.WriteAllText(args[3], JsonSerializer.Serialize(
            result.Select(batch => new object[] { batch.Orders, batch.Routes })
        ) + Environment.NewLine);
        Console.WriteLine(FormattableString.Invariant(
            $"{elapsed.Elapsed.TotalSeconds:F5} {Process.GetCurrentProcess().PeakWorkingSet64}"
        ));
    }
}
