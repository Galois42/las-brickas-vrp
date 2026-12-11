"""
Draw the figures used in the README from the files in results/.

Usage (from the repo root, after tools/run_all.py):
    python tools/visualize.py
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from validate import validate, load_city  # noqa: E402

RESULTS, ASSETS = ROOT / "results", ROOT / "assets"
INK, INK_2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, GREY = "#257de0", "#b5b5b5"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
    "axes.edgecolor": GRID, "axes.labelcolor": INK_2,
    "xtick.color": INK_2, "ytick.color": INK_2, "figure.dpi": 150,
})


def steps_of(name):
    return json.loads((RESULTS / f"{name}.json").read_text())["steps"]


def route_points(steps, truck=0):
    """Manhattan path (x first, then y) followed by one truck."""
    customers, warehouses = load_city()
    path, here = [], None
    for s in steps:
        action, *args = s.split()
        kv = dict(a.split("=") for a in args)
        if int(kv["truck"]) != truck or not action.startswith("move"):
            continue
        xy = (warehouses[int(kv["warehouse"])] if action == "move_to_warehouse"
              else customers[int(kv["customer"])])
        if here is None:  # trucks start at warehouse 0 on day 2
            here = warehouses[0]
            path.append((here["X"], here["Y"]))
        path.append((xy["X"], here["Y"]))
        path.append((xy["X"], xy["Y"]))
        here = xy
    return zip(*path)


def day2_routes():
    customers, warehouses = load_city()
    panels = [
        ("day2_grid_baseline", "Grid sweep (competition v1)"),
        ("day2_weighted_nearest_neighbor", "Weighted nearest neighbour (competition)"),
        ("day2_two_opt", "+ 2-opt (post-competition)"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.4))
    cx = [c["X"] for c in customers.values()]
    cy = [c["Y"] for c in customers.values()]
    for ax, (name, title) in zip(axes, panels):
        steps = steps_of(name)
        dist = validate(steps, 2).total_distance
        xs, ys = route_points(steps)
        ax.plot(xs, ys, color=BLUE, lw=0.55, solid_joinstyle="miter")
        ax.scatter(cx, cy, s=2, color=GREY, zorder=2)
        w = warehouses[0]
        ax.scatter([w["X"]], [w["Y"]], marker="s", s=70, color=INK,
                   edgecolor="white", linewidth=1.5, zorder=3)
        ax.set_title(f"{title}\n{dist:,} distance units", fontsize=11, loc="left")
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_aspect("equal")
        for side in ax.spines.values():
            side.set_visible(False)
    fig.text(0.01, 0.01, "Day 2: one truck, 1,000 customers, Manhattan distance. "
             "Black square = warehouse.", color=INK_2, fontsize=9)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.86, bottom=0.06, wspace=0.05)
    fig.savefig(ASSETS / "day2_routes.png")
    plt.close(fig)


def bar_chart(rows, title, xlabel, filename, note):
    """rows: (label, value, kind, why) with kind in {'competition', 'post', 'invalid'}."""
    fig, ax = plt.subplots(figsize=(9, 0.62 * len(rows) + 1.3))
    labels = [r[0] for r in rows][::-1]
    values = [r[1] for r in rows][::-1]
    kinds = [r[2] for r in rows][::-1]
    whys = [r[3] for r in rows][::-1]
    top = max(values)
    for i, (v, k, why) in enumerate(zip(values, kinds, whys)):
        ax.barh(i, v, height=0.62, color=GREY if k == "invalid" else BLUE,
                hatch="////" if k == "post" else None, edgecolor="white", linewidth=0)
        tag = f"  {why}" if why else ""
        ax.text(v + top * 0.01, i, f"{v:,}{tag}", va="center", fontsize=9.5, color=INK)
    ax.set_yticks(range(len(labels)), labels)
    ax.set_xlim(0, top * 1.42)
    ax.set_xlabel(xlabel)
    ax.xaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.set_xticklabels([])
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.set_title(title, loc="left", fontsize=12)
    fig.text(0.01, 0.01, note, color=INK_2, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(ASSETS / filename)
    plt.close(fig)


def day2_progress():
    rows = []
    for name, label, kind in [
        ("day2_grid_baseline", "Grid sweep", "competition"),
        ("day2_nearest_neighbor", "Nearest neighbour", "competition"),
        ("day2_weighted_nearest_neighbor", "Weighted nearest neighbour", "competition"),
        ("day2_two_opt", "Weighted NN + 2-opt", "post"),
    ]:
        why = "post-competition" if kind == "post" else ""
        rows.append((label, validate(steps_of(name), 2).total_distance, kind, why))
    bar_chart(rows, "Day 2: total distance per attempt (lower is better)",
              "distance units", "day2_progress.png",
              "Every bar re-scored by tools/validate.py on the official day_2.json.")


def day3_attempts():
    rows = []
    for name, label, kind, why in [
        ("day3_greedy_v1", "Greedy v1", "invalid", "invalid: trucks over capacity"),
        ("day3_greedy_v2", "Greedy v2", "competition", ""),
        ("day3_multifactor", "Multi-factor", "invalid", "invalid: orders left undelivered"),
        ("day3_multifactor_fixed", "Multi-factor, fixed", "post", "post-competition"),
    ]:
        rows.append((label, validate(steps_of(name), 3).max_truck_distance, kind, why))
    bar_chart(rows, "Day 3: longest truck route per attempt (lower is better)",
              "distance units", "day3_attempts.png",
              "Grey bars look shorter only because they break a rule "
              "(over capacity, or undelivered orders).")


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    day2_routes()
    day2_progress()
    day3_attempts()
    print("figures written to assets/")
