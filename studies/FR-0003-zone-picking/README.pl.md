[English](README.md) · **Polski** · [Wszystkie prace](https://github.com/Futuriti/research/blob/main/README.pl.md)

# Fewer picks or less travel per item? Evidence from zone picking

## Czy krótsza trasa oznacza sprawniejszą kompletację?

W symulacji wózki pokonywały mniej drogi na sztukę. Część spadku łącznej drogi wynikała z kończenia partii po osiągnięciu minimum. Przed godziną odbioru przesyłek trzeba więc sprawdzić, ile zleceń zostaje w kolejce.

| Jedna faza, do 50 zamówień w partii (M) | Średnia droga |
|---|---:|
| [Grosz i Schnaars, FDGA-Skip z trasowaniem CVRP, tabela 7](https://arxiv.org/pdf/2611.24529v1#page=27) | 61 215,6 |
| Futuriti Research, F1 | 54 998,8 |
| Różnica | 6 216,8 mniej (10,16%) |

Na pięciu syntetycznych wejściach z [generatora Grosza i Schnaarsa](https://github.com/puenka/multiphase-batching-heuristics/tree/e169a73d1f360a497f78d585b31f06e5d2c122a4) opartego na [modelu badaczy Zalando](https://arxiv.org/abs/2401.04563v2) odtworzyliśmy średnią z publikacji. Kontrola grupuje zamówienia według odległości, a następnie wyznacza trasy z uwzględnieniem pojemności wózka (CVRP). Na wspólnych lokalnych wejściach droga na sztukę spadła z 22,694 do 20,767 jednostki (8,49%). Badanie jest niezależne od Zalando i nie używa danych operacyjnych firmy.

**Co z obsługą zamówień?** W sześciu konfiguracjach z dostawami F1 kończyło mniej zamówień niż reguła dopełniająca partię. W M i M250 podobny spadek wystąpił także przy innych metodach zatrzymujących się po osiągnięciu minimum. W M250 przy napływie zależnym od liczby pobrań F1 kończyło średnio o 5 640,2 zamówienia mniej niż kontrola dopełniająca partie (5,54%). Mniejsza liczba pobranych sztuk odpowiada za 58% różnicy łącznej drogi przy stawce kontroli.

[Preprint po angielsku, 15 stron](paper/paper.pdf) · [Wyniki](results/README.pl.md) · [Kod](code/README.pl.md)

**FR-0003 · Wersja 1.0.0 · 2026-12-21**

[DOI 10.5281/zenodo.25506010](https://doi.org/10.5281/zenodo.25506010) · [Wersja w GitHub](https://github.com/Futuriti/research/blob/FR-0003-v1.0.0/studies/FR-0003-zone-picking/README.pl.md) · [Archiwum ZIP](https://zenodo.org/records/25506010/files/FR-0003-v1.0.0.zip?download=1)

[Hexagon 2612.05659v1](https://hexagonmath.org/2612.05659v1) · Opublikowano

Przemysław Lepiarz · [ORCID](https://orcid.org/0009-0005-2458-2994) · Futuriti Research · [research@futuriti.pl](mailto:research@futuriti.pl)

## Którą sztukę pobrać?

Przykład ilustracyjny z rysunku 1. Dwie identyczne sztuki leżą w różnych alejkach tej samej strefy.

1. Wózek jedzie od taśmy do alejki 8, rzędu 20 i wraca. Trasa ma 56 jednostek. Wózek wiezie 880 z 1000 jednostek objętości. Potrzeba jeszcze jednej sztuki o objętości 60.
2. Sztuka w alejce 1, rzędzie 4 jest bliżej taśmy. Wymaga wjazdu na 4 jednostki i powrotu. Cała droga rośnie do 64.
3. Sztuka w alejce 8, rzędzie 18 leży na zaplanowanej trasie. Po jej pobraniu ładunek wyniesie 940, a droga pozostanie równa 56.

Oszczędność ośmiu jednostek drogi dotyczy jednej decyzji. Przy napływie 2700 sztuk na fazę możliwość zmiany miejsca pobrania w F1 skróciła drogę na sztukę średnio o 0,10% w M i 0,82% w M250.

Planista fal może wykorzystać bieżący stan miejsc składowania i plan trasy do wyboru drugiej sztuki. W pilotażu należy odtworzyć obie decyzje dla tych samych godzin napływu zamówień, dostaw, dostępnych wózków i terminów wysyłki. Zamówienia zagrożone opóźnieniem powinny być obowiązkowe. Porównaj drogę na wysłaną sztukę, liczbę zakończonych zleceń, spóźnienia i 95. percentyl czasu planowania. Nie prowadziliśmy pomiaru u klienta.

## Ile zysku zostaje po uwzględnieniu liczby sztuk?

F1 korzysta z kolejki szybkiego algorytmu zachłannego opartego na odległości (FDGA). W wariancie wstawiania ocenia objazd dla maksymalnie 24 zamówień. Inne warianty dopełniają partię i mogą później odłożyć część zamówień. F1 wymienia zamówienia o tej samej liczbie sztuk i poprawia trasy. W wielu fazach może też zmienić wybrane egzemplarze.

Dobór metody odbył się na ziarnach 771 i 772. Przed testem ustaliliśmy kryterium łącznej drogi i limity czasu. Analiza źródeł poprawy, testy składowych metody i warianty napływu mają charakter eksploracyjny. Użyliśmy ziarna 1 dla pięciu instancji jednofazowych na klasę i ziaren 20261219–20261223 dla strumieni. Część klas współdzieli dane. Osiem średnich jednofazowych odtwarza odpowiednie wiersze FDGA w publikacji. Silnie wskazuje to na te same instancje, choć brakuje skrótów plików źródłowych. W strumieniach liczba pobrań określa następny napływ.

| Pierwotne lokalne trasy kontrolne, 70 par | Spadek drogi w 14 klasach |
|---|---:|
| Na pobraną sztukę | 3,22–10,93% |
| Na ukończone zamówienie | 3,36–10,93% |

Zakresy obejmują także duże klasy L, w których nie sprawdzaliśmy kontroli zatrzymanej przy minimum z wymianą zamówień. Dzielimy łączną drogę przez łączną liczbę sztuk lub zamówień. W porównaniu z publikacją liczymy średnią z ilorazów. Tabela 3 podaje przybliżone 95% przedziały ufności. Przy pięciu parach na klasę oszacowania są niepewne. W jednej fazie M250 droga na sztukę spadła o 7,23%, a łączna o 16,77%. Mniejsza liczba sztuk wyjaśnia 61% tej drugiej zmiany.

W 25 z 40 par jednofazowych i 20 z 30 strumieni F1 pokonało dolną granicę drogi przy ustalonym przydziale sztuk kontroli do partii i stref o co najmniej 1%. Sama zmiana tras w tym przydziale nie zamknie różnicy w łącznej drodze. W pozostałych 25 parach po wzmocnieniu trasowania kontroli przewaga na sztukę wyniosła 2,12–3,70% w pięciu klasach.

## Co zmienia wymiana zamówień?

Na 12 oddzielnie wylosowanych wejściach w każdej z czterech klas średniej wielkości porównaliśmy F1 z prostszą regułą. Planista kończy partię, gdy osiągnie minimum sztuk. Następnie zamienia zamówienie wymagające objazdu na inne o tej samej liczbie sztuk i poprawia trasy. W podstawowej klasie M przewaga F1 nad tą metodą wyniosła 1,45% na sztukę. Po korekcie Bonferroniego dla 14 porównań przedział wynosi 0,66–2,23%. Dla M250, M10 i M3 przedziały obejmują zero.

**Który plan wybrać przy stałym napływie?** Na tych samych pięciu strumieniach z napływem 2500 sztuk na fazę wzmocniliśmy kontrolę także o możliwość zmiany miejsca pobrania. Dla limitu 50 zamówień na partię F1 skróciło drogę na sztukę o 4,48%. Dla limitu 250 zamówień droga F1 była o 0,95% dłuższa. Ustawienia różniły się wyłącznie limitem partii. Wyniku dla jednego limitu nie można przenieść na drugi.

W M porównanie F1 z metodą dopełniającą partie daje 14,19% mniej drogi na ukończone zamówienie, ale też średnio o 1975,4 mniej ukończonych zamówień. W M250 pełne partie wyczerpały dostępną kolejkę po 63–67 fazach. Napływ 2700 sztuk przy minimum 2500 celowo obciąża kolejkę. Żaden z tych testów nie mierzy terminowości dostaw. W jednofazowej L3 obliczenia F1 trwały średnio 844,55 s wobec 84,02 s kontroli.

W pięciu strumieniach M250 przy stałym napływie 2500 sztuk zwiększenie liczby kandydatów z 24 do 120 podniosło drogę na sztukę o 0,54%. Ten test nie wyjaśnia odwrócenia wyników.

## Weryfikacja

[Manifest danych i kodu](EVIDENCE.sha256) identyfikuje pliki obliczeń. [Pełna lista sum](SHA256SUMS) obejmuje także artykuł i instrukcje.

1. Uruchom `python results/check.py`, `python results/statistics_check.py` i `python results/contrasts.py` z folderu pracy. [Audyt](results/README.pl.md) przelicza średnie, zmienność i limity z plików CSV.
2. Aby wygenerować dane i trasy, wykonaj [instrukcję dla Windows](code/README.pl.md). Użyliśmy Intel Core i7-13700H, jednego wątku na przebieg i maksymalnie dwóch przebiegów równolegle. [Limity](results/benchmarks.csv) dotyczą całego przebiegu. Baza to [praca z 2026 r.](https://arxiv.org/abs/2611.24529v1) i [kod autorów](https://github.com/puenka/multiphase-batching-heuristics/tree/e169a73d1f360a497f78d585b31f06e5d2c122a4).
3. Zainstaluj Tectonic 0.17.0 i wykonaj poniższe polecenia w kopii pakietu. [Skrypt](paper/build.py) tworzy wykres i tabele z plików CSV i kompiluje [źródło artykułu](paper/paper.tex). Pierwsza kompilacja może pobrać pakiety TeX.

```text
python -m pip install reportlab==5.1.3
python paper/build.py
```

W czystym środowisku sprawdziliśmy zapisane trasy 70 par i ponownie obliczyliśmy granice dla 3030 faz kontrolnych. Powtórzyliśmy optymalizację 20 średnich par jednofazowych i pięciu strumieni M. OpenAI Codex uczestniczył w opracowaniu algorytmów, implementacji, testach, walidacji i redakcji. [Warunki użycia](LICENSE.md).

## Cytowanie

Lepiarz, Przemysław (2026). *Fewer picks or less travel per item? Evidence from zone picking*. Futuriti Research, FR-0003, v1.0.0, 2026-12-21. [DOI 10.5281/zenodo.25506010](https://doi.org/10.5281/zenodo.25506010). [Metadane cytowania](CITATION.cff).
