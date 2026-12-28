[English](README.md) · **Polski**

[FR-0004 · 1.0.0](../README.pl.md) · [DOI 10.5281/zenodo.25719181](https://doi.org/10.5281/zenodo.25719181)

# Jak sprawdzić trasy i obliczenia

## Co dokładnie sprawdzamy?

Porównanie obejmuje 40 plików o identyfikatorach 120–159. LG oznacza największą przerwę między odwiedzanymi miejscami w alejce, a RR oznacza najkrótszą trasę według podejścia Ratliffa i Rosenthala. Wariant aktywny uwzględnia miejsca wymagające dostawy. Wariant z popytem najpierw układa trasę dla wszystkich miejsc, z których pobiera się towar. Wyniki czterech wariantów po ponownym trasowaniu wynoszą 35 208, 35 430, 35 075 i 35 309 jednostek. Dla aktywnego LG najkorzystniejszy remis daje 34 939 wobec 34 254 dla planu wspólnego. Różnice wynoszą od 1 do 38 na plik.

W przykładzie nr 125 porównaj rerouted.routes w [125.json](../results/tie_runs/125.json) z routes w 125.json z [routes.zip](../results/routes.zip). W tablicach miejsca 212 i 213 mają indeksy 211 i 212. Pusty wiersz oznacza brak kursu.

Pierwsze obliczenia wspólne i trzy dodatkowe testy trwały łącznie 1997 s, a ponowne rozwiązanie jednego przypadku 119,24 s. Ustalenie terminów dla aktywnego LG zajęło 544,9 s. Są to sumy czasów wybranych etapów, bez ponownego trasowania i analizy remisów.

## Zakres weryfikacji

- [Wyniki wariantów](../results/policy_totals.csv) obejmują pierwsze zwrócone rozwiązania i osobną lokalną poprawę remisów dla aktywnego LG. Lokalne zmiany dają sprawdzalne ograniczenie górne. Nie dowodzą, że wyczerpaliśmy remisy.
- [Test remisów](../results/ties.csv) obejmuje wszystkie 40 plików. W każdym przypadku sprawdzamy ograniczenia, zgodność wizyt, koszt pierwszego etapu i granicę solvera. W katalogu `results/tie_runs/` są plany i logi. Suma czasów modeli remisów wyniosła 9 035 s. Dwa zadania mogły działać jednocześnie, po jednym wątku każde.
- W całym archiwum zweryfikowaliśmy 620 planów. Dla 94 plików solver potwierdza optimum numeryczne. [Luki pozostałych plików](../results/open_gaps.csv) opierają się na zapisanych dolnych oszacowaniach.
- [Kalibracja LG+](../results/overlap.csv) obejmuje wszystkie 17 wspólnych małych plików. W 12 przypadkach luki zgadzają się po zaokrągleniu. [Testy progów](../results/thresholds.csv) nie potwierdzają oryginalnego kodu autorów. Porównanie historyczne przenieśliśmy do suplementu. Nie mierzono czasu pracy w magazynie ani efektu wdrożenia.

Oczekiwane wyniki to 620 wykonalnych planów, 94 zgodne zapisy solvera oraz 40 wygranych w porównaniu z najlepszym remisem aktywnego LG. Skrypty odtwarzają koszty, a dowód numeryczny odczytują z logów.

Do świeżych obliczeń zainstaluj [zależności](../requirements.txt). Model zapasów jest w [model.py](model.py), a trasy wyznacza [routing.py](routing.py). [replay.py](replay.py) sprawdza zapisy bez użycia generatora modelu. Pełny test remisów może zająć kilka godzin.

## Odtworzenie

Pracuj w kopii katalogu badania. Skrypty odtwarzają i nadpisują tabele CSV w results/. Pierwsze wymaga tylko standardowej biblioteki Pythona 3.10+. Drugie sprawdza wszystkie kolejności w kontrprzykładzie. Przy kontroli nie włączaj optymalizacji Pythona wyłączającej asercje.

```powershell
python -B code/check.py
python -B code/example.py
python -B code/public_audit.py
python -B code/revision.py
python -B code/sensitivity.py
python -B code/audit_ties.py
```

Kontrola odtwarza 7500 cykli na oryginalnej macierzy, sprawdza udźwig, zapasy, wrażliwość na dostawy do rezerwy, remisy z sekcji 7 i oba etapy trasowania. Odczytuje wyniki solvera bez ponownego rozwiązywania modeli. Koszty JSON i granice solvera są w połówkach jednostki. CSV stosuje jednostki macierzy z wyjątkiem jawnych pól ticks. Numeracja slotów w trasach zaczyna się od zera, w trace i appendix_e od jednego. ID 120–159 obejmują 40 rzadkich przypadków. ID 570–579 to dziesięć porównań z odtworzoną metodą.

Kolejne próby wymagają SciPy 1.18.1 i NumPy. SCIP używa PySCIPOpt 6.4.0 i SCIP 10.1.1. Testowano w Pythonie 3.14.3. Ustaw po jednym wątku BLAS i OpenMP. Pliki trafiają do tmp, z wyjątkiem jawnie nazwanego tmp-123.json i odtworzenia trace przez trace.py. Dla osobnego testu na dziesięciu małych plikach użyj opcji --ties z kolejnymi ID od 570 do 579. Dla dowodów numerycznych użyj każdego ID z optimal.csv bez opcji ties. Inny komputer może nie zakończyć rozwiązywania przed limitem czasu.

```powershell
python -B code/recheck.py tmp-123.json
python -B code/scip123.py
python -B code/solve.py 526
python -B code/solve.py 578 --ties
python -B code/trace.py
```

Paczka zawiera model dokładny i kod kontroli. Dla większych prób heurystycznych odtwarza koszt z gotowych planów. Nie odtwarza całej historii przeszukiwania. Granice dla otwartych przypadków to dane pomocnicze. Paczka nie certyfikuje ich niezależnie.

Opcjonalna kontrola 238 wartości źródłowych wymaga utworzenia tmp/table3.csv przez figure.py przed kolejnym uruchomieniem public_audit.py. Odczyt rysunku 8 i tabeli 3 wymaga PyMuPDF i [manuskryptu autorów](https://purehost.bath.ac.uk/ws/portalfiles/portal/227399764/Inventory_routing_in_a_warehouse_The_storage_replenishment_routing_problem.pdf). Do ponownego odczytu rysunków E.11–E.28 pobierz też [dodatek](https://ars.els-cdn.com/content/image/1-s2.0-S0377221721010079-mmc1.pdf) jako mmc1.pdf. Użyj PyMuPDF, NumPy i SciPy. Nie dołączamy źródłowych PDF. Skład artykułu wymaga ReportLab 5.2.0 i licencjonowanych fontów Times New Roman. Ustaw FONT_DIR, jeżeli są poza folderem Fonts Windows.

```powershell
python -B code/figure.py paper.pdf
python -B code/appendix_e.py mmc1.pdf
python -B code/public_audit.py
python -B paper/build.py
python -B paper/build.py --supplement
```

Do porównania przyszłych wyników code/compare.py przyjmuje CSV z kolumnami path, sha256 i lgplus_cost dla wszystkich 320 dużych plików. Sprawdza sumy kontrolne i różnice w parach. Wcześniej trzeba ustalić zgodność metryk i wykonalności.

## Pełne przeliczenie porównania

Pierwszy blok kontroli używa biblioteki standardowej. Do świeżych obliczeń użyj [zależności](../requirements.txt) i jednego wątku na proces. Wykonaj poniższe polecenia w kopii paczki. Opcja --collect zastępuje zapis porównania, w tym czasy solvera. Inna wersja solvera może wybrać inne optimum pierwszego etapu. Skrypt thresholds.py przelicza dziesięć kombinacji reguł w każdej grupie. W kolumnie skip wartość 1 pomija pierwsze uzupełnianie, a w ceil wartość 1 oznacza zaokrąglenie w górę. Plik control_witness.csv zachowuje tylko pierwotną konwencję od cyklu 1.

```powershell
python -B code/sparse_lg.py
python -B code/sparse_lg.py --leftmost
python -B code/revision.py --collect
python -B code/order_experiment.py
python -B code/tie_search.py
python -B code/sensitivity.py --collect
python -B code/thresholds.py
python -B code/revision.py
```

Aby obliczyć najlepsze remisy dla ustalonej kolejności LG, uruchom poniższe polecenia w świeżej kopii paczki z zapisanymi wynikami pierwszego etapu. Dla ID 121, 130, 136–139 i 147 dodajemy ograniczenie dolne z modelu wspólnego i górne z wykonalnego planu po poprawkach lokalnych. Limit wynosi 10 800 s na plik. Program pomija istniejące pliki JSON w tmp/tie_runs. Status 0 oznacza optimum w tolerancji solvera. Sprawdź kolumny kosztów w tmp/ties.csv względem results/ties.csv. Czasy mogą się różnić.

```powershell
python -B code/exact_batch.py
python -B code/audit_ties.py --runs tmp/tie_runs
```

[Opis badania](../README.pl.md) · [Wyniki](../results/README.pl.md)
