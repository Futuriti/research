[English](README.md) · **Polski**

# Optymalne trasy uzupełnień przy rzadkim popycie w magazynie

Czy warto planować terminy dostaw i trasy razem? Na 40 plikach z magazynem o 450 lokalizacjach wspólna optymalizacja daje najniższy koszt 34 254 w granicach tolerancji solvera. Porównujemy cztery reguły tworzenia kolejności. Każda z nich optymalizuje terminy, a potem ponownie wyznacza najkrótszą trasę dla wybranych wizyt.

| Sposób układania lokalizacji | Koszt po ponownym trasowaniu → model wspólny |
|---|---|
| LG, aktywne | 35 208 → 34 254 (−2,71%) |
| LG, z popytem | 35 430 → 34 254 (−3,32%) |
| RR, aktywne | 35 075 → 34 254 (−2,34%) |
| RR, z popytem | 35 309 → 34 254 (−2,99%) |

LG oznacza metodę największej przerwy. RR oznacza dokładną trasę w układzie alejek według podejścia Ratliffa i Rosenthala. Lokalizacje aktywne wymagają uzupełnienia w horyzoncie planu. Zbiór z popytem obejmuje każdą lokalizację z pobraniem. Ten drugi wariant odpowiada opisowi z sekcji 4 pracy źródłowej.

**Rozstrzyganie remisów zmienia wynik.** Tabela obejmuje po jednym rozwiązaniu optymalnym pierwszego etapu. Model wspólny wygrywa na 40 z 40 plików dla każdej reguły. Dla LG na aktywnych lokalizacjach wybór najkorzystniejszego harmonogramu obniża koszt z 35 208 do **34 939**. Przewaga modelu wspólnego wynosi 685 jednostek (1,96%), od 1 do 38 na plik.

Gdy dla każdego pliku wybierzemy po fakcie najtańszy z czterech planów, uzyskamy 34 780. Model wspólny oszczędza 526 jednostek (1,51%). Tylko dla LG na aktywnych lokalizacjach wyznaczyliśmy najlepszy remis. W pozostałych trzech wariantach użyliśmy po jednym harmonogramie zwróconym przez solver.

[Preprint](paper/SRRP-preprint.pdf) · [Suplement](paper/SRRP-supplement.pdf) · [Tekst](paper/manuscript.txt) · [Wszystkie pary](results/sensitivity.csv) · [Remisy](results/ties.csv) · [Koszty](results/instances.csv) · [Optima numeryczne](results/optimal.csv)

