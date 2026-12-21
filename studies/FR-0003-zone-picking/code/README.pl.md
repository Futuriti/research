[English](README.md) · **Polski**

# Odtwórz eksperymenty F1 z grupowania zamówień

Pakiet zawiera skrypty eksperymentów, cztery wersje kodu solvera, generatory danych syntetycznych i walidator tras. Odtwarza 40 par jednofazowych i 30 wielofazowych. Pracuj w katalogu `code/` pełnej kopii pakietu z prawem zapisu. [Artykuł](../paper/paper.pdf) · [Wyniki i definicje pól](../results/README.pl.md)

## Środowisko

Użyj 64-bitowego Windows, PowerShell 7.4 lub nowszego, Pythona 3.14.3 i .NET SDK 11.0.101. Skrypty Pythona odczytują szczyt pamięci procesu z Windows. Wykonaj polecenia z katalogu `code/` w jednej sesji PowerShell. Uruchamiaj po jednym zadaniu. Duże przebiegi wielofazowe mogą trwać kilka godzin.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:DOTNET_PROCESSOR_COUNT = '1'
$env:PYTHONHASHSEED = '1'
$env:PYTHONUTF8 = '1'
$env:PYTHONPATH = Join-Path $PWD 'sources/gs'
$env:DOTNET_CLI_HOME = Join-Path $PWD '.dotnet'
$env:DOTNET_CLI_TELEMETRY_OPTOUT = '1'

python -m venv .venv
$py = Join-Path $PWD '.venv/Scripts/python.exe'
& $py -m pip install -r requirements.txt
& $py -m pip check
New-Item -ItemType Directory -Force data,tmp | Out-Null
```

W pierwotnym pomiarze użyliśmy protobuf 7.37.1. Powyższa konfiguracja przypina protobuf 6.33.1 zgodnie z zależnością OR-Tools i wygenerowanymi definicjami. Porównaj odtworzone koszty oraz skróty danych z dołączonymi plikami CSV. Trasy wyznacza OR-Tools. Instalacja Gurobi jest zbędna.

## Eksperyment jednofazowy

```powershell
dotnet build reference/code -c Release -m:1 -o tmp/ref -p:NuGetAudit=false
dotnet build reference/lazy -c Release -m:1 -o tmp/lazy -p:NuGetAudit=false
dotnet build 007-indeks/v6 -c Release -m:1 -o tmp/v6 -p:NuGetAudit=false

