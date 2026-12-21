[English](README.md) · **Polski**

# Futuriti Research

Futuriti Research to zespół badań stosowanych w spółce Futuriti, która tworzy xSale i Futuriti WMS. Łączymy badania operacyjne, optymalizację kombinatoryczną i sztuczną inteligencję, żeby rozwiązywać problemy magazynów i handlu internetowego.

## Wyniki badań

### Kompletacja zamówień · Droga o 10,16% krótsza niż w FDGA-Skip z CVRP

W jednofazowym teście średniego magazynu według modelu Zalando Futuriti Research uzyskało średnio **54 998,8 jednostki drogi**. [Najlepsza metoda Grosza i Schnaarsa z tabeli 7](https://arxiv.org/pdf/2611.24529v1#page=27) uzyskała **61 215,6**. To średnio o **6 216,8 jednostki mniej (10,16%)** na pięciu syntetycznych wejściach z ich generatora. Odtworzyliśmy średni wynik z publikacji. Względem lokalnej kontroli droga na pobraną sztukę spadła o **8,49%**.

**Czy krótsza trasa może zostawić więcej zamówień w kolejce?** Tak. W osobnej symulacji z napływem 2500 sztuk na fazę droga na ukończone zamówienie była o 14,19% krótsza niż przy dopełnianiu każdej partii. W ciągu 101 faz ukończyliśmy też średnio o 1975,4 zamówienia mniej. Gdy druga metoda również kończyła partię po osiągnięciu minimum, wymieniała zamówienia i zmieniała miejsca pobrań, nasza trasa na sztukę była o 4,48% krótsza przy limicie 50 zamówień i o 0,95% dłuższa przy limicie 250.

**Co może zmienić planista magazynu?** Na podstawie lokalizacji towarów i terminów wysyłki może zastąpić zamówienie wymagające objazdu innym, o tej samej liczbie sztuk, przy zaplanowanej trasie. W pilotażu należy zapewnić obsługę pilnych zamówień i mierzyć drogę na wysłaną sztukę oraz liczbę opóźnionych wysyłek.

**FR-0003** · Opublikowano 2026-12-21

- [Opis badania — Fewer picks or less travel per item? Evidence from zone picking](studies/FR-0003-zone-picking/README.pl.md)
- [Artykuł (PDF)](studies/FR-0003-zone-picking/paper/paper.pdf)
- [Kod i instrukcja odtworzenia wyników](studies/FR-0003-zone-picking/code/README.pl.md)
- [Wyniki i weryfikacja](studies/FR-0003-zone-picking/results/README.pl.md)
- [Zenodo · DOI 10.5281/zenodo.25506010](https://doi.org/10.5281/zenodo.25506010)
- Hexagon 2612.05659 · Zgłoszenie odebrane, trwa przetwarzanie

---

### Optymalizacja zapasów · Koszt o 2,50% niższy niż u zwycięzcy VN2

Gdy odtworzyliśmy sześć rund konkursu VN2 Inventory Planning Challenge, nasza metoda zamawiania towaru osiągnęła łączny koszt **3 669 EUR**. [Zwycięzca konkursu uzyskał 3 763,20 EUR](https://github.com/SupChains/VN2/blob/41058c56e6e981f97f2a584a563f51ae8434d6a3/README.md). To różnica **94,20 EUR** na naszą korzyść. Symulację przeprowadziliśmy po zakończeniu konkursu, poza oficjalnym rankingiem.

**Ile towaru zostawało na półkach?** Na koniec ocenianego tygodnia w sklepach pozostawało średnio **1 950 sztuk** łącznie dla 599 par sklep–produkt. Symulator naliczył 2 340 EUR za utrzymanie zapasu i 1 329 EUR za utraconą sprzedaż. Szukaliśmy równowagi między tymi kosztami. Nadal pozostaje pytanie, jaki najmniejszy zapas wystarczy do utrzymania określonej dostępności towaru.

**Co to zmienia w zakupach?** Dostawa w przyszłym tygodniu nie odzyska dzisiejszej utraconej sprzedaży. Nasza metoda szacuje, ile towaru pozostanie na półce, gdy dotrze kolejne zamówienie. W przykładzie opisanym w pracy wystarczy dziś zamówić cztery sztuki zamiast sześciu. Udowodniliśmy też, jak duży może być błąd oszacowania kosztu przy ustalonej wielkości zamówienia, gdy planista zastępuje niepewną utraconą sprzedaż jej średnią. Wyznaczonej granicy nie da się ogólnie obniżyć.

**FR-0001** · Opublikowano 19 grudnia 2026 r.

- [Opis badania — Prognozowanie i szacowanie utraconej sprzedaży w konkursie VN2](studies/FR-0001-vn2-inventory/README.pl.md)
- [Artykuł naukowy (PDF po angielsku)](studies/FR-0001-vn2-inventory/paper/VN2-Lepiarz.pdf)
- [Kod i instrukcja odtworzenia wyników](studies/FR-0001-vn2-inventory/code/README.pl.md)
- [Wyniki i zestawienie kosztów](studies/FR-0001-vn2-inventory/results/summary.csv)
- [Zenodo · DOI 10.5281/zenodo.25429311](https://doi.org/10.5281/zenodo.25429311)
- [Hexagon 2612.04469v1](https://hexagonmath.org/2612.04469v1) · Opublikowano

---

### Prognozowanie sprzedaży detalicznej · Błąd mniejszy o 6,76% na danych FreshRetailNet-50K

Błąd naszej prognozy na siedem dni wyniósł **27,06%**. [Najlepszy wynik ogólny w oryginalnej publikacji](https://arxiv.org/html/2505.16319v6#S5.T3) to **29,02%**. Różnica wynosi **1,96 punktu procentowego**, czyli **6,76%** względem wyniku odniesienia. Mierzyliśmy, jak duże były pomyłki prognozy w stosunku do sprzedaży. W tym celu obliczyliśmy ważony bezwzględny błąd procentowy (WAPE) dla każdego dnia i uśredniliśmy wyniki.

**Co jeśli promocje nie są jeszcze ustalone?** Po ponownym wytrenowaniu modelu bez informacji o przyszłych rabatach błąd wyniósł **27,74%**. To nadal mniej niż w publikacji. Test obejmował jeden tydzień. Dla każdego produktu w danym sklepie ocenialiśmy tylko dni bez zarejestrowanych braków towaru. Porównanie opiera się na opublikowanych wynikach, poza oficjalnym rankingiem.

**Co to zmienia w zakupach?** Jeśli do południa sklep sprzedał wszystkie pięć opakowań sałaty, nie wiemy, ile osób chciało ją kupić po południu. Przy zamawianiu towaru na jutro warto uwzględnić, przez ile godzin sałata była dostępna. W pilotażu można sprawdzić, ile żywności pozostaje niesprzedanej i jak długo półki stoją puste.

**FR-0002** · Opublikowano 19 grudnia 2026 r.

- [Opis badania — Dzienny WAPE, gdy brakuje powiązania między sprzedażą produktu a sumą sprzedaży](studies/FR-0002-daily-wape/README.pl.md)
- [Artykuł naukowy (PDF po angielsku)](studies/FR-0002-daily-wape/paper/F3-daily-WAPE.pdf)
- [Kod i instrukcja odtworzenia wyników](studies/FR-0002-daily-wape/code/README.pl.md)
- [Wyniki i porównania](studies/FR-0002-daily-wape/results/README.pl.md)
- [Zenodo · DOI 10.5281/zenodo.25429509](https://doi.org/10.5281/zenodo.25429509)
- [Hexagon 2612.04471v1](https://hexagonmath.org/2612.04471v1) · Opublikowano

---

## Cytowanie i kontakt

W opisie każdej pracy znajdziesz zalecany sposób cytowania. Podaj też wersję, z której korzystasz. Pytania o badania kieruj do zespołu Futuriti Research na adres [research@futuriti.pl](mailto:research@futuriti.pl).

## Licencje

Ten dokument udostępniamy na licencji [CC BY 4.0](studies/FR-0001-vn2-inventory/LICENSES/CC-BY-4.0.txt). Licencje na artykuł, kod i wyniki znajdziesz w folderze danej pracy.
