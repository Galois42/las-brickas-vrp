"""
Re-run every solver in the repo and score it with the same validator.

Each competition script is run exactly as written during the event: in a
temporary copy of data/ (the scripts open 'las_brickas.json' and 'day_N.json'
from the working directory), with its printed steps captured.

Usage (from the repo root):
    python tools/run_all.py

Writes results/<script>.json for each run and prints a results table.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from validate import validate  # noqa: E402

ACTIONS = ("load", "deliver", "move_to_customer", "move_to_warehouse")

# (script, day, author, note)
RUNS = [
    ("competition/day2_grid_baseline.py", 2, "Galois42", "10x10 grid sweep"),
    ("competition/day2_nearest_neighbor.py", 2, "Garklein", "nearest neighbour"),
    ("competition/day2_weighted_nearest_neighbor.py", 2, "Galois42", "weighted nearest neighbour (alpha=0.7)"),
    ("improvements/day2_two_opt.py", 2, "post-competition", "weighted NN + 2-opt"),
    ("competition/day3_greedy_v1.py", 3, "Garklein", "greedy, nearest stocked warehouse"),
    ("competition/day3_greedy_v2.py", 3, "Galois42", "greedy, weight-aware capacity + truck choice"),
    ("competition/day3_multifactor.py", 3, "Galois42", "multi-factor order/truck scoring"),
    ("improvements/day3_multifactor_fixed.py", 3, "post-competition", "multi-factor, order-dropping removed"),
]


def run_script(script):
    """Run a solver in a scratch copy of data/ and return its list of steps."""
    with tempfile.TemporaryDirectory() as tmp:
        for f in (ROOT / "data").glob("*.json"):
            shutil.copy(f, tmp)
        proc = subprocess.run([sys.executable, str(ROOT / script)], cwd=tmp,
                              capture_output=True, text=True, timeout=900)
        if proc.returncode != 0:
            raise RuntimeError(f"{script} failed:\n{proc.stderr}")
        written = list(Path(tmp).glob("solution_*.json"))
        if written:  # day2_grid_baseline.py saves its own file
            return json.loads(written[0].read_text())["steps"]
        steps = []
        for line in proc.stdout.splitlines():
            line = line.strip().rstrip(",").strip('"')
            if line.split(" ", 1)[0] in ACTIONS:
                steps.append(line)
        return steps


def main():
    out_dir = ROOT / "results"
    out_dir.mkdir(exist_ok=True)
    rows = []
    for script, day, author, note in RUNS:
        if script.endswith("day2_two_opt.py"):
            subprocess.run([sys.executable, str(ROOT / script)], check=True,
                           capture_output=True)
            steps = json.loads((out_dir / "day2_two_opt.json").read_text())["steps"]
        else:
            steps = run_script(script)
        name = Path(script).stem
        (out_dir / f"{name}.json").write_text(
            json.dumps({"dayNumber": day, "steps": steps}, indent=1))
        r = validate(steps, day)
        rows.append((script, day, author, note, r))
        print(f"{script:48s} {'VALID' if r.valid else 'INVALID':8s} "
              f"total={r.total_distance:>10,}  longest truck={r.max_truck_distance:>9,}")

    print("\n| Day | Script | Author | Approach | Valid | Total distance | Longest truck route |")
    print("|---|---|---|---|---|---|---|")
    for script, day, author, note, r in rows:
        print(f"| {day} | `{script}` | {author} | {note} | {'✅' if r.valid else '❌'} "
              f"| {r.total_distance:,} | {r.max_truck_distance:,} |")


if __name__ == "__main__":
    main()
