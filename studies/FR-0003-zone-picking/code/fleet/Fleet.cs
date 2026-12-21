#nullable enable
using System.Runtime.InteropServices;
using System.Text.Json;

sealed partial class Engine
{
    public List<List<int>> RouteFixedGroup(List<int> stops)
    {
        var routes = new List<List<int>>();
        Route(stops, routes);
        var batches = new List<Batch> { new([], routes) };
        Repack(batches);
        Repack(batches);
        return routes;
    }
}

static class Fleet
{
    static readonly string[] SingleClasses = ["medium-fewerzones", "large-fewzones", "large-fewerzones"];
    static readonly string[] MultiClasses = ["medium-fewerzones", "large-fewzones"];

    sealed class Totals
    {
        public long Control, Alternative, Fleet;
        public int Groups, Replaced, WinnerMoreCarts, ReplacementMoreCarts;
    }

    static void Check(bool condition, string message)
    {
        if (!condition)
            throw new InvalidDataException(message);
    }

    static JsonDocument OpenJson(string path)
    {
        using var stream = File.OpenRead(path);
        return JsonDocument.Parse(stream);
    }

    static (Item[] Items, Engine? Router) ReadInput(string stem, bool multi)
    {
        string path = Path.Combine("data", stem + ".bin");
        using var reader = new BinaryReader(File.OpenRead(path));
        int[] header = Enumerable.Range(0, 8).Select(_ => reader.ReadInt32()).ToArray();
        Check(BitConverter.IsLittleEndian && header.All(value => value >= 0)
            && (header[6] > 0) == multi, $"Unexpected input format in {path}");
        int[] volume = multi ? [] : new int[header[0]];
        if (multi)
            reader.BaseStream.Position += 4L * header[0];
        else
            reader.BaseStream.ReadExactly(MemoryMarshal.AsBytes(volume.AsSpan()));
        reader.BaseStream.Position += 4L * header[2];
        var items = new Item[checked(header[1] + header[6])];
        reader.BaseStream.ReadExactly(MemoryMarshal.AsBytes(items.AsSpan()));
        Engine? router = multi ? null : new Engine(items, volume, [], [],
            header[3], header[4], header[5], 0, false, "skipv0");
        return (items, router);
    }

    static int Distance(Item from, Item to, int top)
    {
        if (from.X == to.X)
            return Math.Abs(from.Y - to.Y);
        int middle = Math.Abs(from.Y) + Math.Abs(to.Y);
        int horizontal = Math.Abs(from.X - to.X);
        if (Math.Min(from.Y, to.Y) < 0 && Math.Max(from.Y, to.Y) > 0)
            return horizontal + middle;
        int border = from.Y < 0 ? 50 : top;
        return horizontal + Math.Min(middle, 2 * border - middle);
    }

    static long Cost(List<List<int>> routes, Item[] items, int top)
    {
        long cost = 0;
        foreach (var route in routes)
        {
            Item previous = default;
            foreach (int index in route)
            {
                Item next = items[index];
                cost += Distance(previous, next, top);
                previous = next;
            }
            cost += Distance(previous, default, top);
        }
        return cost;
    }

    static List<Batch> ReadPhase(string line)
    {
        using var document = JsonDocument.Parse(line);
        var batches = new List<Batch>();
        foreach (var batch in document.RootElement.EnumerateArray())
            batches.Add(new Batch(batch[0].Deserialize<List<int>>()!,
                batch[1].Deserialize<List<List<int>>>()!));
        return batches;
    }

    static Dictionary<int, List<List<int>>> ByZone(Batch batch, Item[] items, string context)
    {
        var groups = new Dictionary<int, List<List<int>>>();
        foreach (var route in batch.Routes)
        {
            if (route.Count == 0)
                continue;
            int zone = items[route[0]].Zone;
            Check(route.All(index => items[index].Zone == zone), $"Mixed zones in {context}");
            if (!groups.TryGetValue(zone, out var group))
                groups.Add(zone, group = []);
            group.Add(route);
        }
        return groups;
    }

