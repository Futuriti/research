[English](README.md) · **Polski**

# Przeliczenie kosztów zapisanych tras

Uruchom w `code/` po wykonaniu [obu eksperymentów](../README.pl.md) z zestawem .NET 11 SDK. Katalogi `reference/`, `reference/audit/`, `008-single/`, `013-multi/` i `data/` muszą zawierać zapisane pliki eksperymentu.

```powershell
$env:DOTNET_PROCESSOR_COUNT = '1'
dotnet build rescore -c Release -m:1 -o tmp/rescore -p:NuGetAudit=false
dotnet tmp/rescore/Rescore.dll tmp/rescore.csv
```

CSV zawiera 40 par jednofazowych i 30 wielofazowych. Pole `class` wskazuje klasę instancji, `scenario` oznacza typ przebiegu, a `id` zawiera indeks lub ziarno losowania. Narzędzie przelicza koszt obu zapisanych tras każdej fazy i porównuje wynik z plikiem JSON eksperymentu. Dopuszczalność tras sprawdź za pomocą `verify.py`.

- `lower` to dolna granica v10 dla zapisanego przydziału kontroli. Narzędzie przelicza ją dla przebiegów jednofazowych z górną granicą w wierszu 50. Dla przebiegów wielofazowych odczytuje zapisane pole `reference_lower` dla przydziału FDGA-Soft.
- `reference` i `candidate` to oryginalne koszty zapisanych tras. W przebiegach wielofazowych kontrola korzysta z CVRP dla 10 par i z `certskipv0` dla 20 par.
- `symmetric_ref` i `symmetric_f1` doliczają dwie jednostki za każdy wyjazd do wiersza −50 w przebiegach wielofazowych. Pola są puste dla przebiegów jednofazowych.
- `two_stop_saving` to suma dodatnich oszczędności z odwrócenia osobnych tras po dokładnie dwie sztuki przy oryginalnym koszcie wielofazowym. Pole zawiera wartości dla 10 kontroli CVRP.
