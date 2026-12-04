
# mlhrsm-01-data-parity — Data liberation and baseline parity (paper §VI-A, Tables I–II)

Frees the Peng et al. soil-moisture benchmark from `all.rda` / `rgdal` and checks that a plain-Python RF-40 behaves like the R baseline.

```bash
pip install -r requirements.txt
python src/liberate.py /path/to/mlhrsm_1.0/data/all.rda   # -> data/all.csv.gz (already committed; verified byte-for-byte reproducible)
python tests/test_invariants.py                            # schema, missingness, station-disjoint split
python src/parity.py                                       # -> results/parity.json (Tables I, II)
```
`src/rdaparse.py` is a small pure-Python reader for the XDR/bzip2 R serialization (data frames only) — no R needed.

## Facts established here (used by repos 2 and 3)
- 172,887 rows × 41 columns, 220 stations, 2016-03-01 to 2019-10-01.
- `Validation` (0/1) is **station-level**: 163 train / 57 test stations (~25% of rows, not 30%).
- Targets: surface = `VWC_5`, rootzone = `VWC_100`. Complete-case rows: surface 114,807 train / 37,231 test; rootzone 85,179 / 28,642.
- Features: 24 numeric covariates + 8 one-hot landcover = 32 columns (the set the package's own code feeds its model). The draft says 29 — unresolved.

## Parity result (RF-40, min leaf 10, mtry p/3, 5 seeds)
| Layer | R² (Python) | R² (R, from draft) | Δ | NSE (Python) | Bias |
|---|---|---|---|---|---|
| Surface | 0.656 | 0.625 | +0.031 | 0.643 | −0.014 |
| Rootzone | 0.560 | 0.552 | +0.008 | 0.557 | −0.007 |

Only R² reference values were available; NSE/bias/R columns in Tables I–II must be filled from Peng et al.
**Note:** the draft's "rootzone NSE = 0.042" is not reproduced; pooled test NSE here is ≈0.56.