    static List<Batch> ChoosePhase(List<Batch> control, List<Batch>? alternate, Item[] items,
        Engine? router, Totals totals, string context)
    {
        var alternatives = alternate?.ToDictionary(batch => batch.Orders.Min());
        Check(alternatives is null || alternatives.Count == control.Count,
            $"Different batch counts in {context}");
        var selected = new List<Batch>(control.Count);
        int top = router is null ? 49 : 50;
        foreach (var batch in control)
        {
            var controlGroups = ByZone(batch, items, context);
            Dictionary<int, List<List<int>>>? alternateGroups = null;
            if (alternatives is not null)
            {
                int firstOrder = batch.Orders.Min();
                if (!alternatives.Remove(firstOrder, out var other) ||
                    !batch.Orders.Order().SequenceEqual(other.Orders.Order()))
                    throw new InvalidDataException($"Different orders for batch {firstOrder} in {context}");
                alternateGroups = ByZone(other, items, context);
                Check(alternateGroups.Count == controlGroups.Count, $"Different zones in {context}");
            }
            var output = new List<List<int>>();
            foreach (var (zone, controlRoutes) in controlGroups)
            {
                var stops = controlRoutes.SelectMany(route => route).ToList();
                List<List<int>> otherRoutes;
                if (alternateGroups is null)
                    otherRoutes = router!.RouteFixedGroup(stops);
                else
                {
                    if (!alternateGroups.TryGetValue(zone, out var savedRoutes))
                        throw new InvalidDataException($"Missing zone {zone} in {context}");
                    otherRoutes = savedRoutes;
                }
                Check(stops.Order().SequenceEqual(otherRoutes.SelectMany(route => route).Order()),
                    $"Different items for batch {batch.Orders.Min()}, zone {zone} in {context}");

                long controlCost = Cost(controlRoutes, items, top);
                long alternativeCost = Cost(otherRoutes, items, top);
                bool replace = alternativeCost < controlCost;
                bool additionalCarts = replace && otherRoutes.Count > controlRoutes.Count;
                totals.Control += controlCost;
                totals.Alternative += alternativeCost;
                totals.Fleet += Math.Min(controlCost, alternativeCost);
                totals.Groups++;
                if (replace)
                    totals.Replaced++;
                if (additionalCarts)
                    totals.ReplacementMoreCarts++;
                if (additionalCarts || (controlCost < alternativeCost && controlRoutes.Count > otherRoutes.Count))
                    totals.WinnerMoreCarts++;
                output.AddRange(replace ? otherRoutes : controlRoutes);
            }
            selected.Add(new Batch(batch.Orders, output));
        }
        return selected;
    }

    static Totals Transform(string stem, string controlPath, JsonElement control, string output,
        string? alternatePath = null, JsonElement alternate = default)
    {
        bool multi = alternatePath is not null;
        int phases = multi ? 101 : 1;
        var (items, router) = ReadInput(stem, multi);
        using var source = File.OpenText(controlPath);
        using var alternative = multi ? File.OpenText(alternatePath!) : null;
        string partial = output + ".partial";
        var totals = new Totals();
        var controlCosts = control.GetProperty("phase_costs");
        var alternateCosts = multi ? alternate.GetProperty("phase_costs") : default;
        Check(controlCosts.GetArrayLength() == phases && (!multi || alternateCosts.GetArrayLength() == phases),
            $"Unexpected number of phase costs in {stem}");
        using (var destination = new StreamWriter(partial))
        {
            for (int phase = 0; phase < phases; phase++)
            {
                string context = $"{stem}, phase {phase + 1}";
                string controlLine = source.ReadLine() ?? throw new InvalidDataException($"Missing {context}");
                var alternateBatches = alternative is null ? null : ReadPhase(alternative.ReadLine()
                    ?? throw new InvalidDataException($"Missing alternative for {context}"));
                long priorControl = totals.Control, priorAlternative = totals.Alternative;
                var selected = ChoosePhase(ReadPhase(controlLine), alternateBatches, items, router, totals, context);
                Check(totals.Control - priorControl == controlCosts[phase].GetInt64()
                    && (!multi || totals.Alternative - priorAlternative == alternateCosts[phase].GetInt64()),
                    $"Recalculated cost differs from saved cost in {context}");
                destination.WriteLine(JsonSerializer.Serialize(selected.Select(batch =>
                    new object[] { batch.Orders, batch.Routes })));
            }
            Check(source.ReadLine() is null && alternative?.ReadLine() is null, $"Extra phases in {stem}");
            Check(totals.Control == control.GetProperty("total_cost").GetInt64()
                && (!multi || totals.Alternative == alternate.GetProperty("total_cost").GetInt64()),
                $"Recalculated total differs from saved cost in {stem}");
        }
        File.Move(partial, output, overwrite: true);
        return totals;
    }

