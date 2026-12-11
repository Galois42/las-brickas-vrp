"""
Post-competition improvement for day 2: weighted nearest neighbour + 2-opt.

Step 1 rebuilds the exact route of competition/day2_weighted_nearest_neighbor.py
(greedy, score = alpha * dist(current, c) + (1 - alpha) * dist(c, warehouse)).

Step 2 applies 2-opt local search: repeatedly reverse a segment of the route
whenever doing so shortens the tour, until no reversal helps. With Manhattan
distances a reversal of route[i..j] changes the length by
    d(a, c) + d(b, e) - d(a, b) - d(c, e)
where a=route[i-1], b=route[i], c=route[j], e=route[j+1].
Each pass checks all (i, j) pairs, vectorised with numpy.

Usage (from the repo root):
    python improvements/day2_two_opt.py            # writes results/day2_two_opt.json
"""
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
ALPHA = 0.7


def load():
    city = json.loads((ROOT / "data" / "las_brickas.json").read_text())
    day = json.loads((ROOT / "data" / "day_2.json").read_text())
    xy = {c["Id"]: (c["Coordinates"]["X"], c["Coordinates"]["Y"]) for c in city["Customers"]}
    wh_id = day["Warehouses"][0]["Id"]
    wh = next((w["Coordinates"]["X"], w["Coordinates"]["Y"])
              for w in city["Warehouses"] if w["Id"] == wh_id)
    return day, xy, wh_id, wh


def manhattan(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1])


def weighted_nearest_neighbor(customers, xy, wh):
    """Same greedy as the competition script (same tie-breaking order)."""
    route, here, left = [], wh, list(customers)
    while left:
        best = min(left, key=lambda c: ALPHA * manhattan(here, xy[c])
                   + (1 - ALPHA) * manhattan(xy[c], wh))
        route.append(best)
        left.remove(best)
        here = xy[best]
    return route


def tour_length(pts):
    return int(np.abs(np.diff(pts, axis=0)).sum())


def main():
    day, xy, wh_id, wh = load()
    truck = day["Trucks"][0]["Id"]
    customers = [c["Id"] for c in day["Customers"]]

    route = weighted_nearest_neighbor(customers, xy, wh)
    start = np.array([wh] + [xy[c] for c in route] + [wh])
    # carry customer ids along with their coordinates through the reversals
    ids = np.array([-1] + route + [-1])
    pts = np.column_stack([start, ids])
    before = tour_length(start)

    # 2-opt: each pass tries every segment start i and finds the best end j
    # in one vectorised step; ids follow their coordinates because they share rows
    result = pts.copy()
    n = len(result)
    improved = True
    while improved:
        improved = False
        for i in range(1, n - 2):
            a, b = result[i - 1, :2], result[i, :2]
            c, e = result[i + 1:n - 1, :2], result[i + 2:n, :2]
            delta = (np.abs(a - c).sum(1) + np.abs(b - e).sum(1)
                     - np.abs(a - b).sum() - np.abs(c - e).sum(1))
            j = int(np.argmin(delta))
            if delta[j] < 0:
                j += i + 1
                result[i:j + 1] = result[i:j + 1][::-1].copy()
                improved = True
    after = tour_length(result[:, :2])
    new_route = [int(c) for c in result[1:-1, 2]]

    orders = {c["Id"]: c["Orders"] for c in day["Customers"]}
    need = defaultdict(int)
    for c in day["Customers"]:
        for o in c["Orders"]:
            need[o["LegoId"]] += o["Quantity"]
    steps = [f"load truck={truck} quantity={q} lego={l}" for l, q in need.items()]
    for c in new_route:
        steps.append(f"move_to_customer truck={truck} customer={c}")
        steps += [f"deliver truck={truck} quantity={o['Quantity']} lego={o['LegoId']}"
                  for o in orders[c]]
    steps.append(f"move_to_warehouse truck={truck} warehouse={wh_id}")

    out = ROOT / "results" / "day2_two_opt.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"dayNumber": 2, "steps": steps}, indent=1))
    print(f"weighted nearest neighbour : {before:,}")
    print(f"after 2-opt                : {after:,}  ({(after - before) / before:+.1%})")
    print(f"written to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
