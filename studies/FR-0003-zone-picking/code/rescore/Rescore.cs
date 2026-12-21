#nullable enable
using System.Globalization;
using System.Runtime.InteropServices;
using System.Text.Json;

sealed partial class Engine
{
    public long RecomputeSingleBound(List<Batch> batches)
    {
        Lower = 0;
        Certify(batches);
        return Lower;
    }
}

static class Rescore
{
    static readonly string[] SingleClasses =
    [
        "medium", "medium-longbatch", "medium-fewzones", "medium-fewerzones",
        "large", "large-longbatch", "large-fewzones", "large-fewerzones"
    ];

    readonly record struct Scores(long Cost, long Symmetric, long TwoStopSaving, long Lower);

    static JsonDocument OpenJson(string path)
    {
        using var stream = File.OpenRead(path);
        return JsonDocument.Parse(stream);
    }

    static void Check(bool condition, string message)
    {
        if (!condition)
            throw new InvalidDataException(message);
    }

    static Item[] ReadItems(string stem, bool multi, out int[] header)
    {
        string path = Path.Combine("data", stem + ".bin");
        using var reader = new BinaryReader(File.OpenRead(path));
        header = new int[8];
        for (int i = 0; i < header.Length; i++)
            header[i] = reader.ReadInt32();
        Check(BitConverter.IsLittleEndian && header.All(value => value >= 0), path);
        Check((header[6] > 0) == multi, $"Unexpected input mode in {path}");
        reader.BaseStream.Position += 4L * (header[0] + (long)header[2]);
        var items = new Item[checked(header[1] + header[6])];
        reader.BaseStream.ReadExactly(MemoryMarshal.AsBytes(items.AsSpan()));
        return items;
    }

    // Reproduce verify.distance with the original upper boundary.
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

    static Scores ScoreRoutes(Item[] items, string routePath, JsonElement report,
        bool multi, bool measureReversal = false, Engine? certificate = null)
    {
        int phases = multi ? 101 : 1;
        int top = multi ? 49 : 50;
        var savedCosts = report.GetProperty("phase_costs");
        Check(report.GetProperty("feasible").GetBoolean() && savedCosts.GetArrayLength() == phases,
            $"Unexpected metadata in {routePath}");

        long cost = 0, symmetricCorrection = 0, twoStopSaving = 0, lower = 0;
        int phase = 0;
        foreach (string line in File.ReadLines(routePath))
        {
            Check(phase < phases, $"Too many phases in {routePath}");
            using var document = JsonDocument.Parse(line);
            List<Batch>? batches = certificate is null ? null : [];
            long phaseCost = 0;
            foreach (var batch in document.RootElement.EnumerateArray())
            {
                List<List<int>>? routes = certificate is null ? null : [];
                foreach (var route in batch[1].EnumerateArray())
                {
                    int count = route.GetArrayLength();
                    if (count == 0)
                        continue;
                    List<int>? stops = certificate is null ? null : new(count);
                    Item first = items[route[0].GetInt32()];
                    Item previous = default; // Depot at row and aisle zero.
                    int routeCost = 0;
                    foreach (var stop in route.EnumerateArray())
                    {
                        int index = stop.GetInt32();
                        Item next = items[index];
                        routeCost += Distance(previous, next, top);
                        previous = next;
                        stops?.Add(index);
                    }
                    routeCost += Distance(previous, default, top);
                    phaseCost += routeCost;
                    if (multi && first.Y == -50 && first.X != 0)
                        symmetricCorrection += 2;
                    if (measureReversal && count == 2)
                    {
                        int reversed = Distance(default, previous, top)
                            + Distance(previous, first, top) + Distance(first, default, top);
                        twoStopSaving += Math.Max(0, routeCost - reversed);
                    }
                    if (stops is not null)
                        routes!.Add(stops);
                }
                if (routes is not null)
                    batches!.Add(new Batch([], routes));
            }
            long expected = savedCosts[phase].GetInt64();
            Check(phaseCost == expected,
                $"{routePath} phase {phase + 1}: calculated {phaseCost}, expected {expected}");
            if (batches is not null)
            {
                lower = certificate!.RecomputeSingleBound(batches);
                Check(lower > 0 && lower <= phaseCost, $"Invalid routing bound in {routePath}");
            }
            cost += phaseCost;
            phase++;
        }
        Check(phase == phases && cost == report.GetProperty("total_cost").GetInt64(),
            $"Incorrect phase count or total cost in {routePath}");
        return new Scores(cost, cost + symmetricCorrection, twoStopSaving, lower);
    }

