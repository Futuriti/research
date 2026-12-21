[English](README.md) · **Polski**

# Zatrzymanie i poprawa tras w jednej fazie

Test korzysta z pięciu wcześniejszych plików w każdej klasie M, M250, M10 i M3. Generuje też po jednej instancji M dla każdego ziarna od 20270101 do 20270112. Dla każdego ziarna uruchamia generator losowy od początku. Wszystkie metody korzystają z tego samego pliku danej instancji. Obie próby pozwalają wyznaczyć osobne oszacowania dla benchmarku i dla danych syntetycznych z niezależnymi ziarnami. [Generator instancji i zależności](../README.pl.md) · [Wyniki](../../results/trim.csv)

| Wariant w CSV | Metoda |
|---|---|
| `skip_fill_cvrp` | FDGA-Skip wypełnia ostatnią partię do limitu zamówień. Oryginalny program CVRP wyznacza trasy z uwzględnieniem pojemności wózka. |
| `skip_stop_cvrp` | Ten sam FDGA-Skip kończy po pierwszym pełnym zamówieniu, które pozwala osiągnąć wymagane minimum sztuk. Następnie działa ten sam program CVRP. |
| `skip_stop_f1_route` | Przydział pozostaje ten sam. Zamrożony kod F1 buduje trasy przez wstawianie sztuk i lokalną poprawę tras. |
| `skip_stop_f1_repack` | F1 wyznacza trasy dla tego samego przydziału i dwa razy uruchamia Repack. Krok Exchange jest wyłączony. Repack może przenosić sztuki między trasami. |
| `skip_stop_f1_exchange_repack` | F1 wyznacza trasy dla tego samego przydziału, uruchamia Repack, dwa przebiegi Exchange i ponownie Repack. Exchange może wymienić zamówienia o tej samej liczbie sztuk lub zmienić źródło pobrania. |
| `f1_original` | Zamrożony wariant F1. Dla M3 obliczamy `skipx2v0` i `edge24x2v18`. Dla pozostałych klas obliczamy `edge24x2v0`. |
| `f1_no_exchange` | Ten sam wariant F1 z wyłączonym Exchange i dwoma wywołaniami Repack. |
| `f1_no_exchange_no_repack` | Ten sam wariant F1 z wyłączonym Exchange i oboma wywołaniami Repack. Zachowuje oryginalną ocenę zamówień, w tym koszt objętości w M3 dla `edge24x2v18`. |

Porównaj pierwsze dwa warianty, aby zmierzyć efekt zatrzymania przy tym samym trasowaniu CVRP. Porównaj kolejne trzy kroki, aby zmierzyć efekty trasowania, Repack i Exchange na skróconym przydziale. Porównuj warianty F1 w obrębie tej samej wartości `f1_branch`. Dla M3 wcześniejsza reguła wybiera niższy zweryfikowany wynik spośród dwóch oryginalnych wariantów. Wynik porównania Exchange obejmuje wpływ drugiego Repack na trasy po wymianie. Obie strony każdego porównania Exchange korzystają z dwóch wywołań Repack.

Program sprawdza wspólny początek przydziału FDGA-Skip, warunek zatrzymania oraz zgodność zamówień i sztuk przy zmianie samego trasowania. Osobny walidator Pythona sprawdza każdą końcową trasę. Program porównuje także skróty danych, długości tras i liczby sztuk z [wcześniejszymi wynikami jednofazowymi](../../results/single.csv). CSV zawiera osobny wiersz dla każdego przebiegu. `cost` oznacza sumę długości tras. `quota`, `items`, `excess_items` i `cost_per_item` pokazują wpływ różnej liczby pobranych sztuk. `solver_peak_bytes` oznacza szczytową pamięć procesu C# i pomija pamięć CVRP w Pythonie. `seconds` to suma czasów przydziału i trasowania, w tym CVRP tam, gdzie go użyto. Pomiar pomija walidację.

Uruchom z `code/` w tej samej sesji PowerShell po teście jednofazowym. Zachowaj odtworzone wejścia w `data/` oraz dołączony `../results/single.csv`. Dla każdego przebiegu wybierz nowy folder roboczy. Program buduje w nim kopie kodu odniesienia i F1.

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
& $py trim/run.py --work tmp/trim2 --output tmp/trim.csv
```

Po sprawdzeniu wszystkich 271 rozwiązań program zapisuje `tmp/trim.csv`. Nowe dane, przydziały, pliki tras i roboczy CSV trafiają do folderu pracy. CSV zawiera skróty danych i tras. Aby ponownie sprawdzić trasę, przekaż plik danych i plik z kolumny `route_file` do `verify.py`.

## Rozszerzenie na M250, M10 i M3

Rozszerzenie generuje po 12 nowych instancji w każdej klasie. Na wszystkich 36 instancjach uruchamia te same warianty i kontrole. Dla każdej klasy i każdego ziarna od 20270101 do 20270112 uruchamia generator losowy od początku. Klasy z tym samym ziarnem mogą współdzielić część danych. Na przykład każda nowa para M i M250 różni się tylko limitem partii wynoszącym 50 lub 250 zamówień. Porównuj metody w obrębie instancji i podawaj wyniki osobno dla każdej klasy. Przy porównaniu całej polityki w M3 wybierz niższy łączny dystans spośród obu pełnych wariantów F1. [Wyniki rozszerzenia](../../results/extension.csv)

Uruchom z `code/` w tym samym środowisku Pythona i wybierz nowy folder roboczy. Rozszerzenie generuje wejścia lokalnie.

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONHASHSEED = '1'
& $py -B trim/run.py --extend --work tmp/trim3 --output tmp/extension.csv
```

Po sprawdzeniu wszystkich 324 rozwiązań program zapisuje `tmp/extension.csv`. Plik ma te same kolumny co `trim.csv`.
