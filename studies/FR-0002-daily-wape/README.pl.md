[English](README.md) · **Polski** · [Wszystkie prace](../../README.pl.md)

# Dzienny WAPE dla niesparowanych danych o sprzedaży i sumach
*Strata względem optimum dla jednej serii i wyniki badania danych z handlu detalicznego*

## Czy można prognozować sprzedaż świeżych produktów po wyczerpaniu zapasu na półce?

Błąd naszej prognozy był **o 6,76% niższy** od najlepszego wyniku ogólnego (Overall) z oryginalnej publikacji o FreshRetailNet-50K. Po ponownym dopasowaniu modelu bez danych o przyszłych rabatach błąd nadal był niższy od wyniku odniesienia.

| Siedmiodniowa prognoza sprzedaży | Średni dzienny błąd prognozy (WAPE) |
|---|---:|
| [Najlepszy wynik ogólny z tabeli 3](https://arxiv.org/html/2505.16319v6#S5.T3), TFT + TimesNet | 29,02% |
| Futuriti Research, prognoza ustalona przed oceną | **27,06%** |
| Różnica | **1,96 punktu procentowego mniej (poprawa o 6,76%)** |
| Dodatkowy test bez przyszłych rabatów | **27,74%** |

WAPE to ważony bezwzględny błąd procentowy. Aby go obliczyć, dodajemy bezwzględne różnice między prognozą a sprzedażą i dzielimy sumę błędów przez łączną sprzedaż. Liczyliśmy WAPE osobno dla każdego dnia i uśredniliśmy siedem wartości procentowych. Im niższy wynik, tym lepiej. Poprawę względną obliczyliśmy na podstawie wyniku przed zaokrągleniem.

Test obejmuje jeden tydzień i uwzględnia wyłącznie dni, w których dla danej pary sklep–produkt nie odnotowano braku zapasu. Do interpretacji opublikowanego wyniku użyliśmy publicznego kodu oceny autorów. Nie uruchomiliśmy ponownie ich modelu. Organizatorzy nie potwierdzili rekordu.

**Znaczenie rabatów.** Kupiec może składać zamówienie przed ustaleniem ostatecznych warunków promocji. W dodatkowym teście pominęliśmy wartości przyszłych rabatów, ale nadal użyliśmy dostarczonego wskaźnika aktywności i danych pogodowych. Nadal pozostaje pytanie, jak dobrze metoda działa, gdy ma do dyspozycji wyłącznie informacje dostępne w chwili zamówienia.

**FR-0002 · Wersja 1.0.0 · 2026-12-19**

[Przemysław Lepiarz](https://orcid.org/0009-0005-2458-2994) · Futuriti Research · [research@futuriti.pl](mailto:research@futuriti.pl)

[Artykuł](paper/F3-daily-WAPE.pdf) · [LaTeX](paper/main.tex) · [DOI 10.5281/zenodo.25429509](https://doi.org/10.5281/zenodo.25429509) · [Wyniki](results/README.pl.md) · [Kod](code/README.pl.md) · [Hexagon 2612.04471v1](https://hexagonmath.org/2612.04471v1) · Opublikowano

[Opublikowana wersja](https://github.com/Futuriti/research/tree/FR-0002-v1.0.0/studies/FR-0002-daily-wape) · [Sumy kontrolne plików](SHA256SUMS)

## Przykład zamówienia i wpływu błędu na wynik

1. Planista ma cztery opakowania sałatki zdatne do sprzedaży. Dzień wcześniej półka była pusta przez połowę godzin otwarcia. Gdyby na jutro przyjął wczorajszą sprzedaż pięciu opakowań, zamówiłby jedno opakowanie.
2. Załóżmy, że prognoza oparta na historii dostępności na półce wskazuje sprzedaż ośmiu opakowań. Przy tym samym czasie dostawy, bez zapasu bezpieczeństwa i bez dostawy w drodze planista zamówiłby cztery opakowania. Jeśli sprzeda się osiem, trzy dodatkowe opakowania pozwolą uniknąć utraty trzech sprzedaży. Jeśli sprzeda się tylko pięć, trzy pozostałe opakowania mogą się zepsuć.
3. Jak planista ma porównać prognozy między sklepami? Błąd o dwa opakowania w dniu z dziesięcioma sprzedanymi sztukami zakwalifikowanymi do oceny zwiększa wynik za ten dzień o 20 punktów procentowych. Przy sprzedaży 100 sztuk zwiększa go o dwa punkty. Gdy uśredniamy dzienne wartości procentowe, błąd o jedno opakowanie ma większy wpływ w dniu o niskiej sprzedaży.

Wielkości zamówień służą ilustracji. Benchmark wykorzystuje przeskalowane wartości sprzedaży i sprawdza trafność prognoz. Nie obejmuje symulacji zamówień ani strat towaru.

**Pilotaż.** Zapisuj harmonogram promocji i prognozę pogody w wersji dostępnej w chwili składania zamówienia. Dla każdego produktu i sklepu rejestruj sprzedaż, godziny braku zapasu, stan zapasu, zamówienia w drodze, czas dostawy i odpisy z tytułu strat. Losowo przydziel porównywalne sklepy do dwóch grup. W pierwszej stosuj obecną politykę zamawiania. W drugiej zachowaj te same reguły zamawiania i użyj nowej prognozy. Porównaj koszt odpisów na sklep i tydzień oraz marżę brutto. Monitoruj też dostępność na półce. W tych miarach uwzględnij dni z brakiem zapasu. Polityka, która szybciej opróżnia półki, może wypaść lepiej, gdy do oceny trafiają tylko dni z dostępnym towarem.

## Po co zachować daty?

Załóżmy, że zewnętrzny audytor otrzymuje wartości sprzedaży jednego produktu wynoszące 1, 3 i 3 oraz dzienne sumy sprzedaży sieci wynoszące 10, 100 i 100. Sieć udostępnia dwie poprawne i kompletne listy dla tych samych dni objętych oceną, ale usuwa powiązanie między nimi.

- Zwykła mediana wynosi 3. Jeśli sprzedaż jednej sztuki przypadła na dzień o niskiej sprzedaży sieci, prognoza 1 minimalizuje średni dzienny błąd. Prognoza 3 zwiększa go średnio o 5,33 punktu procentowego w ciągu tych trzech dni.
- Strata względem optimum (ang. *regret*) to dodatkowy błąd względem najlepszej stałej prognozy dla danego sparowania list. Prognoza 19/9 minimalizuje największą możliwą stratę wśród dopuszczalnych sparowań. W najgorszym przypadku strata wynosi wtedy 2,96 punktu. Prognoza przyjmuje wartości ciągłe przed zaokrągleniem zamówienia.
- Dwa skrajne dopuszczalne sparowania wystarczą, by obliczyć tę granicę dla jednej serii. Sparowania dające najgorszy wynik dla różnych produktów mogą być ze sobą sprzeczne. Stwierdzenie 5 pokazuje, jak sama interpolacja może prowadzić do tej samej decyzji co wybór środka przedziału median.

W panelu treningowym dolna mediana nie dawała optymalnego wyniku dla 26,5% serii uwzględnionych w ocenie. Jej zaobserwowana strata wyniosła 0,13 punktu procentowego, a dla reguły minimaksowej wyniosła 0,28 punktu. Gdy użyliśmy sum dla sklepów, uwzględnienie dopuszczalności sparowań obniżyło granicę w [89 z 49 901 serii](code/reference/round2/stores.json) (0,18%). Mediana spadku w tych 89 seriach wyniosła 0,37 punktu.

W [trzech kolejnych oknach oceny](code/reference/round2/controls.json) skrócenie historii z pełnego okresu do 28 dni obniżyło WAPE dolnej mediany z 38,98% do 35,06%. Różnice między regułą minimaksową a środkiem przedziału median były małe i zmieniały znak. Sumy syntetyczne dawały średnio wynik co najmniej tak dobry jak rzeczywiste listy. Wyniki przemawiają za użyciem tej granicy w audycie. Nie dają jasnych podstaw, by uznać, że rzeczywiste sumy pomagają prognozować przyszłą sprzedaż.

## Jak sprawdziliśmy siedmiodniową prognozę

Eksperyment z prognozą wykorzystuje osobny model. Zespół modeli działa bez reguły minimaksowej.

- **Dane.** [Dingdong-Inc FreshRetailNet-50K, rewizja c374e859](https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K/tree/c374e85975c82816c495acfa904cc55ab14a47d3). Okres treningowy obejmuje dni od 28 marca do 25 czerwca 2024 r. Panel zawiera 50 000 par sklep–produkt w 898 sklepach.
- **Dobór modelu.** Do wyboru modeli i kalibracji ponownie użyliśmy danych z okresów 12–18 i 19–25 czerwca. Trzy modele LightGBM wykorzystują niedawną sprzedaż skorygowaną o godziny dostępności produktu, wzorce cenowe, profile godzinowe i lokalne statystyki promocji. Średnią z trzech prognoz pomnożyliśmy przez 1,02. Zaokrąglaliśmy do dziesiątych części jednostki tam, gdzie historia wskazywała na taki krok. [Plan](code/010-test/plan.json) i prognozy zamknęliśmy lokalnie przed oceną. Sumy kontrolne nie zapewniają niezależnego znacznika czasu.
- **Ocena.** 25 czerwca przygotowaliśmy prognozę na okres od 26 czerwca do 2 lipca. Dla tego okresu nie aktualizowaliśmy historii sprzedaży. Spośród 350 000 prognoz 206 562 dotyczyły obserwacji bez odnotowanych godzin braku zapasu w okresie oceny. Dla każdej daty zsumuj błędy bezwzględne z tych obserwacji. Podziel wynik przez ich łączną sprzedaż i pomnóż przez 100. Następnie oblicz średnią arytmetyczną siedmiu wartości procentowych. Zsumowanie wszystkich obserwacji przed obliczeniem wskaźnika daje inny wynik.
- **Dostępne informacje.** Zamknięta prognoza wykorzystuje dostarczone dane dotyczące przyszłego wskaźnika aktywności, pogody i rabatów. Ich dostępność w chwili zamówienia pozostaje niezweryfikowana. W danych treningowych wyjątkowo precyzyjne wartości rabatu występowały przy zerowej sprzedaży w 63,4% przypadków, a w całym zbiorze odsetek zerowej sprzedaży wynosił 4,5%. Samo zaokrąglenie rabatów nie pozwala wykluczyć, że zawierały informacje o zrealizowanej sprzedaży. W wariancie bez przyszłych rabatów nadal używamy wskaźnika aktywności i cen historycznych.

| Prognoza | Średni dzienny WAPE | WAPE łącznie | Status |
|---|---:|---:|---|
| Temporal Fusion Transformer (TFT) + TimesNet | 29,02% | — | Wynik opublikowany, sposób agregacji omówiono poniżej |
| Model drzewiasty oparty na kalendarzu i historii | 28,98% | 28,99% | Własny wariant kontrolny |
| Zespół trzech modeli | **27,06%** | 27,09% | Prognoza główna zamknięta przed oceną |
| Bez przyszłych rabatów | **27,74%** | 27,79% | Ponowne dopasowanie po ocenie |
| Bez przyszłych danych pogodowych | 26,98% | 27,04% | Ponowne dopasowanie po ocenie |
| Bez przyszłych rabatów i danych pogodowych | 27,66% | 27,71% | Ponowne dopasowanie po ocenie |

Różnica dla prognozy głównej wynosi 1,96 punktu procentowego, czyli **6,76% względnie**, przy wyniku 27,0596535471% przed zaokrągleniem. Bez przyszłych rabatów różnica wynosi 1,28 punktu procentowego (4,40%). Niższy wynik wariantu bez danych pogodowych uzyskaliśmy po ocenie. Wybór tego wariantu do głównego porównania oznaczałby ponowne użycie tygodnia testowego do doboru modelu.

Przedział 95% dla zamkniętej prognozy wynosi 26,73–27,39%. Oszacowaliśmy go na podstawie 2 000 prób z losowaniem całych sklepów. Przedział opisuje zmienność między sklepami przy ustalonym tygodniu i dopasowanym modelu. Nie pozwala oszacować trafności w nowych tygodniach, wpływu doboru modelu ani różnicy względem TFT w porównaniu na tych samych obserwacjach.

## Co pokazują publiczne porównania

W dniu 2026-12-19 najniższy WAPE wśród [15 wyników ogólnych](results/openreward-overall.csv) na [OpenReward](https://openreward.ai/arXiv/freshretailnet50k) wynosił 29,02%. Wszystkie pochodziły z tej samej publikacji. Błąd prognozy zamkniętej przed oceną był niższy od każdego z tych wyników. Nie znaleźliśmy niższego, niezależnie udokumentowanego wyniku, który odpowiadałby pełnemu panelowi, celowi prognozy, dacie jej sporządzenia, filtrowi dostępności i metodzie oceny dziennej. Organizatorzy nie potwierdzili rekordu i nie uwzględnili tej pracy w rankingu.

Wynik odniesienia podają [Wang i in. w tabeli 3](https://arxiv.org/html/2505.16319v6#S5.T3). Ich [skrypt oceny](https://github.com/Dingdong-Inc/frn-50k-baseline/blob/8af694a09a5a427d1d50648d348c022565a781f2/demand_forecasting/TFT/predictTFT.py#L59-L149) uśrednia wskaźniki dzienne. Artykuł nie określa, jak autorzy połączyli wyniki z poszczególnych dni w tej tabeli. Nie dopasowaliśmy ponownie modelu TFT i nie uzyskaliśmy jego prognoz. Porównanie opiera się zatem na opublikowanych wynikach i publicznym skrypcie. [Wyjaśnienia dotyczące zbioru danych](https://github.com/Dingdong-Inc/frn-50k-baseline/issues/5) · [Inne porównania i weryfikacja](results/README.pl.md)

## Odtworzenie wyników i cytowanie

Zacznij od [instrukcji odtworzenia wyników](code/README.pl.md). Użyliśmy Pythona 3.14.3 i [pakietów w ustalonych wersjach](code/requirements.txt) w systemie Windows. Każde z dwóch pierwotnych zadań prognozowania używało jednego wątku obliczeniowego. Zadania trwały odpowiednio 272 i 245 sekund, a szczytowe użycie pamięci procesu wynosiło 577 i 779 MB. Pomiary nie obejmują przygotowania danych, doboru modeli ani diagnostyki. Skrypt odtwarzający uruchamia zadania po kolei. Do odtworzenia dokładnych przykładów wystarczy Python.

Porównaj [siedem wyników dziennych](results/daily.csv) z [podsumowaniem](results/summary.csv). [Raporty referencyjne](code/reference/) obejmują testy kontrolne i analizy wrażliwości. Na pierwszej stronie artykułu podano informację o znacznym udziale sztucznej inteligencji w przygotowaniu pracy. Autor odpowiada za pracę.

Lepiarz, Przemysław (2026). *Daily WAPE with unpaired sales and totals: Regret for one series and evidence from a retail panel*. Futuriti Research, FR-0002, wersja 1.0.0. Zenodo. [doi:10.5281/zenodo.25429509](https://doi.org/10.5281/zenodo.25429509).

[CC BY 4.0 dla artykułu](LICENSES/CC-BY-4.0.txt) · [MIT dla kodu](code/LICENSE) · [Informacje o autorstwie i warunki korzystania z danych](LICENSE.md)
