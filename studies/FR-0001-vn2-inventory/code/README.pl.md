[English](README.md) · **Polski** · [Opis badania](../README.pl.md)

# Odtwórz wynik VN2 H86

Przemysław Lepiarz · Futuriti Research · [FR-0001, v1.0.0](https://doi.org/10.5281/zenodo.25429311)

Kod jest dostępny na licencji MIT. Dokumentacja i wyniki są dostępne na licencji CC BY 4.0.

Pakiet odtwarza retrospektywną symulację H86 w symulatorze organizatora.
Zawiera kod źródłowy H86, skrypt do odtworzenia symulacji i referencyjne sumy kontrolne SHA-256.

## Uruchomienie

Użyj Pythona 3.14 i zainstaluj wskazane wersje zależności w czystym środowisku.
W uruchomieniu referencyjnym użyto Pythona 3.14.3 w systemie Windows z jednym wątkiem obliczeniowym.

1. Pobierz [archiwum VN2 organizatora](https://supchains.com/downloads/vn2-inventory-competition.zip) jako `vn2.zip`.
2. Uruchom poniższe polecenia z katalogu pakietu. W razie potrzeby dostosuj ścieżkę do archiwum.

   ```sh
   python -m pip install -r requirements.txt
   python run.py --archive vn2.zip
   ```

Skrypt porównuje sumy kontrolne archiwum ZIP i oryginalnego kodu H86 z wartościami w pliku [checks.json](checks.json).
Rozpakowuje zweryfikowane archiwum do katalogu tymczasowego, uruchamia funkcję `vn2_play.play` organizatora dla H86 i dostarczonej metody odniesienia, a następnie usuwa pliki tymczasowe.
Symulator organizatora przekazuje metodzie H86 dane o sprzedaży i dostępności do końca poprzedniej rundy, hierarchię produktów i sklepów oraz stan zapasów wynikający z wcześniejszych decyzji H86.

Dodaj `--orders orders`, aby zapisać sześć zweryfikowanych plików H86 w nowym katalogu.
Pliki są zapisane w UTF-8 z zakończeniami wierszy LF. Skrypt sprawdza sumy kontrolne SHA-256 dla plików z zakończeniami LF i odpowiadające im sumy dla plików z zakończeniami CRLF z pierwotnego uruchomienia w systemie Windows.

## Oczekiwane wyniki

| Metoda | Faza przygotowawcza, tygodnie 1–2 | Faza oceniana, tygodnie 3–8 |
|---|---:|---:|
| H86 | 913,80 EUR | 3 669,00 EUR |
| Metoda odniesienia organizatora | 913,80 EUR | 4 334,00 EUR |

Każdy z sześciu plików zawiera 599 decyzji. Wyniki dotyczą jednego publicznego przebiegu odtworzonego po konkursie.

Dodaj `--history`, aby sprawdzić 12 epizodów historycznych na podstawie 157 tygodni dostępnych przed pierwszą rundą. Tygodnie oceny nie nakładają się. Epizody korzystają częściowo z tych samych danych do trenowania.
W każdym oknie obowiązują czas realizacji zamówień i reguły kosztowe VN2. Zapas początkowy oblicza się na podstawie poprzednich 13 tygodni.
Średni koszt H86 wynosi 4 302,03 EUR, a odchylenie standardowe z próby wynosi 863,70 EUR. Średni koszt historyczny metody odniesienia wynosi 5 372,53 EUR.
Te okna posłużyły do wyboru metody. Ta opcja sprawdza też wszystkie wiersze z etapu doboru metody w tabeli 2 oraz 24 porównania w analizie wrażliwości z nakładającymi się oknami. W tym poleceniu warianty z etapu doboru metody korzystają wyłącznie z danych sprzed konkursu.

## Cytowanie danych

Vandeput, N. (2025). *VN2 Inventory Planning Challenge*. Organizator: Nicolas Vandeput (SupChains). Sponsorzy: Flieber, Daybreak i SupChains.
[Strona konkursu](https://supchains.com/vn2-inventory-competition/).

Organizator zezwala na swobodne wykorzystanie danych i prosi o cytowanie konkursu.
Konkurs odbył się na platformie [DataSource.ai](https://www.datasource.ai/en/home/data-science-competitions-for-startups/vn2-inventory-planning-challenge/description). Pobierz dane i skrypty organizatora z oryginalnego archiwum.

Zawartość 13 plików CSV i trzech skryptów w Pythonie była identyczna bajt po bajcie z plikami w [SupChains/VN2 v1.0.1](https://github.com/SupChains/VN2/tree/41058c56e6e981f97f2a584a563f51ae8434d6a3). Zobacz [Zenodo](https://doi.org/10.5281/zenodo.23265105) i [rekord wersji](https://doi.org/10.5281/zenodo.23265416). Dane i dokumentacja organizatora są dostępne na licencji CC BY 4.0, a jego kod jest dostępny na licencji MIT. Wydanie z GitHuba i pakiet do bezpośredniego pobrania są inaczej spakowane. Weryfikacja wymaga pakietu do bezpośredniego pobrania.

## Analizy uzupełniające

Uruchom `python revision.py --archive vn2.zip --out results` z nowym katalogiem wyjściowym.
Polecenie ponownie sprawdza sumy kontrolne sześciu plików zamówień H86. Porównuje wszystkie zamówienia metody odniesienia z czterotygodniowym pokryciem zapasu z zamówieniami symulatora organizatora. Wykonuje też testy kontrolne po odtworzeniu symulacji. Skrypt porównuje 17 wartości pokrycia w pierwotnych oknach doboru metody przed odtworzeniem przebiegu konkursu. Zestaw wartości ustalono po zapoznaniu się z pierwotnym wynikiem. Nie wydzielono nowego zbioru danych do niezależnego testu.

- `episodes.csv` zawiera 42 wiersze dla każdego punktu startowego, w tym powtórzoną kontrolę dla p = 0,750. Punkt startowy 157 odpowiada publicznemu przebiegowi. Trzy wiersze z zamianą elementów uzupełniają porównanie kombinacji prognoz i reguł zamawiania względem H86. We wszystkich trzech dla produktu 23 pozostaje metoda H86. Pole `holding` podaje koszt utrzymania zapasu w EUR, `lost` podaje utraconą sprzedaż w sztukach, a `last` podaje wielkość zamówień w szóstej rundzie.
- `summary.csv` zestawia wynik odtworzonej symulacji ze średnią historyczną i odchyleniem standardowym z próby. Wybrane pokrycie wynosi 3,125 tygodnia. Koszt odtworzonego przebiegu wynosi 3 834 EUR przy tym pokryciu i 3 672,80 EUR przy użyciu wyłącznie zagregowanej funkcji straty.
- `bootstrap.csv` podaje sparowane różnice względem H86 w odtworzonym przebiegu. Ponowne losowanie próbek zachowuje prognozy, zamówienia i zaobserwowane wyniki.
- `service.csv` zawiera porównanie wykonane po analizie wyników. Obejmuje 126 wartości pokrycia dla metody odniesienia, od 3,625 do 3,750 tygodnia, co 0,001 tygodnia. Skrypt wybiera wartość, która daje liczbę utraconych sztuk najbliższą wynikowi odtworzonego przebiegu. Przy remisie wybiera krótsze pokrycie. Osobno interpoluje między wartościami skrajnymi. Oba obliczenia zachowują reguły zamawiania.
- `seeds.csv` zmienia randomizację sekwencji Sobola tylko dla pięciu par. Koszty pozostałych par pozostają stałe.
- `diagnostics.json` zawiera koszty końcowe modelu dla tych samych 594 stanów i miary jakości prognoz dla nakładających się prognoz historycznych. Definicje są w artykule.

Aby szybko sprawdzić dostarczone wyniki zagregowane, uruchom `python check_results.py ../results` z katalogu kodu. Aby sprawdzić wyniki wygenerowane ponownie, uruchom `python check_results.py results`. Skrypt sprawdza porównanie z H55, odcinki i porównanie przy dopasowanym poziomie obsługi bez archiwum VN2. Weryfikacja oryginalnych zamówień wymaga dodatkowego sprawdzenia.

Zachowane moduły są identyczne bajt po bajcie z oryginałami, łącznie z polskimi komentarzami i nieaktywnymi gałęziami kodu eksperymentalnego. Pakiet obejmuje odtworzenie wyników po zakończeniu wcześniejszych poszukiwań wariantów.

## Sprawdzenia matematyczne

Uruchom `python check_math.py`, aby wyliczyć skończone przykłady dla dwóch tożsamości, porównać wzór Poissona z sumowaniem bezpośrednim, odtworzyć rysunek 1 i sprawdzić nierówności kosztów dla niezależnych i stowarzyszonych rozkładów skończonych. Skrypt porównuje także dokładne kwantyle popytu netto i koszty diagnostyczne z wartościami z sumowania bezpośredniego. Są to sprawdzenia numeryczne.
Dowody analityczne są w artykule. Kod powstał z pomocą OpenAI Codex.
