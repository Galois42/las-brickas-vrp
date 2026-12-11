# The three hours, reconstructed

This timeline comes from file modification times on the laptop we used (16 March 2025) and from the scores the validator gives each file today.
Times are relative to the first saved solution. A file's time is when it was **last saved**, not when work on it started.

| Time | File | What happened | Validator says |
|---|---|---|---|
| T+0:00 | `solution_day2_fast.json` | First real submission for day 2: the grid sweep | 479,068, valid |
| T+0:05 | `opti.py` | Grid sweep solver, last save (kept as `competition/day2_grid_baseline.py`) | same |
| T+0:24 | `solution_day2_grid_2opt.json` | A refined grid tour. The code that produced it was not kept | 401,908, valid |
| T+0:35 | `solution_day3.json` | First day-3 attempt. Code not kept | invalid: over capacity, 6,084 units undelivered |
| T+0:44 | `solution_day3_simple.json` | Second day-3 attempt. Code not kept | invalid: 6,798 units undelivered |
| T+1:21 | `opti2.py` | Weighted nearest neighbour, built on Ethan's nearest-neighbour script | **181,682**, valid |
| T+1:31 | `solution_day2_enhanced.json` | Another day-2 variant from the same family | 354,930, valid |
| T+1:35 | `p3.py` | Ethan's day-3 greedy (kept as `day3_greedy_v1.py`) | invalid: over capacity |
| T+1:47 | `b.py` | Day-3 greedy with the capacity fix (kept as `day3_greedy_v2.py`) | 3,170,744 longest route, valid |
| T+1:51 | `a.py` | Day-3 multi-factor version (kept as `day3_multifactor.py`) | invalid: 2,277 units undelivered |

The day-1 solution was four lines, written as a test inside Ethan's day-2 script. It's saved as `competition/day1_warmup.json`.

## What the timeline shows

**The big win came from changing the algorithm, not from tuning it.** Refining the grid sweep took it from 479k to 402k. Switching to a nearest-neighbour construction took it to 184k in one step. Once the idea changed, the weighting term only added a bit more (181,682).

How much does α matter? Sweeping it afterwards on the day-2 data:

| α | 0.5 | 0.6 | **0.7** | 0.8 | 0.9 | 1.0 |
|---|---|---|---|---|---|---|
| distance | 203,744 | 187,620 | **181,682** | 186,838 | 184,606 | 181,946 |

Our choice of 0.7 happens to be the best value tested. But it's only 0.15% better than the pure nearest neighbour (α = 1.0). The honest reading: on this instance, the warehouse-distance term is a small tie-breaker, and most of the gain comes from building the tour greedily.

**Day 3 is where time ran out.** Every saved day-3 attempt before the last half hour breaks a rule. That pattern led to writing the validator after the competition: during the event, the only feedback was the server's response.

**The fastest-looking day-3 version was not valid.** `a.py` posted the shortest route of the day. But it got there by quietly dropping items whenever a warehouse would have to be revisited. With that shortcut removed (`improvements/day3_multifactor_fixed.py`), it's still the best valid day-3 solution in the repo.

## Post-competition additions

- `tools/validate.py`: an independent replay of the rules, so every attempt is scored on equal terms.
- `improvements/day2_two_opt.py`: 2-opt local search on top of the competition route, −12.3% (159,366).
- `improvements/day3_multifactor_fixed.py`: the 4-line fix described above.
