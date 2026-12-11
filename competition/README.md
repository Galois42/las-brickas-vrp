# Competition code

These files are the code from the 3-hour event, **left as written**: French and English comments, debug prints, different coding styles from two people working in parallel. It's a snapshot, not a showcase of clean code.

| File | Original name | Author | Day |
|---|---|---|---|
| `day1_warmup.json` | test block inside Ethan's `a.py` | Ethan Sue ([@Garklein](https://github.com/Garklein)) | 1 |
| `day2_grid_baseline.py` | `opti.py` | [@Galois42](https://github.com/Galois42) | 2 |
| `day2_nearest_neighbor.py` | `a.py` (Ethan's version) | Ethan Sue ([@Garklein](https://github.com/Garklein)) | 2 |
| `day2_weighted_nearest_neighbor.py` | `opti2.py` | [@Galois42](https://github.com/Galois42), starting from Ethan's script | 2 |
| `day3_greedy_v1.py` | `p3.py` | Ethan Sue ([@Garklein](https://github.com/Garklein)) | 3 |
| `day3_greedy_v2.py` | `b.py` | [@Galois42](https://github.com/Galois42) | 3 |
| `day3_multifactor.py` | `a.py` (final version) | [@Galois42](https://github.com/Galois42) | 3 |

## The only changes made for publication

- The team's API password is replaced with `<REDACTED>` (in `day2_grid_baseline.py` and `day2_nearest_neighbor.py`).
- In `day2_grid_baseline.py`, the call to the (now offline) competition API only runs if `CSGAMES_SUBMIT=1` is set.
- Files renamed to say what they do, and line endings normalised.

Everything else, bugs included, is untouched. The bugs are documented in the main README, and fixed versions live in `../improvements/`.

## Running

The scripts read `las_brickas.json` and `day_N.json` from the current folder and print the steps:

```bash
cd ../data
python ../competition/day3_greedy_v2.py
```

To run and score them all at once: `python tools/run_all.py` from the repo root.
