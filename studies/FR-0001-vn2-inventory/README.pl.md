[English](README.md) · **Polski** · [Wszystkie prace](../../README.pl.md)

# Prognozowanie popytu i utraconej sprzedaży w konkursie VN2

## Czy sklep może zmniejszyć koszty zapasu i utraconej sprzedaży?

W symulacji na danych z konkursu VN2 Inventory Planning Challenge nasza metoda zamawiania obniżyła łączny koszt o **2,50% względem opublikowanego wyniku zwycięzcy**. Symulację przeprowadziliśmy po zakończeniu konkursu, gdy wynik zwycięzcy był już publiczny. Organizator nie uwzględnił tej symulacji w rankingu.

| Sześć cotygodniowych decyzji o zamówieniach dla 599 par sklep–produkt | Łączny koszt |
|---|---:|
| [Zwycięzca VN2](https://github.com/SupChains/VN2/blob/41058c56e6e981f97f2a584a563f51ae8434d6a3/README.md), Bartosz Szabłowski | 3 763,20 EUR |
| Futuriti Research, H86 | **3 669,00 EUR** |
| Różnica | **o 94,20 EUR mniej (2,50%)** |

Symulator nalicza koszty za towar pozostały na półce i sprzedaż utraconą z powodu braku towaru. Znamy tylko łączny wynik zwycięzcy, więc nie możemy ustalić, które sklepy odpowiadały za różnicę ani czy utrzymałaby się ona w innym sezonie.

**Co udowodniliśmy.** Osoba odpowiedzialna za zamówienia może uprościć obliczenia, przyjmując średnią liczbę sztuk, których sprzedaż zostanie utracona przed dostawą. Dla ustalonej wielkości zamówienia udowodniliśmy ostre ograniczenie górne błędu zawyżenia kosztu przez to uproszczenie. „Ostre” oznacza, że dla pewnych przebiegów popytu błąd osiąga tę granicę. Wynik dotyczy ustalonej wielkości zamówienia. Nie określa straty, jaką sklep może ponieść przy wyborze innej ilości.

**FR-0001 · Wersja 1.0.0 · 2026-12-19**

[Przemysław Lepiarz](https://orcid.org/0009-0005-2458-2994) · Futuriti Research · [research@futuriti.pl](mailto:research@futuriti.pl)

[Artykuł](paper/VN2-Lepiarz.pdf) · [Źródło LaTeX](paper/main.tex) · [Kod i instrukcja](code/README.pl.md) · [Wyniki](results/summary.csv) · [DOI 10.5281/zenodo.25429311](https://doi.org/10.5281/zenodo.25429311) · [Licencje](LICENSE.md)

Aby uzyskać pliki użyte w pracy, [pobierz archiwum ZIP wersji 1.0.0](https://zenodo.org/records/25429311/files/FR-0001-v1.0.0.zip?download=1) lub [przejrzyj pliki pracy pod tagiem tej wersji](https://github.com/Futuriti/research/tree/FR-0001-v1.0.0/studies/FR-0001-vn2-inventory). Archiwum zawiera artykuł, kod źródłowy, wyniki zbiorcze i sumy kontrolne.

[Hexagon 2612.04469v1](https://hexagonmath.org/2612.04469v1) · Opublikowano

## Jak sklep może stracić sprzedaż mimo zapasu na koniec okresu?

Załóżmy, że sprzedajesz produkt przez internet. Masz dwie sztuki. Trzy kolejne dotrą w przyszłym tygodniu, a zamówienie złożone dziś dotrze na początku trzeciego tygodnia. Klienci, którzy nie mogą kupić produktu u Ciebie, kupują go gdzie indziej.

| Tydzień | Zapas po dostawach (szt.) | Popyt (szt.) | Sprzedaż (szt.) | Utracona sprzedaż (szt.) | Pozostały zapas (szt.) |
|---|---:|---:|---:|---:|---:|
| 1 | 2 | 4 | 2 | 2 | 0 |
| 2 | 3 | 1 | 1 | 0 | 2 |

W obu tygodniach łącznie masz do dyspozycji pięć sztuk, a klienci chcą kupić pięć. Na podstawie tych sum można przewidzieć, że półka będzie pusta. Gdy uwzględnisz dostawy w poszczególnych tygodniach, zobaczysz, dlaczego **pozostają dwie sztuki**. Dostawa trzech sztuk w drugim tygodniu dotarła za późno dla dwóch klientów z pierwszego tygodnia.

Załóżmy, że na początku trzeciego tygodnia chcesz mieć na półce sześć sztuk. Obliczenie na podstawie sum podpowiada, by dziś zamówić sześć sztuk. Obliczenie tydzień po tygodniu wskazuje cztery sztuki. To przykład ilustracyjny ze znanym popytem. W praktyce trzeba go prognozować.

## Co sprawdzić w sklepie

Pokaż osobom odpowiedzialnym za zamówienia obie sugerowane ilości, aktualny zapas, przewidywane terminy dostaw i ostatnie wyniki sprzedaży. Najpierw obliczaj rekomendacje bez zmiany zamówień. Następnie porównaj podobne sklepy w pilotażu, używając rzeczywistych kosztów utrzymania zapasu i utraconej marży. Mierz koszt i dostępność jednocześnie, aby niższy zapas nie przesłonił spadku poziomu obsługi. Jeśli klienci mogą zamówić brakujący towar z późniejszą dostawą, w obliczeniach uwzględnij też zamówienia oczekujące na realizację.

## Pytanie badawcze

Jeśli uzupełnienie zapasu trwa dwa tygodnie, ile można zaoszczędzić dzięki lepszej prognozie i jakie znaczenie mają terminy dostaw towaru będącego już w drodze? Symulator VN2 ocenia sześć cotygodniowych decyzji dla 599 par sklep–produkt. Każda sztuka pozostała na półce kosztuje 0,20 EUR za tydzień. Za każdą sztukę, której klient nie mógł kupić z powodu braku towaru, symulator nalicza 1 EUR. Ocena obejmuje tylko tygodnie 3–8.

## Metoda i wyniki

H86 aktualizuje prognozy sezonowe na podstawie udostępnionych danych o sprzedaży, dostępności i udziałach grup produktów. Dla 594 par sklep–produkt odejmuje oczekiwaną utraconą sprzedaż przed dostawą od prognozowanego popytu na trzy tygodnie. Dla pięciu par dotyczących produktu nr 23 wykorzystuje 256 scenariuszy. Przy każdej decyzji metoda korzysta tylko z dostępnych w danym momencie kolumn ze sprzedażą i dostępnością.

| Metoda zamawiania | Średni koszt w 12 okresach użytych do opracowania metody | Koszt w symulacji na publicznych danych | Utracona sprzedaż w symulacji (szt.) |
|---|---:|---:|---:|
| Metoda organizatora, cztery tygodnie | 5 372,53 EUR | 4 334,00 EUR | 1 078 |
| Metoda porównawcza, 3,125 tygodnia | 4 704,03 EUR | 3 834,00 EUR | 1 931 |
| H86 | 4 302,03 EUR | 3 669,00 EUR | 1 329 |
| H86 z utraconą sprzedażą szacowaną łącznie | 4 310,98 EUR | 3 672,80 EUR | 1 276 |

Metodę porównawczą z krótszym horyzontem wybraliśmy na danych historycznych użytych do opracowania metody, już po pierwszej symulacji. W porównaniu z nią H86 obniżyła koszt na publicznych danych o 165 EUR. Uwzględnienie terminów dostaw obniżyło koszt o 3,80 EUR względem szacowania strat łącznie. Zastąpienie prognozy metody porównawczej na 594 parach sklep–produkt przy użyciu reguły zamawiania H86 obniżyło koszt o 226,60 EUR. W każdym porównaniu zmieniano inne dane wejściowe, więc tych różnic nie można sumować.

W osobnym [porównaniu poziomu obsługi wykonanym po symulacji](results/service.csv) wariant porównawczy z zapasem na 3,675 tygodnia dał tyle samo utraconej sprzedaży co H86, czyli 1 329 sztuk, i kosztował 4 041,40 EUR. W H86 łączny zapas był niższy o 1 862 sztukotygodnie, co dało oszczędność 372,40 EUR. Wariant porównawczy dopasowano do uzyskanego już wyniku. Nie wyznacza on celu dla przyszłych zamówień.

Badanie ma charakter retrospektywny. [Archiwum organizatora](https://supchains.com/downloads/vn2-inventory-competition.zip), sprawdzone 19 grudnia 2026 r., podaje oficjalny koszt zwycięzcy wynoszący 3 763,20 EUR. Organizator nie uwzględnił tej symulacji w rankingu. Sam łączny wynik zwycięzcy nie wystarcza do oszacowania niepewności w porównaniu tych samych sklepów. Możliwość uogólnienia wyników ograniczają wielokrotny dobór metody na danych historycznych, dane o sprzedaży ograniczone przez dostępność towaru i ocena na jednym publicznym przebiegu. Analizy scenariuszy i horyzontu zapasu wykonaliśmy po poznaniu pierwotnego wyniku H86.

## Jak dobór sklepów wpływa na wynik?

Wykonaliśmy 10 000 losowań ze zwracaniem z puli 67 sklepów. W każdym losowaniu porównaliśmy obie metody na tych samych sklepach. Środkowe 95% [wyników z losowań](results/bootstrap.csv) mieściło się w zakresie **od 61 EUR dodatkowego kosztu do 442,21 EUR oszczędności** względem metody porównawczej z horyzontem 3,125 tygodnia. Przedział obejmuje zero. Inny dobór sklepów mógłby odwrócić wynik. Ten test pokazuje wpływ doboru sklepów przy tej samej historii sprzedaży. Wynik metody w kolejnym sezonie pozostaje nieznany.

## Weryfikacja

Pobierz [archiwum SupChains](https://supchains.com/downloads/vn2-inventory-competition.zip) i wykonaj [polecenia z instrukcji](code/README.pl.md). Wejściowe pliki CSV i skrypty są zgodne z [SupChains/VN2 v1.0.1](https://github.com/SupChains/VN2/tree/41058c56e6e981f97f2a584a563f51ae8434d6a3). [Rekord danych w Zenodo](https://doi.org/10.5281/zenodo.23265416). Pakiet nie zawiera danych źródłowych, symulatora ani poszczególnych zamówień. Kod porównuje sumę kontrolną pobranego archiwum ZIP i sumy sześciu plików zamówień H86 z [wartościami odniesienia](code/checks.json).

Pierwotna weryfikacja trwała 2,51 s na jednym wątku procesora Intel Core i7-13700H i zużyła maksymalnie 156 MiB pamięci roboczej. Pomiar nie obejmuje eksperymentów na danych historycznych użytych do opracowania metody ani kontroli po symulacji. Kontrole po symulacji obejmują 12 okresów, symulację na publicznych danych, dwie serie po 10 000 losowań z porównaniem metod parami (według sklepów i według produktów) oraz 200 randomizacji sekwencji Sobola. Przebieg odniesienia dokumentują [kontrole symulacji](results/replay.txt), [kontrole numeryczne](results/math.txt), [łączne wyniki dla poszczególnych okresów](results/episodes.csv), [przedziały z porównań parami](results/bootstrap.csv), [diagnostyka](results/diagnostics.json) i [wyniki dla ziaren losowych](results/seeds.csv). Nie użyto asystenta dowodów formalnych. OpenAI Codex przygotował większość manuskryptu oraz wspierał opracowanie metody i weryfikację. Uwagi z przeglądów wykonanych przez Anthropic Claude pomogły wprowadzić poprawki.

## Licencje i cytowanie

Artykuł, ilustracje, dokumentacja i wyniki są dostępne na licencji [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Kod jest dostępny na [licencji MIT](LICENSES/MIT.txt). Zobacz [zakres licencji i zasady wskazywania autorstwa](LICENSE.md) oraz [metadane do cytowania](CITATION.cff).

Lepiarz, P. (2026). *Forecasting and lost-sales projection in the VN2 inventory challenge*. Futuriti Research, FR-0001, wersja 1.0.0. [https://doi.org/10.5281/zenodo.25429311](https://doi.org/10.5281/zenodo.25429311).

Źródło danych podajemy za N. Vandeputem (2025), [VN2 Inventory Planning Challenge](https://supchains.com/vn2-inventory-competition/). Konkurs zorganizował SupChains, a sponsorami byli Flieber, Daybreak i SupChains. [DOI zbioru danych](https://doi.org/10.5281/zenodo.23265105).
