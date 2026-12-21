[English](README.md) · **Polski**

# Porównanie tras wózków dla stałego przydziału

Uruchom w katalogu eksperymentu `code/` po odtworzeniu wyników według [głównej instrukcji](../README.pl.md). Użyj .NET 11 SDK i środowiska Python z NumPy.

```powershell
$env:DOTNET_PROCESSOR_COUNT = '1'
dotnet build fleet -c Release -m:1 -o tmp/fleet -p:NuGetAudit=false
dotnet tmp/fleet/Fleet.dll tmp/fleet.csv tmp/fleet-routes
& $py fleet/verify_fleet.py tmp/fleet.csv tmp/fleet-routes
```

W 15 przypadkach jednofazowych z klas M3, L10 i L3 narzędzie używa zapisanych zamówień, partii, stref i sztuk kontroli. Bierze sztuki w kolejności z zapisanych tras kontroli. Buduje trasy metodą z zamrożonej wersji v10 i dwukrotnie stosuje lokalne zmiany tras (`Repack`). Liczba wózków może się zmienić, a przydział sztuk jest stały. W dziesięciu przypadkach wielofazowych z klas M3 i L10 najpierw sprawdza, czy plany CVRP i `certskipv0` mają w każdej fazie ten sam przydział do partii i stref. Następnie porównuje ich zapisane trasy.

Narzędzie wybiera tańszy plan w każdej grupie partia–strefa według pierwotnego kosztu, z obniżką o dwie jednostki za wyjazd do wiersza −50 w przebiegach wielofazowych. Przy remisie zachowuje kontrolę CVRP. CSV podaje oryginalny koszt kontroli, koszt użycia alternatywy w każdej grupie, koszt wybranego połączenia i zapisany koszt F1. `groups_winner_more_carts` liczy wszystkie grupy, w których plan o niższym koszcie używa więcej wózków. `groups_replaced_more_carts` liczy przypadki, w których ten plan zastępuje też kontrolę. Skrypt w Pythonie używa `verify.py` do sprawdzenia wszystkich 25 zestawów tras z oryginalnymi wejściami i plikiem CSV.