    static string Single(string name, int index)
    {
        string stem = $"{name}-1-{index}";
        string referencePath = Path.Combine("reference", stem);
        using var original = OpenJson(referencePath + ".json");
        using var audit = name == "large-fewzones"
            ? OpenJson(Path.Combine("reference", "audit", stem + ".json")) : null;
        using var candidateDocument = OpenJson(Path.Combine("008-single", stem + ".json"));
        var reference = audit?.RootElement ?? original.RootElement;
        var candidate = candidateDocument.RootElement;
        Check(reference.GetProperty("sha256").GetString() == original.RootElement.GetProperty("sha256").GetString()
            && reference.GetProperty("sha256").GetString() == candidate.GetProperty("sha256").GetString(),
            $"Mismatched input hashes in {stem}");
        if (audit is not null && !reference.GetProperty("same_raw").GetBoolean())
            referencePath = Path.Combine("reference", "audit", stem);
        string candidatePath = candidate.GetProperty("output").GetString()!.Replace('\\', '/');
        var items = ReadItems(stem, multi: false, out var header);
        var engine = new Engine(items, [], [], [], header[3], header[4], header[5], 0, false, "certskipv0");
        var baseline = ScoreRoutes(items, referencePath + ".jsonl", reference, multi: false, certificate: engine);
        var proposed = ScoreRoutes(items, candidatePath, candidate, multi: false);
        return FormattableString.Invariant(
            $"{name},single,{index},{baseline.Lower},{baseline.Cost},{proposed.Cost},,,");
    }

    static (string Row, bool Cvrp) Multi(string path)
    {
        string stem = Path.GetFileNameWithoutExtension(path);
        using var pair = OpenJson(path);
        var row = pair.RootElement;
        string name = row.GetProperty("name").GetString()!;
        int seed = row.GetProperty("seed").GetInt32();
        var reference = row.GetProperty("control");
        var candidate = row.GetProperty("candidate");
        bool cvrp = !row.GetProperty("certified").GetBoolean();
        string referenceMethod = cvrp ? "cvrp" : "certskipv0";
        string candidateMethod = candidate.GetProperty("algorithm").GetString()!;
        Check(stem == $"{name}-{seed}" && candidateMethod == row.GetProperty("policy").GetString()
            && reference.GetProperty("algorithm").GetString() == (cvrp ? "Soft+CVRP" : referenceMethod)
            && reference.GetProperty("sha256").GetString() == candidate.GetProperty("sha256").GetString(),
            $"Mismatched pair metadata in {path}");
        string prefix = Path.Combine(Path.GetDirectoryName(path)!, stem + "-101-");
        var items = ReadItems("m-" + stem, multi: true, out _);
        var baseline = ScoreRoutes(items, prefix + referenceMethod + ".jsonl", reference,
            multi: true, measureReversal: cvrp);
        var proposed = ScoreRoutes(items, prefix + candidateMethod + ".jsonl", candidate, multi: true);
        long lower = row.GetProperty("reference_lower").GetInt64();
        Check(lower > 0 && lower <= baseline.Cost &&
            row.GetProperty("comparison").GetInt64() == (cvrp ? baseline.Cost : lower),
            $"Unexpected comparison in {path}");
        string saving = cvrp ? baseline.TwoStopSaving.ToString(CultureInfo.InvariantCulture) : "";
        return (FormattableString.Invariant(
            $"{name},multi,{seed},{lower},{baseline.Cost},{proposed.Cost},{baseline.Symmetric},{proposed.Symmetric},{saving}"),
            cvrp);
    }

    static void Main(string[] args)
    {
        Check(args.Length == 1, "Run from F1 and supply one output CSV path.");
        var lines = new List<string>
        {
            "class,scenario,id,lower,reference,candidate,symmetric_ref,symmetric_f1,two_stop_saving"
        };
        foreach (string name in SingleClasses)
            for (int index = 0; index < 5; index++)
                lines.Add(Single(name, index));

        string[] paths = Directory.GetFiles("013-multi", "*.pair");
        Check(paths.Length == 30, $"Expected 30 multi-phase pairs, found {paths.Length}");
        int cvrp = 0;
        foreach (string path in paths.Order(StringComparer.Ordinal))
        {
            var result = Multi(path);
            lines.Add(result.Row);
            if (result.Cvrp)
                cvrp++;
        }
        Check(cvrp == 10, $"Expected 10 CVRP controls, found {cvrp}");
        File.WriteAllLines(args[0], lines);
        Console.WriteLine($"Wrote {lines.Count - 1} records to {args[0]}");
    }
}
