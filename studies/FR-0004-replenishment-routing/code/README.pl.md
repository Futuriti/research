[English](README.md) · **Polski**

[FR-0004 · 1.0.0](../README.pl.md) · [DOI 10.5281/zenodo.25719181](https://doi.org/10.5281/zenodo.25719181)

# Jak sprawdzić trasy i obliczenia

Pracuj w kopii katalogu FR-0004. Wykonaj polecenia z katalogu, który zawiera code, data i results. Pierwsze sześć testów wymaga tylko Pythona 3.10 lub nowszego. Nie włączaj opcji -O. Kontrole odtwarzają część tabel CSV.

```powershell
python -B code/check.py
python -B code/example.py
python -B code/public_audit.py
python -B code/revision.py
python -B code/sensitivity.py
python -B code/audit_ties.py
```

Oczekiwane wyniki to 620 wykonalnych planów, 94 zgodne zapisy solvera oraz 40 wygranych w porównaniu z najlepszym remisem aktywnego LG. Skrypty odtwarzają koszty, a dowód numeryczny odczytują z logów.

Do świeżych obliczeń zainstaluj [zależności](../requirements.txt). Model zapasów jest w [model.py](model.py), a trasy wyznacza [routing.py](routing.py). [replay.py](replay.py) sprawdza zapisy bez użycia generatora modelu. Pełny test remisów może zająć kilka godzin.

```powershell
python -B code/exact_batch.py
python -B code/audit_ties.py --runs tmp/tie_runs
```

[Pełne instrukcje i opcjonalna kontrola źródeł](../README.pl.md) · [Wyniki](../results/README.pl.md)
