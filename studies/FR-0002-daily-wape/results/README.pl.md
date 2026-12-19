[English](README.md) · **Polski** · [Opis badania](../README.pl.md)

# FR-0002 · Weryfikacja wyników i zakres porównania

[Artykuł](../paper/F3-daily-WAPE.pdf) · [DOI](https://doi.org/10.5281/zenodo.25429509) · [Instrukcja odtworzenia](../code/README.pl.md)

## Przelicz wyniki

1. W pliku [daily.csv](daily.csv) zsumuj liczby wierszy kwalifikujących się do oceny dla wszystkich siedmiu dni. Suma wynosi 206 562. Oblicz średnią arytmetyczną każdej kolumny z wynikami, aby odtworzyć odpowiednią wartość dziennego WAPE z pliku [summary.csv](summary.csv). Licznik ważonego błędu procentowego ze znakiem (WPE) to prognoza minus sprzedaż. W kolumnie z wynikiem zagregowanym waga dnia zależy od sprzedaży w wierszach kwalifikujących się do oceny.
2. Sprawdź wyniki pierwotnego [testu na wydzielonym zbiorze](../code/reference/010-test/result.json) i [bootstrapu](../code/reference/010-test/diagnostics.json). W [raporcie z ponownego dopasowania](../code/reference/revision/scores.json) wybierz indeks daty sporządzenia prognozy 90. Klucze `full`, `d`, `w` i `dw` oznaczają odpowiednio pełny model oraz warianty bez przyszłych rabatów, bez przyszłych danych pogodowych i bez obu grup cech. Główny wynik wyniósł 27,0596535471%. Wariant bez przyszłych rabatów uzyskał 27,7445261388%.
3. Aby niezależnie sprawdzić wynik z danych surowych, uruchom dostarczone skrypty. [Skrypt weryfikacji SQL](../code/verify.py) odtwarza połączenie danych według daty, sklepu i produktu. Powtórzenie głównej procedury w osobnym katalogu odtworzyło wszystkie 15 [sum kontrolnych SHA-256](../code/reference/010-test/locked.json), w tym sumy czterech tablic prognoz. Wyniki SQL były zgodne do ośmiu miejsc po przecinku w zapisie procentowym. Powtórzenie wykonano na tym samym komputerze. Obejmowało ono sprawdzenie wybranego modelu.
4. Wyniki kontroli matematycznych znajdziesz w raportach z [pełnego wyliczenia przypadków](../code/reference/round2/exact.json), [analizy wrażliwości na dane treningowe](../code/reference/sensitivity.json), [obliczeń sum dla sklepów](../code/reference/round2/stores.json) i [parowanych testów kontrolnych](../code/reference/round2/controls.json). Pełne wyliczenie obejmuje 1 037 dopuszczalnych par list. W 478 z nich odwrotna kolejność jest niedopuszczalna.

## Zakres porównania na dzień 2026-12-19

[Dane OpenReward](https://api.openreward.ai/v1/environments/arXiv/freshretailnet50k/leaderboard) zawierały 53 wiersze. Wybraliśmy 15 wierszy z etykietą Overall i posortowaliśmy je rosnąco według błędu bezwzględnego. [Tabela wynikowa](openreward-overall.csv) podaje wersję źródła dla każdego wpisu. Pozostałe wiersze dotyczą podzbiorów. Wynik TFT + TimesNet równy 29,02% widnieje także w [tabeli 3 wersji 6](https://arxiv.org/html/2505.16319v6#S5.T3).

Szukaliśmy siedmiu dziennych prognoz sporządzonych w jednej dacie dla całego panelu 50 000 szeregów czasowych. Porównywane wyniki musiały opierać się na obserwowanej sprzedaży w wierszach kwalifikujących się do oceny od 26 czerwca do 2 lipca 2024 r. Przytoczone wartości nie pozwalają potwierdzić niższego wyniku w tych warunkach.

| Źródło | Podany wynik | Powód osobnego omówienia |
|---|---:|---|
| [Projekt prognozowania sprzedaży detalicznej](https://thanh-tai-435.github.io/projects/retail-forecasting.html) | Około 26,4% | Strona nie podaje dokładnych dat, zakresu panelu, zmiennej prognozowanej, warunków filtrowania ani sposobu agregacji. [Powiązane repozytorium](https://github.com/thanh-tai-435/TimeSeriesMrSu/blob/main/DoAnTimeSeries/fresh50k_forecasting/README.md) opisuje próbę 10% i tygodniowe sumy z uzupełnionymi brakami. Brak pewności, czy podany wynik pochodzi z tej procedury. |
| [Badanie symulacyjne, tabela 2](https://arxiv.org/html/2501.11996v4#S5.T2) | 26% | Zagregowany wynik symulacji ze zmienną prognozowaną, której braki uzupełniono. |
| [Azar, tabele 4–5](https://www.mdpi.com/2411-5134/11/5/89) | 32,79% i 29,36% | Prognozy rekurencyjne dla wszystkich wierszy i wyniki zagregowane dla wierszy z dostępnym towarem. |
| [Chen i Jin, s. 336–337](https://jtie.stekom.ac.id/index.php/jtie/article/download/594/371#page=13) | 29,27% | Autorzy sporządzają siedem prognoz na następny dzień, aktualizują dane historyczne i agregują błędy. |
| [Vertical Event LM](https://huggingface.co/saminbbkhan/vertical-event-lm-freshretail) | 29,48% | Ocena obejmuje tylko 2 000 szeregów czasowych. |
| [FreshRetailNet-LT](https://huggingface.co/spaces/Dingdong-Inc/FreshRetailNet-LT-Leaderboard) | Osobny ranking | Inne dane i inny okres oceny. |

Podana data oznacza koniec wyszukiwania. Opublikowane źródła mogą pomijać szczegóły. Lista może być niepełna. Autorzy benchmarku nie rozstrzygnęli tego porównania.
