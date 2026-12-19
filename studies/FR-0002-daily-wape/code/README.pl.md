[English](README.md) · **Polski** · [Opis badania](../README.pl.md)

# Jak odtworzyć badanie FreshRetailNet-50K

Kod i raporty referencyjne do pracy *Daily WAPE with unpaired sales and totals: Regret for one series and evidence from a retail panel*. Autor to Przemysław Lepiarz (Futuriti Research). Kontakt przez [research@futuriti.pl](mailto:research@futuriti.pl).

[DOI artykułu 10.5281/zenodo.25429509](https://doi.org/10.5281/zenodo.25429509) · [Badanie](../README.pl.md) · [Porównanie wyników benchmarku](../results/README.pl.md)

## Sprawdź przykłady matematyczne

Uruchom polecenie w tym katalogu. Skrypt sprawdza skończony zbiór przypadków. Korzysta wyłącznie z biblioteki standardowej Pythona i nie wymaga danych ani wytrenowanego modelu.

```powershell
python hexagon/round2/exact.py
```

Porównaj wygenerowany plik `hexagon/round2/exact.json` z [raportem referencyjnym](reference/round2/exact.json). Skrypt wylicza wszystkie 1 037 dopuszczalnych przypadków i weryfikuje przykładową prognozę `19/9` oraz odpowiadający jej żal (regret) `4/135`.

## Odtwórz benchmark

Środowisko referencyjne to 64-bitowy Windows z Pythonem 3.14.3 i wersjami pakietów z pliku [requirements.txt](requirements.txt). Użyj świeżej kopii repozytorium lub kopii tego katalogu. Skrypty zapisują tablice danych, prognozy i raporty obok plików źródłowych.

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe hexagon/reproduce.py
```

Skrypt główny pobiera oba pliki wejściowe w formacie Parquet, jeśli ich brakuje, i porównuje ich sumy SHA-256 z [manifestem](data/manifest.json). Aby uruchomić skrypt bez dostępu do sieci, zainstaluj wskazane wersje pakietów z lokalnych plików wheel. Umieść pliki `train.parquet` i `eval.parquet` w wersjach z manifestu w katalogu `data/`. Uruchom Pythona z włączonymi asercjami.

Domyślne uruchomienie przygotowuje panel treningowy, sprawdza granicę dostępności cech, bada wrażliwość na dane treningowe, generuje prognozy na siedem dni oceny i sprawdza podane wyniki. Na etapie prognozowania skrypt odczytuje tylko dozwolone zmienne objaśniające dla okresu oceny. Na etapie oceny odczytuje dane o sprzedaży i brakach towaru dopiero po ustaleniu prognoz. Skrypt `verify.py` niezależnie łączy prognozy z danymi referencyjnymi według sklepu, produktu i daty, a następnie przelicza metryki w SQL.

Dla każdej świeżej kopii wybierz jeden wariant polecenia.

| Argument skryptu `hexagon/reproduce.py` | Zakres |
|---|---|
| Bez argumentu | Ustalone prognozy dla wydzielonego zbioru testowego, niezależna ocena, bootstrap z losowaniem sklepów i analiza wrażliwości na dane treningowe |
| `--validation` | Zakres domyślny oraz wybór modelu, kalibracja i testy z pomijaniem elementów |
| `--revision` | Zakres walidacji oraz reguły mediany dla kolejnych dat prognozy, trzy dopasowania z odwrotnością mianownika, 27 dopasowań po usunięciu cech i końcowe powtórzenie diagnostyczne |

Skrypt główny uruchamia zadania po kolei i żąda jednego wątku obliczeniowego na zadanie. Dwa procesy prognozowania w pierwotnym teście trwały około 272 i 245 sekund. Szczytowe zużycie pamięci wyniosło odpowiednio około 577 i 779 MB. Wariant `--revision` wykonuje dodatkowe dopasowania. Główne porównanie wyników stosuje tolerancję `1e-6` punktu procentowego. Końcowe powtórzenie wymaga dokładnej zgodności sum kontrolnych 30 tablic prognoz z wariantu `--revision`. Sprzęt lub wersje bibliotek mogą wpłynąć na sumy nawet wtedy, gdy wyniki mieszczą się w tolerancji.

## Znajdź podane wyniki

| Wynik | Główny skrypt lub plik referencyjny |
|---|---|
| Wrażliwość na dane treningowe i przypisania bez znanych par | [sensitivity.py](hexagon/sensitivity.py) i [sensitivity.json](reference/sensitivity.json) |
| Ustalony test na wydzielonym zbiorze od 26 czerwca do 2 lipca 2024 r. | [Plan testu](010-test/plan.json) i [wyniki testu](reference/010-test/result.json) |
| Bootstrap parowany dla 21 dat z 2 000 losowań prób sklepów | [controls.py](hexagon/round2/controls.py) i [controls.json](reference/round2/controls.json) |
| Reguły mediany i testy po usunięciu cech dla trzech dat sporządzenia prognozy | [Wyniki median](reference/revision/medians.json) i [wyniki wariantu `--revision`](reference/revision/scores.json) |
| Dopuszczalność przypisań na poziomie sklepu, zgodność punktów środkowych i przetasowane wagi historyczne | [Pliki referencyjne drugiej rundy](reference/round2/) |

Wiersze tablic prognoz są uporządkowane według sklepu, a następnie produktu. Siedem kolumn odpowiada kolejnym dniom prognozy. W raportach wariantu `--revision` indeksy 76, 83 i 90 odpowiadają datom sporządzenia prognozy 12, 19 i 26 czerwca 2024 r. Kody `d`, `w` i `dw` oznaczają pominięcie odpowiednio przyszłych rabatów, przyszłych danych pogodowych lub obu grup cech. Wartości historyczne i znacznik aktywności pozostają w modelu. Porównania dla kolejnych dat prognozy mają charakter eksploracyjny, ponieważ ponownie wykorzystują okresy oceny, które już zbadano.

Wynik to średnia dziennego ważonego bezwzględnego błędu procentowego (WAPE) z siedmiu dni. Obejmuje tylko wiersze z zerową liczbą zarejestrowanych godzin braku towaru w okresie benchmarku. Benchmark udostępnia przyszłe rabaty i dane pogodowe na potrzeby głównej prognozy. Dostępność tych danych w rzeczywistych warunkach pozostaje niepotwierdzona. Artykuł przytacza opublikowany wynik modelu Temporal Fusion Transformer (TFT) z tabeli 3. Pakiet odtwarza modele badania i lokalne testy kontrolne. [Artykuł FreshRetailNet-50K, tabela 3](https://arxiv.org/html/2505.16319v6#S5.T3) · [Kod oceny modelu odniesienia](https://github.com/Dingdong-Inc/frn-50k-baseline/blob/8af694a09a5a427d1d50648d348c022565a781f2/demand_forecasting/TFT/predictTFT.py)

## Dane i licencja

Kod jest dostępny na [licencji MIT](LICENSE). Dingdong-Inc udostępnia FreshRetailNet-50K osobno na licencji CC BY 4.0. Pakiet zawiera manifest wskazujący wersje danych wejściowych i raporty referencyjne. Pakiet nie zawiera danych surowych, tablic prognoz ani wag modeli. Przetwarzanie lokalne obejmuje sortowanie, konwersję do tablic, filtrowanie według dostępności towaru, agregację i wyznaczanie cech. [Wersja FreshRetailNet-50K użyta w badaniu](https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K/tree/c374e85975c82816c495acfa904cc55ab14a47d3) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
