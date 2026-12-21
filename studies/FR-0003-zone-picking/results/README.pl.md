[English](README.md) · **Polski**

# Audyt wyników

O ile skróciły się trasy kompletacji w symulacji? W lokalnych testach parami F1 skrócił średnią planowaną drogę we wszystkich 14 klasach. W porównaniu z wykonalnymi trasami kontroli droga na pobraną sztukę spadła o 3,22–8,49% w ośmiu klasach jednofazowych i o 3,70–10,93% w sześciu klasach wielofazowych.

| M250, 101 faz, droga na sztukę | Odniesienie → F1 |
|---|---:|
| Średnia z ilorazów, tabela 30 autorów | 23,95 → 23,097 (spadek o 3,56%) |
| Iloraz sum, lokalna kontrola | 24,129 → 23,097 (spadek o 4,28%) |

Każda klasa ma pięć wspólnych wejść dla obu metod. Miarą jest droga w jednostkach benchmarku. Publikacja podaje średnie dla klas. Zgodność lokalnych wejść z oryginalnymi plikami z publikacji pozostaje niepotwierdzona. Klasa podstawowa i jednofazowa `longbatch` tego samego rozmiaru korzystają z tych samych wygenerowanych rekordów. Metody mogą obsłużyć różne liczby zamówień i sztuk, więc łączna droga, droga na pobraną sztukę i stan kolejki opisują różne efekty.

Na przykład w wielofazowej klasie `medium-longbatch` F1 zmienił drogę na pobraną sztukę z 24,129 do 23,097, a średnią liczbę pobranych sztuk z 267 432,8 do 252 607,0. Średni wiek zamówień otwartych po ostatniej fazie wzrósł z 2,91 do 3,06 fazy. Planista może odtworzyć własne uprawnione dane o zamówieniach i zapasie, a potem porównać drogę na sztukę przy stałym progu obsługi. Razem z drogą należy mierzyć liczbę zrealizowanych zamówień i wiek otwartych.

## Odtwórz tabele

Z tego katalogu uruchom polecenia w Pythonie 3.9 lub nowszym. Biblioteki zewnętrzne są zbędne.

```text
python check.py
python statistics_check.py
python contrasts.py
```

Pierwszy skrypt sprawdza, czy każda klasa zawiera pięć par i czy 101 pozycji faz zgadza się z sumami przebiegów wielofazowych. Sprawdza dobór punktu odniesienia w każdej parze i odtwarza średnie dla klas, różnice względne i bezwzględne, odchylenia standardowe próby, wygrane, liczby pobrań, drogę na sztukę, wiek, sumy z pierwszych 100 faz, czasy i szczyty pamięci. Droga na sztukę to suma kosztu wykonalnych tras podzielona przez sumę pobranych sztuk. Próg 1% wymaga, aby średnia F1 była niższa o co najmniej 1% od średniej z publikacji i średniej porównania lokalnego. Każdy zmierzony czas obu metod musi mieścić się w limicie klasy. Limit wielofazowy wynosi 101 razy limit jednofazowy. W jednofazowej klasie `large-fewzones` limit przyjęto z szybszego opublikowanego wyniku FDGA z trasowaniem CVRP, a koszt odniesienia pochodzi z DGA z trasowaniem CVRP.

## Pliki i znaczenie

- [single.csv](single.csv) i [multi.csv](multi.csv) zawierają źródłowe tabele par. Klucze to `(class,index)` i `(class,seed)`. Kolumna SHA-256 identyfikuje wspólne wejście dla pary. Pole `output` w `single.csv` zapisuje oryginalną ścieżkę względną pliku wybranej trasy.
- [benchmarks.csv](benchmarks.csv) podaje numer tabeli, metodę, opublikowaną drogę i stosowany limit każdej klasy. Dla klas wielofazowych zawiera też opublikowany koszt na sztukę.
- [l10-ordering.csv](l10-ordering.csv) podaje wyniki tych samych pięciu instancji L10. Średnia FDGA przed zmianą kolejności sztuk wynosi 273 649,6. Po zmianie kolejności zgodnie z DGA wynosi 273 631,6. Obie liczby odtwarza `check.py`.
- [single-audit.csv](single-audit.csv) podaje liczby zamówień, wybrany tryb, koszty i czasy prób F1. Puste pola drugiej próby oznaczają wykonanie jednego wariantu.
- [multi-audit.csv](multi-audit.csv) podaje sumę dolnych granic również wtedy, gdy nie wystarczyła do wykazania poprawy o 1%. Zawiera też koszty pierwszych 100 faz, stan kolejki, wybrane algorytmy i archiwalne skróty programu i tras.
- [multi-phases.csv](multi-phases.csv) podaje liczebności i koszty dla każdej fazy. `route_bound_pass_ref` to koszt wykonalnych tras kontroli z przebiegu, który wyznaczył granicę. `route_cost_ref` to koszt tras kontroli użyty do obliczenia wskaźników obsługi.

W 20 z 30 par wielofazowych odniesienie lokalne jest dolną granicą kosztu trasowania określonych sztuk i zamówień wybranych przez lokalny port FDGA-Soft. W tych parach granica potwierdza, że wynik F1 jest lepszy o co najmniej 1% od każdej wykonalnej trasy dla tego ustalonego wyboru. Pozostałe dziesięć par korzysta z lokalnego portu z trasowaniem pojazdów o ograniczonej pojemności (CVRP). Ich porównanie opiera się na uzyskanych trasach. Gwarancja dotyczy ustalonego wyboru i dopuszcza różnicę w liczbie pobranych sztuk oraz stanie kolejki. Wiek dotyczy zamówień otwartych po ostatniej fazie. Pomiar czasu pomija generowanie wejść i niezależną walidację tras. Szczyty pamięci dotyczą mierzonych procesów lub etapów. W jednofazowej klasie `large-fewzones` szczyt pamięci kontroli pochodzi z przebiegu FDGA wykonanego przed odtworzeniem kolejności sztuk zgodnej z DGA.

