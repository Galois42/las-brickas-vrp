# Las Brickas: vehicle routing under a 3-hour clock

**🥈 2nd place out of 22 university teams, Optimization Competition, CS Games 2025**
Team **uOttaCommit**, University of Ottawa: [@Galois42](https://github.com/Galois42) and Ethan Sue ([@Garklein](https://github.com/Garklein))

![Python](https://img.shields.io/badge/Python-3.10+-257de0?logo=python&logoColor=white)
![Problem](https://img.shields.io/badge/problem-Vehicle%20Routing-191919)
![Result](https://img.shields.io/badge/result-2nd%20%2F%2022-c0c0c0)

Deliver Lego sets to 1,000 customers across a fictional city, with as little driving as possible.
We had three hours, a JSON API, and a problem that got harder every "day".

![Day 2 routes: grid sweep vs weighted nearest neighbour vs 2-opt](assets/day2_routes.png)

*Same customers, same truck. Left: our first attempt. Middle: what we submitted. Right: one post-competition improvement.*

<p align="center">
  <img src="assets/scoreboard_2025_optimization.png" alt="CS Games 2025 Optimization scoreboard, top 5: uOttaCommit 2nd with 97.5" width="780">
  <br>
  <sub>Official results on the <a href="https://scoreboard.csgames.org/">CS Games scoreboard</a> (select <i>2025 – Université Laval</i>, then <i>Optimization</i>). uOttaCommit: 97.5 / 100, 2nd of 22 teams.</sub>
</p>

---

## The problem

A city of 1,000 customers and 10 warehouses on a 5,000 × 5,000 grid. Trucks move with Manhattan distance.
A solution is a list of plain-text steps (`load`, `move_to_customer`, `deliver`, `move_to_warehouse`) that the organisers' server replays and scores.

| Day | Trucks | Warehouses | What makes it hard |
|---|---|---|---|
| 1 | 1 | 1 | Nothing: one customer, one Lego. A warm-up to test the submission format. |
| 2 | 1 | 1 | 1,000 customers, 12,519 units, unlimited capacity. A pure travelling-salesman tour. |
| 3 | 7 | 10 | Trucks hold 22 to 96 weight units, Lego sets weigh 1 to 9, and stock is split across warehouses with **zero slack** (12,583 units ordered, 12,583 in stock). |

Full details in [docs/PROBLEM.md](docs/PROBLEM.md).

## Results

Every number below is reproduced by `python tools/run_all.py`, which runs each script exactly as written during the event and replays its output through an independent validator ([tools/validate.py](tools/validate.py)).

### Day 2: one truck, 1,000 stops

![Day 2 progress](assets/day2_progress.png)

| Attempt | Author | Idea | Distance |
|---|---|---|---|
| [`day2_grid_baseline.py`](competition/day2_grid_baseline.py) | [@Galois42](https://github.com/Galois42) | Split the map into a 10×10 grid, visit cells closest to the warehouse first | 479,068 |
| [`day2_nearest_neighbor.py`](competition/day2_nearest_neighbor.py) | [@Garklein](https://github.com/Garklein) | Always drive to the closest unvisited customer | 184,160 |
| [`day2_weighted_nearest_neighbor.py`](competition/day2_weighted_nearest_neighbor.py) | [@Galois42](https://github.com/Galois42) | Closest customer, but penalise drifting away from the warehouse | **181,682** |
| [`day2_two_opt.py`](improvements/day2_two_opt.py) | post-competition | Weighted NN, then 2-opt local search | 159,366 |

During the competition, the route got **2.6× shorter** (−62%), from the grid sweep to the weighted nearest neighbour.

The weighted greedy scores every candidate customer `c` from the truck's position `p`:

```
score(c) = α · d(p, c) + (1 − α) · d(c, warehouse)        α = 0.7
```

The first term is the short-term move. The second keeps the tour from wandering far away and paying for a long drive home at the end.

### Day 3: seven trucks, ten warehouses, capacity limits

![Day 3 attempts](assets/day3_attempts.png)

| Attempt | Author | Idea | Valid | Longest truck route | Total distance |
|---|---|---|---|---|---|
| [`day3_greedy_v1.py`](competition/day3_greedy_v1.py) | [@Garklein](https://github.com/Garklein) | Serve orders in turn with the least-used truck, from the nearest stocked warehouse | ❌ over capacity | 2,494,586 | 17,277,586 |
| [`day3_greedy_v2.py`](competition/day3_greedy_v2.py) | [@Galois42](https://github.com/Galois42) | Weight-aware capacity, warehouse chosen on truck→warehouse→customer, orders sorted by proximity | ✅ | 3,170,744 | 22,067,678 |
| [`day3_multifactor.py`](competition/day3_multifactor.py) | [@Galois42](https://github.com/Galois42) | Orders ranked by distance, weight and warehouses needed; best order/truck pair among the top 5; fill up at each warehouse | ❌ undelivered orders | 2,229,740 | 14,335,924 |
| [`day3_multifactor_fixed.py`](improvements/day3_multifactor_fixed.py) | post-competition | Same as above, with one shortcut removed | ✅ | **2,979,818** | **19,201,678** |

Our scripts optimised the **longest truck route** (all trucks drive at once, so the day ends when the last one is home). The table also gives total distance.

## What the validator caught

Two of the day-3 scripts look better than they are. I only found out by writing a validator after the competition:

- **Greedy v1** subtracts the *number* of sets loaded from the remaining capacity instead of their *weight* (`left -= avail`). Trucks end up overloaded 2,234 times. Greedy v2 fixed it: `left -= max_possible * weights[setid]`.
- **Multi-factor** refuses to revisit a warehouse during one order and marks the item as done (`s["Quantity"] = 0`). Under time pressure that looked like a speed-up. It actually leaves **2,277 units undelivered across 509 customers**. Removing those 4 lines gives a valid solution that still beats Greedy v2 by 6% on the longest route and 13% on total distance.

That's why the repo has a validator: under a deadline, a score that looks better is not the same as a solution that is better.

## Run it

```bash
git clone https://github.com/Galois42/las-brickas-vrp.git
cd las-brickas-vrp
pip install -r requirements.txt
python tools/run_all.py        # re-run and score every attempt, write results/
python tools/visualize.py      # regenerate the figures in assets/
python tools/validate.py results/day2_two_opt.json
```

Each competition script can also be run on its own from the `data/` folder, the way it was run on the day:

```bash
cd data && python ../competition/day2_weighted_nearest_neighbor.py
```

## Repository layout

```
competition/    code exactly as written during the 3 hours (see competition/README.md)
improvements/   post-competition work, clearly separated
tools/          validator, batch runner, figures
data/           the city and the three daily instances, provided by CS Games
docs/           problem statement and the story of the 3 hours
assets/         figures
results/        written by tools/run_all.py (git-ignored)
```

## What I'd do next

- **Or-opt and 3-opt** moves on day 2; 2-opt alone already gave −12%.
- **Split the day-3 problem in two**: decide which warehouse serves which units (a transportation problem, solvable exactly as a linear program), then route each truck.
- **Benchmark against OR-Tools** to measure the gap between our heuristics and a dedicated solver.

## Credits

- **Ethan Sue** ([@Garklein](https://github.com/Garklein)), teammate: the original nearest-neighbour solver for day 2 and the first day-3 solver, which the later versions build on.
- **CS Games** organisers, for the problem and the data in `data/`.
- **Emilien Breton** and the **uOttawa Computer Science Club**, for making our participation possible.