& $py baseline.py medium medium-longbatch medium-fewzones medium-fewerzones large large-longbatch
if (@(0..4 | Where-Object { !(Test-Path "data/large-fewzones-1-$_.bin") }).Count) {
    & $py single.py 1 5 large-fewzones
}
& $py -c "from pathlib import Path; from baseline import run; run(Path('data/large-fewzones-1-0.bin'), 'fullraw'); run(Path('data/large-fewzones-1-1.bin'), 'fullraw')"
& $py baseline_lazy.py large-fewzones large-fewerzones
& $py audit.py large-fewzones
& $py test_single.py
& $py report_single.py --check
```

Kontrola stosuje wariant Skip dla klas medium i szybki algorytm zachłanny oparty na odległości (FDGA) dla klas large. Wersja lazy FDGA obsługuje indeksy 2–4 w `large-fewzones` i 0–4 w `large-fewerzones`. Kontrola DGA odtwarza oryginalną kolejność sztuk przekazywanych do solvera tras z ograniczeniem pojemności dla `large-fewzones`. Ziarno skrótu ustala kolejność elementów w zbiorze Pythona w tej kontroli. Raport jednofazowy używa wyniku kontroli DGA dla tej klasy. Aby porównać obie implementacje Skip dla klas medium, uruchom dodatkową kontrolę.

```powershell
& $py audit.py medium medium-longbatch medium-fewzones medium-fewerzones
```

Dla każdej klasy z trzema strefami skrypt kandydata uruchamia oba zamrożone warianty. Wybiera niższy zweryfikowany koszt i sumuje czas obu prób. Niezależny walidator sprawdza wygenerowane dane i pliki tras przed zapisaniem pary w raporcie.

## Eksperyment wielofazowy

```powershell
dotnet build 013-multi/v10 -c Release -m:1 -o tmp/v10 -p:NuGetAudit=false
$policy = Get-Content 013-multi/policy.json -Raw | ConvertFrom-Json
foreach ($name in $policy.PSObject.Properties.Name) {
    & $py test_multi.py 013-multi v10 $name ($policy.$name)
}
& $py report_multi.py --check
```

Skrypt stosuje wariant z [zamrożonej reguły](013-multi/policy.json) i uruchamia każdą klasę dla ziaren 20261219–20261223 przez 101 faz. Pierwsza faza używa zapasu początkowego. W każdej ze 100 kolejnych faz dana metoda otrzymuje tyle sztuk, ile pobrała w poprzedniej fazie. Skrypt używa dolnej granicy kosztu tras dla przydziału FDGA-Soft, gdy koszt kandydata wynosi najwyżej 99% tej granicy. W pozostałych przypadkach wyznacza trasy kontrolne z ograniczeniem pojemności.

Po walidacji tras możesz powtórzyć obliczenie granicy na zapisanych przydziałach kontrolnych za pomocą zamrożonego kodu v10. Narzędzie używa gotowego wyboru zamówień i sztuk. Porównuje wynik każdej fazy oraz sumę z zapisanymi wartościami.

```powershell
dotnet build replay -c Release -m:1 -o tmp/replay -p:NuGetAudit=false
dotnet tmp/replay/Replay.dll
```

## Wyniki i wznowienie

- Sprawdź, czy `008-single/pairs.csv` ma 40 wierszy danych, a `013-multi/pairs.csv` ma 30. Porównaj je według klasy i indeksu lub ziarna z [CSV dla jednej fazy](../results/single.csv) i [CSV dla wielu faz](../results/multi.csv). Użyj skrótów danych, sprawdzonych kosztów oraz liczby obsłużonych sztuk i zamówień z dostępnych pól. Czas, pamięć i ścieżki wygenerowanych plików mogą się różnić między przebiegami.
- Wznawiaj pracę z tym samym katalogiem danych i tymi samymi binarkami. Skrypty jednofazowe pomijają gotowe raporty JSON. Przy każdym raporcie zachowaj odpowiadający mu plik tras, a do kontroli DGA zachowaj `tmp/*.raw`. Jeśli po przerwaniu pozostały niepełne lub niespójne pliki, zacznij od czystej kopii. Skrypt `test_single.py` czeka na raporty odniesienia, dlatego najpierw ukończ przebieg kontroli.
- Skrypt wielofazowy używa gotowych raportów, gdy skróty danych, programu i tras zgadzają się z zapisanymi. Aby wznowić pracę, uruchom pętlę wielofazową z tym samym `tmp/v10/F1.dll`. Ponowna kompilacja może zmienić jego skrót. Jeśli się zmieni, uruchom eksperyment w czystej kopii z nowym katalogiem wyników.
- [Manifest jednej fazy](008-single/freeze.sha256) i [manifest wielu faz](013-multi/freeze.sha256) zawierają oryginalne skróty źródeł. Drugi zawiera także skrót pierwotnej biblioteki DLL. Zbuduj bibliotekę lokalnie.

## Źródła i licencje

Benchmark korzysta z danych syntetycznych z dołączonych generatorów. Wyniki odniesienia podają Grosz i Schnaars, arXiv:2611.24529, dodatki C i D. Dołączone moduły Pythona autorów obejmują pliki importowane przez kontrolę DGA z rewizji `e169a73d1f360a497f78d585b31f06e5d2c122a4`. Licencja MIT obejmuje moduły autorów i adaptacje benchmarku. [Publikacja](https://arxiv.org/abs/2611.24529) · [Kod autorów](https://github.com/puenka/multiphase-batching-heuristics/tree/e169a73d1f360a497f78d585b31f06e5d2c122a4) · [Licencja MIT](LICENSE-GS)

## Kontrola późniejszych dostaw

Po odtworzeniu wszystkich strumieni uruchom poniższe polecenie i porównaj wiersze z [wynikiem kontroli](../results/prefix.csv). Skrypt zmienia kopię danych w katalogu tymczasowym. Dla każdej klasy i obu wariantów zmienia kody produktów, współrzędne i strefy poza zakresem ujawnionym do końca piątej fazy. Zachowuje długości zamówień i identyfikatory. Wybiera ziarno 20261219. Porównuje skróty pierwszych pięciu wierszy tras po ujednoliceniu końców linii.

```powershell
& $py prefix_check.py
```

Program przed pierwszą fazą zna długości wszystkich zamówień i używa łącznej liczby zamówień do odtworzenia identyfikatorów przy rozstrzyganiu remisów. Ta kontrola nie wyklucza wpływu tych metadanych.

## Wpływ decyzji i napływu zamówień

Po głównym teście zachowaj dane, trasy i raporty. W tej samej sesji wykonaj [test zakończenia partii i wyłączeń kolejnych kroków](trim/README.pl.md), [przeliczenie granic i symetrycznych odległości](rescore/README.pl.md) oraz [porównanie tras dla różnych liczb wózków](fleet/README.pl.md). Każdą instrukcję zacznij w katalogu `code/`. Użyj zmiennej `$py` ustawionej na początku.

Poniższe polecenia sprawdzają napływ w M i M250. Tworzą kopie kodu v10 w katalogach roboczych. Nie włączaj optymalizacji Pythona, bo wyłączy część kontroli.

```powershell
& $py fixed_arrivals.py
& $py fixed_arrivals.py --endogenous
& $py fixed_arrivals.py --quota
& $py fixed_arrivals.py --exchange
& $py fixed_arrivals.py --endogenous --exchange
& $py fixed_arrivals.py --quota --exchange
& $py fixed_arrivals.py --quota --fill
& $py fixed_arrivals.py --wide
```

Każde polecenie zapisuje wynik w `tmp/<nazwa>/<nazwa>.csv`. Porównaj go z plikiem o tej samej nazwie w [wynikach](../results/README.pl.md). Sprawdź klasę, ziarno, wariant, skrót danych, koszt i liczniki. Czas może się różnić.

| Scenariusz | Napływ po każdej z pierwszych 100 faz | Warianty bez flagi `--exchange` |
|---|---|---|
| `fixed` | 2700 sztuk | Fill, Stop, F1 bez realokacji, F1 |
| `endogenous` | Tyle sztuk, ile pobrano | Stop, F1 bez realokacji. Fill i F1 są w [multi.csv](../results/multi.csv) |
| `quota` | 2500 sztuk | Stop, F1 |

Flaga `--exchange` dopisuje do nazwy scenariusza `_exchange` i uruchamia dwa warianty Stop. Oba wykonują jeden przebieg wymiany z pulą do 192 kandydatów na partię. Wariant `exchange_r` stosuje również do dwóch przebiegów realokacji. Te same ustawienia ma F1. W stałych scenariuszach program zmienia liczbę ujawnianych sztuk w solverze i walidatorze. Każdy przebieg obejmuje 101 faz.

Polecenie `--quota --fill` sprawdza dodatkowo wykonalność pełnych partii. Plik [quota_fill.csv](../results/quota_fill.csv) zawiera też próby, w których brakuje zamówień do kolejnej pełnej partii przed osiągnięciem minimum. W takiej próbie walidator ocenia tylko zakończone fazy. Skrypt nie uwzględnia klasy w porównaniu Fill przy tym napływie, jeśli choć jeden z 5 przebiegów zakończył się przed fazą 101.

Opcjonalnie `--class-name medium` lub `--class-name medium-longbatch` ogranicza obliczenia do jednej klasy i dopisuje jej nazwę do katalogu roboczego. Aby uzyskać pełny plik, połącz wiersze z obu klas z jednym nagłówkiem.

Flaga `--wide` uruchamia tylko M250 przy stałym napływie 2500 sztuk. Zmienia szerokość z 24 na 120. Porównaj `tmp/quota_wide/quota_wide.csv` z [quota_wide.csv](../results/quota_wide.csv). Użycie `--seeds` z listą ziaren ogranicza test do podanego podzbioru. Wtedy katalog ma przyrostek z pierwszym ziarnem.

Kod F1 jest na licencji MIT. [Warunki dla kodu i publikacji](../LICENSE.md).