Audyt CSV sprawdza zapisane pomiary. Korzysta z zapisanych granic, skrótów i ocen wykonalności. Aby odtworzyć wejścia i sprawdzić geometrię tras, współrzędne, pojemność i uzupełnienia według reguł benchmarku, użyj [instrukcji odtwarzania](../code/README.pl.md). Dowód i protokół badania opisuje [artykuł](../paper/paper.pdf).

Źródło to Grosz i Schnaars, *New Heuristics for Large-Scale Joint Order Selection, Allocation, Batching, and Picking*, arXiv:2611.24529v1, dodatki C i D. [Opublikowane tabele](https://arxiv.org/html/2611.24529v1#A3)

## Wpływ decyzji i niepewność wyników

- [statistics_check.py](statistics_check.py) przelicza [estimates.csv](estimates.csv). Odtwarza rozkład zmiany drogi M250, stawki na sztukę i zamówienie oraz przybliżone 95% przedziały ufności. Dla ilorazów stosujemy metodę delty z rozkładem t Studenta. Dla wieku stosujemy różnice w parach. Przedziały dotyczą każdej miary osobno, bez korekty na wiele porównań. W M10 przedział zmiany wieku obejmuje zero. Porównanie z zaokrąglonymi stawkami z publikacji jest opisowe.
- [contrasts.py](contrasts.py) porównuje metody na tych samych wejściach. [trim.csv](trim.csv) zawiera 271 planów, a [extension.csv](extension.csv) 324. Próba jednofazowa obejmuje po 5 wejść benchmarku i 12 odrębnie losowanych wejść w każdej z czterech klas M, M250, M10 i M3. [Definicje wariantów](../code/trim/README.pl.md). W M3 wybieramy na każdym wejściu gałąź o niższym łącznym koszcie pełnej metody F1. Tę samą gałąź zachowujemy po wyłączeniu poszczególnych kroków.
- Kontrola Stop kończy wybór po pierwszym pełnym zamówieniu osiągającym minimum. SX dodaje wymianę zamówień między dwoma wywołaniami przepakowania. SXR dodaje też końcową realokację sztuk. Dla 14 porównań drogi na sztukę podajemy przedziały punktowe i skorygowane metodą Bonferroniego. Rodzina obejmuje 8 porównań F1 z SX w jednej fazie i 6 porównań F1 z SXR w strumieniach. Te same ziarna w sześciu porównaniach strumieniowych mogą powodować zależność wyników. Korekta nie wymaga niezależności i może być konserwatywna. Nie obejmuje pozostałych miar. Przy małej próbie i linearyzacji ilorazów poziom 95% jest przybliżony.
- Dla M i M250 porównujemy po 5 strumieni na klasę, każdy po 101 faz. [endogenous.csv](endogenous.csv), [endogenous_exchange.csv](endogenous_exchange.csv) i [multi.csv](multi.csv) opisują napływ zależny od liczby pobrań. [quota.csv](quota.csv) i [quota_exchange.csv](quota_exchange.csv) utrzymują 2500 sztuk na uzupełnienie. [fixed.csv](fixed.csv) i [fixed_exchange.csv](fixed_exchange.csv) stosują 2700. W tym ostatnim wariancie powstaje zaległość co najmniej 195 sztuk na cykl dla metod zatrzymujących się przy minimum. Zestawienie obejmuje 140 przebiegów poza głównym plikiem par. Skrypt sprawdza zgodność skrótów, fazy początkowej i łącznej liczby udostępnionych zamówień przy tym samym stałym napływie.
- [quota_wide.csv](quota_wide.csv) zawiera pięć prób M250 przy napływie równym 2500 i szerokości 120 zamiast 24. Ten test eksploracyjny jest poza rodziną 14 porównań.
- [quota_fill.csv](quota_fill.csv) dokumentuje 10 prób z dopełnianiem partii przy napływie 2500. W M ukończono po 101 faz. W M250 po 63–67 fazach zabrakło zamówień na kolejną pełną partię. Kolumny końcowe pokazują liczbę pełnych partii, pozostałych zamówień, wybranych sztuk i limit partii w przerwanej fazie. Koszt obejmuje wyłącznie zakończone fazy.
- [rescore.csv](rescore.csv) zawiera dolne granice i ocenę tych samych tras po usunięciu zniżki za wyjazd do rzędu −50 w strumieniach. W [check.py](check.py) kolumna `Table 2 certificates` liczy 25 z 40 par jednofazowych i 20 z 30 wielofazowych. Pierwotny test jednofazowy korzystał z tras. Granice stanowią osobną kontrolę.
- [fleet.csv](fleet.csv) obejmuje pozostałe 25 par. W każdej partii i strefie wybieramy krótszy z dwóch planów tras przy tych samych sztukach. [Opis porównania](../code/fleet/README.pl.md). [Skrypt tabel](../paper/tables.py) łączy koszty z liczbami sztuk i zamówień.

## Przyszłe dostawy

[Plik prefix.csv](prefix.csv) zawiera osobny wynik dla każdego z 12 przebiegów. Pierwszych pięć decyzji dla ziarna 20261219 pozostało bez zmian po modyfikacji nieujawnionych produktów i miejsc składowania. Test zachowuje identyfikatory i długości zamówień. Liczba widocznych sztuk oznacza ujawnioną część strumienia bez dodatkowego zapasu. [Skrypt](../code/prefix_check.py) wykonaj według [instrukcji](../code/README.pl.md). Kontrola nie zmieniła reguł wyboru.

