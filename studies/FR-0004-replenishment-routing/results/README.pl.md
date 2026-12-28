[English](README.md) · **Polski**

[FR-0004 · 1.0.0](../README.pl.md) · [DOI 10.5281/zenodo.25719181](https://doi.org/10.5281/zenodo.25719181)

# Wyniki i kontrola

W [ties.csv](ties.csv) każdy wiersz odpowiada jednemu z 40 plików Bath o numerach 120–159. Zsumuj kolumny przed wyliczeniem poprawy.

| Kolumna | Interpretacja |
|---|---|
| joint | Wspólne optimum numeryczne, 34 254 |
| returned | Pierwszy harmonogram LG po korekcie tras, 35 208 |
| favorable | Najlepszy remis ustalonego aktywnego LG, 34 939 |
| best_four | Najniższy z czterech dostępnych kosztów, 34 780 |

Redukcja to 100 × (1 − suma joint / suma porównawcza). Wyniki to 1,96% względem favorable i 1,51% względem best_four. Tylko aktywne LG ma zoptymalizowane remisy. Dodatnia wartość saving oznacza krótszą trasę modelu wspólnego. CSV podaje jednostki macierzy, a koszty tras w JSON liczymy w połówkach tych jednostek.

[Logi i trasy](tie_runs/) umożliwiają porównanie celu z granicą solvera. [Cztery kolejności](sensitivity.csv) i [cały zbiór](instances.csv) mają wspólne identyfikatory. Pole evidence równe open oznacza brak potwierdzenia optimum. [Luki](open_gaps.csv) opierają się na archiwalnych oszacowaniach.

[Kod i kontrola wyników](../code/README.pl.md) · [SHA-256](../SHA256SUMS)