**FR-0004** · **Futuriti Research** · [Przemysław Lepiarz](https://orcid.org/0009-0005-2458-2994) · research@futuriti.pl · 2026-12-28 · Preprint 1.0.0

[DOI 10.5281/zenodo.25719181](https://doi.org/10.5281/zenodo.25719181) · [FR-0004-v1.0.0](https://github.com/Futuriti/research/tree/FR-0004-v1.0.0/studies/FR-0004-replenishment-routing) · [Kod](code/README.pl.md) · [Wyniki](results/README.pl.md) · [Wyniki badań](https://github.com/Futuriti/research/blob/main/README.pl.md)

Hexagon 2612.10386 · Oczekuje na decyzję moderatora

## Przykład ilustracyjny z małego pliku

1. W pliku i75-t03-09 pierwsza lokalizacja mieści 39 sztuk. Początkowo jest w niej 26. W kolejnych falach klienci potrzebują 13, 11 i 15 sztuk.
2. Po dwóch falach bez dostawy zostałyby 2 sztuki. Odtworzona metoda dostarcza 37 przed trzecią falą. Po ostatnim pobraniu zostają 24.
3. Wspólny plan dodaje 26 sztuk przed drugą falą. Po ostatnim pobraniu zostaje 13. Łączna droga po uwzględnieniu wszystkich lokalizacji spada z 1423 do 1399. Zmieniło się kilka decyzji, więc jednej wizycie nie można przypisać całej poprawy.

**Pilotaż w magazynie.** Zapisz stany, pojemności, dostępne dostawy, listy pobrań znane przed planowaniem, mapę i limity wózków. Porównaj plany dla tych samych fal. Mierz dystans, czas obsługi, braki i opóźnienia. Krótsza trasa sama nie dowodzi wzrostu wydajności.

## Co dokładnie minimalizujemy?

Przed każdą z 15 fal można napełnić wybrane lokalizacje do pełna. Wspólny model wybiera terminy i kolejność wizyt razem. Sprawdza zapas przed pobraniem, dostępność rezerwy, ładowność i długość każdej trasy. Odległość liczymy z macierzy w pliku bez dodatkowego czasu obsługi. Przeliczenie odległości na czas wymaga osobnego testu.

Po sprawdzeniu limitów w plikach wybraliśmy wszystkie 40 dużych przypadków z nominalnie 25 pozycjami na falę. Porównanie kolejności i najlepszych remisów dodaliśmy później. Nie znamy najlepszego wyniku po rozstrzygnięciu remisów we wszystkich czterech wariantach. Granice solvera dotyczą wyłącznie określonego modelu. Dowód w dodatku C pokazuje na przykładzie, że suma tras dla zagnieżdżonych grup wizyt może przeszacować minimum. Nie przesądza, w których testach wystąpił ten błąd.

Pierwsze obliczenia wspólne i trzy dodatkowe testy trwały łącznie 1997 s, a ponowne rozwiązanie jednego przypadku 119,24 s. Ustalenie terminów dla aktywnego LG zajęło 544,9 s. Są to sumy czasów wybranych etapów, bez ponownego trasowania i analizy remisów.

## Zakres weryfikacji

- [Wyniki wariantów](results/policy_totals.csv) obejmują pierwsze zwrócone rozwiązania i osobną lokalną poprawę remisów dla aktywnego LG. Lokalne zmiany dają sprawdzalne ograniczenie górne. Nie dowodzą, że wyczerpaliśmy remisy.
- [Test remisów](results/ties.csv) obejmuje wszystkie 40 plików. W każdym przypadku sprawdzamy ograniczenia, zgodność wizyt, koszt pierwszego etapu i granicę solvera. W katalogu `results/tie_runs/` są plany i logi. Suma czasów modeli remisów wyniosła 9 035 s. Dwa zadania mogły działać jednocześnie, po jednym wątku każde.
- W całym archiwum zweryfikowaliśmy 620 planów. Dla 94 plików solver potwierdza optimum numeryczne. [Luki pozostałych plików](results/open_gaps.csv) opierają się na zapisanych dolnych oszacowaniach.
- [Kalibracja LG+](results/overlap.csv) obejmuje wszystkie 17 wspólnych małych plików. W 12 przypadkach luki zgadzają się po zaokrągleniu. [Testy progów](results/thresholds.csv) nie potwierdzają oryginalnego kodu autorów. Porównanie historyczne przenieśliśmy do suplementu. Nie mierzono czasu pracy w magazynie ani efektu wdrożenia.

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

Pierwszy blok kontroli używa biblioteki standardowej. Do świeżych obliczeń użyj [zależności](requirements.txt) i jednego wątku na proces. Wykonaj poniższe polecenia w kopii paczki. Opcja --collect zastępuje zapis porównania, w tym czasy solvera. Inna wersja solvera może wybrać inne optimum pierwszego etapu. Skrypt thresholds.py przelicza dziesięć kombinacji reguł w każdej grupie. W kolumnie skip wartość 1 pomija pierwsze uzupełnianie, a w ceil wartość 1 oznacza zaokrąglenie w górę. Plik control_witness.csv zachowuje tylko pierwotną konwencję od cyklu 1.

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

## Udział AI

OpenAI Codex pomógł w implementacji, obliczeniach, weryfikacji i redakcji. Claude (Anthropic) recenzował kolejne wersje, prowadził obliczenia tym samym generatorem modeli i zaproponował hipotezę dotyczącą pierwszego cyklu, porównanie na 40 plikach, warianty kolejności oraz analizę remisów.

## Cytowanie i prawa

Çelik, M., Archetti, C. i Süral, H. (2021). [Dataset for “Inventory Routing in a Warehouse: The Storage Replenishment Routing Problem”](https://doi.org/10.15125/BATH-00976). University of Bath, v1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Archiwum danych bez zmian. Autorzy oryginału nie zatwierdzali tych wyników. [Artykuł źródłowy](https://doi.org/10.1016/j.ejor.2021.11.056).

Lepiarz, P. (2026). *Exact replenishment routing on a sparse warehouse benchmark*. Futuriti Research, FR-0004, preprint 1.0.0. [DOI 10.5281/zenodo.25719181](https://doi.org/10.5281/zenodo.25719181).

[Licencje](LICENSE.md) obejmują oryginalny kod na warunkach [MIT](LICENSES/MIT.txt) oraz tekst i własne wyniki na warunkach [CC BY 4.0](LICENSES/CC-BY-4.0.txt). [Metadane cytowania](CITATION.cff).