    static string CsvRow(string name, string scenario, int id, Totals totals, JsonElement candidate)
    {
        long f1 = candidate.GetProperty("total_cost").GetInt64();
        return FormattableString.Invariant(
            $"{name},{scenario},{id},{totals.Control},{totals.Alternative},{totals.Fleet},{f1},{totals.Groups},{totals.Replaced},{totals.WinnerMoreCarts},{totals.ReplacementMoreCarts}");
    }

    static string Single(string name, int id, string outputDirectory)
    {
        string stem = $"{name}-1-{id}";
        string original = Path.Combine("reference", stem);
        string audit = Path.Combine("reference", "audit", stem);
        using var reference = OpenJson((name == "large-fewzones" ? audit : original) + ".json");
        using var candidate = OpenJson(Path.Combine("008-single", stem + ".json"));
        var control = reference.RootElement;
        string routePath = name == "large-fewzones" && !control.GetProperty("same_raw").GetBoolean()
            ? audit : original;
        Check(control.GetProperty("sha256").GetString() == candidate.RootElement.GetProperty("sha256").GetString(),
            $"Different input hashes for {stem}");
        var totals = Transform(stem, routePath + ".jsonl", control, Path.Combine(outputDirectory, stem + ".jsonl"));
        return CsvRow(name, "single", id, totals, candidate.RootElement);
    }

    static string Multi(string name, int seed, string outputDirectory)
    {
        string key = $"{name}-{seed}";
        string root = Path.Combine("013-multi", key);
        string certified = root + "-101-certskipv0";
        using var pair = OpenJson(root + ".pair");
        using var alternative = OpenJson(certified + ".json");
        var row = pair.RootElement;
        var control = row.GetProperty("control");
        var candidate = row.GetProperty("candidate");
        Check(!row.GetProperty("certified").GetBoolean() &&
            control.GetProperty("algorithm").GetString() == "Soft+CVRP" &&
            control.GetProperty("sha256").GetString() == alternative.RootElement.GetProperty("sha256").GetString() &&
            control.GetProperty("sha256").GetString() == candidate.GetProperty("sha256").GetString(),
            $"Unexpected control in {key}");
        string stem = "m-" + key;
        var totals = Transform(stem, root + "-101-cvrp.jsonl", control, Path.Combine(outputDirectory, stem + ".jsonl"),
            certified + ".jsonl", alternative.RootElement);
        return CsvRow(name, "multi", seed, totals, candidate);
    }

    static void Main(string[] args)
    {
        Check(args.Length == 2, "Supply the output CSV path and the directory for JSONL routes.");
        Directory.CreateDirectory(args[1]);
        var results = new List<string>
        {
            "class,scenario,id,control,alternative,fleet,f1,groups,groups_replaced,groups_winner_more_carts,groups_replaced_more_carts"
        };
        foreach (string name in SingleClasses)
            for (int index = 0; index < 5; index++)
                results.Add(Single(name, index, args[1]));
        foreach (string name in MultiClasses)
            for (int seed = 20261219; seed <= 20261223; seed++)
                results.Add(Multi(name, seed, args[1]));
        File.WriteAllLines(args[0], results);
        Console.WriteLine($"Wrote {results.Count - 1} records to {args[0]}");
    }
}
