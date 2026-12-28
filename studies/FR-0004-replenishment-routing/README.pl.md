[English](README.md) · **Polski**

# Czy warto uzupełnić półkę, jeśli towaru wystarczy na kolejną falę zamówień?

Czasem tak. Jeśli wózek i tak przejedzie obok tej półki, kilka dodatkowych kartonów może oszczędzić pracownikowi całego kursu. Ale miejsce na wózku jest ograniczone. Którą dostawę warto przyspieszyć, a która może poczekać?

Sprawdziliśmy to w 40 symulacjach magazynu z 450 miejscami na towar. W każdej z nich udało się skrócić łączną drogę i zapewnić towar do wszystkich zaplanowanych pobrań.

| Co porównaliśmy | Łączna droga w 40 symulacjach |
|---|---:|
| Najkrótszy z czterech planów porównawczych w każdej symulacji | 34 780 |
| Terminy dostaw i trasy zaplanowane razem | **34 254** |
| O ile krótsza była droga | **526 jednostek (1,51%)** |

Odległość liczymy w jednostkach z [danych Uniwersytetu w Bath](https://doi.org/10.15125/BATH-00976). Dopiero po obliczeniach wybieraliśmy najkrótszy z czterech planów, osobno dla każdego przypadku. Wszystkie cztery przygotowaliśmy według metody opisanej w literaturze. Nie mierzyliśmy czasu pracy w działającym magazynie.

**Czy dało się pojechać jeszcze krócej?** Dla wszystkich 40 przypadków program wyznaczył też dolną granicę drogi. To odległość, poniżej której według modelu nie da się wykonać wszystkich wymaganych dostaw. W każdym przypadku znaleźliśmy plan, który osiąga tę granicę z dokładnością obliczeń.

## Sto uzupełnień, jeden kurs mniej

Przyjrzyjmy się [symulacji nr 125](results/ties.csv). Zamówienia trafiają do kompletacji w 15 grupach, zwanych falami. Przed każdą falą pracownik może wyjechać z zapasem. Gdy uzupełnia wybrane miejsce, wypełnia je do pełna.

1. **W pierwszym planie** przed czwartą falą pracownik wyjeżdża tylko do dwóch miejsc, 212 i 213. Dostarcza tam odpowiednio 140 i 35 sztuk, po czym wraca. Ten kurs ma długość 6 jednostek.
2. **W drugim planie** pracownik odwiedza oba miejsca już przed trzecią falą. Półka 212 mieści 344 sztuki. Przed trzecią falą jest tam jeszcze 258 sztuk, więc wystarczy dołożyć 86. Gdyby pracownik poczekał do końca fali, po pobraniu 54 sztuk musiałby dostarczyć 140. Do drugiego miejsca nadal trafia 35 sztuk. Przed czwartą falą wózek może zostać w bazie.
3. **Po wszystkich 15 falach** oba plany mają po 100 uzupełnień. Pierwszy wymaga 9 kursów, drugi 8. Łączna droga spada z 758 do 734 jednostek. Z tych 24 jednostek tylko 6 przypada na pominięty kurs. Reszta wynika ze zmian na pozostałych trasach.

**Największe zaskoczenie?** Przed drugą falą pracownik pokonuje aż 205 jednostek zamiast 32. Gdybyśmy oceniali tylko tę jedną falę, odrzucilibyśmy lepszy plan.

## Co by to zmieniło w Twoim magazynie?

Na początek wystarczy odtworzyć kilka dni bez zmieniania pracy zespołu. Zapisz stany i pojemności półek, dostępne dostawy z rezerwy, układ alejek oraz limity wózków. Przy planowaniu użyj tylko tych list pobrań, które były wtedy znane.

Porównaj drogę dla tych samych zamówień. Sprawdź też, czy pracownik zdążyłby przed każdą falą, ile czasu zajęłoby odkładanie towaru i czy kompletujący musieliby czekać. W symulacji znamy przyszłe pobrania. W magazynie pilne zamówienie może zmienić sens wcześniejszej dostawy.

## Z czym porównaliśmy nasze trasy?

Metoda opisana przez [Çelika, Archetti i Sürala w 2022 roku](https://doi.org/10.1016/j.ejor.2021.11.056) najpierw ustala kolejność odwiedzania miejsc. Potem wybiera terminy dostaw i skraca każdą trasę. Po tym ostatnim kroku nie można już przenieść dostawy do innej fali. Nasz program może zmieniać obie decyzje razem.

Autorzy podali wyniki zbiorcze dla dużego magazynu. Nie znamy ich tras dla każdego przypadku. Dlatego sprawdziliśmy cztery własne warianty na dokładnie tych samych danych, przy tych samych limitach długości trasy i ładowności.

| Jak wybieraliśmy plan porównawczy | O ile krócej jechaliśmy |
|---|---:|
| Każdą z czterech reguł testujemy osobno | 2,34–3,32% |
| Dla jednej reguły wybieramy najlepszy z remisujących planów | 1,96% |
| Najlepszy dostępny plan osobno w każdej symulacji | 1,51% |

Drugi test wyjaśnia, skąd bierze się część różnicy. Dwa harmonogramy mogą dać identyczną drogę przy ustalonej kolejności wizyt. Po zmianie kolejności jeden okazuje się lepszy. Wybór korzystniejszego harmonogramu zmniejszył naszą przewagę z 2,71% do 1,96%. Dla pozostałych trzech reguł zachowaliśmy po jednym harmonogramie. **Nie wiemy, ile wyniosłaby różnica po sprawdzeniu wszystkich remisów dla wszystkich reguł.**

## Gdzie kończy się gwarancja?

Po sprawdzeniu limitów wybraliśmy wszystkie 40 dużych przypadków z grupy opisanej jako 25 pozycji na falę. Porównania czterech reguł i remisów dodaliśmy później. W całym zbiorze sprawdziliśmy wykonalność 620 planów. Dla 94, w tym tych 40, mamy potwierdzenie najkrótszej drogi w granicach dokładności obliczeń. Dla pozostałych 526 krótszy plan może jeszcze istnieć.

W dodatku C pokazujemy też pułapkę. Można dokładnie policzyć, ile razy trzeba odwiedzić każdą półkę, a mimo to zawyżyć szacunek najkrótszej drogi. W małym przykładzie pewien sposób grupowania wizyt daje 78 jednostek. Inne grupowanie pozwala przejechać 74. Samo policzenie wizyt nie przesądza, które z nich warto połączyć.

## Jak sprawdzić wynik?

W [tabeli 40 porównań](results/ties.csv) zsumuj kolumny `best_four` i `joint`. Odejmij drugą sumę od pierwszej i podziel różnicę przez pierwszą sumę. Otrzymasz 526 / 34 780, czyli 1,51%. [Opis wyników](results/README.pl.md) wyjaśnia pozostałe kolumny.

- [Artykuł naukowy z dowodami (PDF)](paper/SRRP-preprint.pdf)
- [Suplement z wynikami dla każdego przypadku (PDF)](paper/SRRP-supplement.pdf)
- [Kod, czasy obliczeń i instrukcja odtworzenia](code/README.pl.md)
- [Dane Uniwersytetu w Bath, wersja 1 z 2021 roku](https://doi.org/10.15125/BATH-00976)
- [Wydanie 1.0.0 na GitHubie](https://github.com/Futuriti/research/tree/FR-0004-v1.0.0/studies/FR-0004-replenishment-routing)
- [Pozostałe badania Futuriti Research](../../README.pl.md)

**FR-0004** · **Futuriti Research** · [Przemysław Lepiarz](https://orcid.org/0009-0005-2458-2994) · research@futuriti.pl · 2026-12-28 · Preprint 1.0.0

[Hexagon 2612.10386v1](https://hexagonmath.org/2612.10386v1) · Opublikowano

## Udział AI

OpenAI Codex pomógł w implementacji, obliczeniach, weryfikacji i redakcji. Claude (Anthropic) recenzował kolejne wersje, prowadził obliczenia tym samym generatorem modeli i zaproponował hipotezę dotyczącą pierwszego cyklu, porównanie na 40 plikach, warianty kolejności oraz analizę remisów.

## Cytowanie i prawa

Çelik, M., Archetti, C. i Süral, H. (2021). [Dataset for “Inventory Routing in a Warehouse: The Storage Replenishment Routing Problem”](https://doi.org/10.15125/BATH-00976). University of Bath, v1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Archiwum danych bez zmian. Autorzy oryginału nie zatwierdzali tych wyników. [Artykuł źródłowy](https://doi.org/10.1016/j.ejor.2021.11.056).

Lepiarz, P. (2026). *Exact replenishment routing on a sparse warehouse benchmark*. Futuriti Research, FR-0004, preprint 1.0.0. [DOI 10.5281/zenodo.25719181](https://doi.org/10.5281/zenodo.25719181).

[Licencje](LICENSE.md) obejmują oryginalny kod na warunkach [MIT](LICENSES/MIT.txt) oraz tekst i własne wyniki na warunkach [CC BY 4.0](LICENSES/CC-BY-4.0.txt). [Metadane cytowania](CITATION.cff).
