**English** · [Polski](README.pl.md) · [Study overview](../README.md)

# Reproduce the FreshRetailNet-50K study

Code and reference reports for *Daily WAPE with unpaired sales and totals: Regret for one series and evidence from a retail panel*, by Przemysław Lepiarz (Futuriti Research). Contact [research@futuriti.pl](mailto:research@futuriti.pl).

[Paper DOI 10.5281/zenodo.25429509](https://doi.org/10.5281/zenodo.25429509) · [Study](../README.md) · [Benchmark comparison](../results/)

## Check the mathematical examples

Run from this directory with Python. The finite check uses only the standard library and takes no dataset or trained model.

```powershell
python hexagon/round2/exact.py
```

Compare the generated `hexagon/round2/exact.json` with [the reference report](reference/round2/exact.json). The script checks 1,037 feasible instances by complete enumeration and verifies the example forecast `19/9` with regret `4/135`.

## Reproduce the benchmark

The reference environment was 64-bit Windows with Python 3.14.3 and the versions in [requirements.txt](requirements.txt). Start in a fresh checkout or copy of this directory. The scripts generate data arrays, forecasts, and reports alongside the source.

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe hexagon/reproduce.py
```

The driver downloads both Parquet inputs if needed and checks their SHA-256 digests against [the manifest](data/manifest.json). For an offline run, install the pinned packages from local wheels and place the pinned `train.parquet` and `eval.parquet` files in `data/`. Keep Python assertions enabled.

The default run prepares the training panel, tests the feature cutoff, runs the training-data sensitivity analysis, forecasts the seven-day evaluation window and checks the reported scores. The forecast stage reads only the permitted evaluation covariates. The scoring stage reads sales and stockout labels after the forecasts are locked. `verify.py` independently joins predictions to labels by store, product and date and recalculates the metrics in SQL.

Choose one command per fresh copy.

| Command argument for `hexagon/reproduce.py` | Coverage |
|---|---|
| No argument | Locked holdout forecasts, independent scoring, store bootstrap and training sensitivity |
| `--validation` | Default run plus model selection, calibration and ablations |
| `--revision` | Validation run plus forward median rules, three inverse-denominator fits, 27 feature-removal fits and the final diagnostic replay |

The driver runs jobs sequentially and requests one computational thread per job. The original holdout forecast workers took about 272 and 245 seconds, with peak process memory of about 577 and 779 MB. The revision run performs additional fits. The primary numerical score comparison uses a tolerance of `1e-6` percentage points. The final replay requires exact hashes for 30 revision forecast arrays. The hardware or library versions can affect those hashes even when scores match within tolerance.

## Find the reported results

| Result | Main entry point or reference |
|---|---|
| Training sensitivity and unpaired assignments | [sensitivity.py](hexagon/sensitivity.py) and [sensitivity.json](reference/sensitivity.json) |
| Locked holdout from 26 June to 2 July 2024 | [holdout plan](010-test/plan.json) and [holdout scores](reference/010-test/result.json) |
| Paired bootstrap over 21 dates, with 2,000 store resamples | [controls.py](hexagon/round2/controls.py) and [controls.json](reference/round2/controls.json) |
| Forward median rules and the feature removals at the three forecast origins | [median scores](reference/revision/medians.json) and [revision scores](reference/revision/scores.json) |
| Store-level feasibility, midpoint agreement and shuffled historical weights | [round-two references](reference/round2/) |

Forecast arrays sort rows by store and then product. The seven columns represent consecutive forecast dates. In the revision reports, indices 76, 83 and 90 correspond to forecast origins on 12, 19 and 26 June 2024. The feature-removal codes `d`, `w` and `dw` omit future discount, weather or both. Historical values and the activity flag remain. The forward comparisons are exploratory because they reuse already examined evaluation windows.

The score averages daily weighted absolute percentage error (WAPE) over seven dates and includes only rows with zero recorded stockout hours in the benchmark window. The benchmark provides future discount and weather values for the main forecast. Their operational availability is unverified. The paper cites the published Temporal Fusion Transformer (TFT) score from Table 3. This package reproduces the study's models and local controls. [FreshRetailNet-50K paper, Table 3](https://arxiv.org/html/2505.16319v6#S5.T3) · [Baseline evaluation code](https://github.com/Dingdong-Inc/frn-50k-baseline/blob/8af694a09a5a427d1d50648d348c022565a781f2/demand_forecasting/TFT/predictTFT.py)

## Data and license

The code is available under the [MIT License](LICENSE). Dingdong-Inc provides FreshRetailNet-50K separately under CC BY 4.0. This package contains the pinned input manifest and reference reports. It includes no raw data, prediction arrays or model weights. Local transformations include sorting, conversion to arrays, availability filtering, aggregation and feature derivation. [Pinned FreshRetailNet-50K revision](https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K/tree/c374e85975c82816c495acfa904cc55ab14a47d3) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
