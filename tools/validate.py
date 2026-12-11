"""
Las Brickas solution validator.

Replays a list of steps (the same text format the CS Games API accepted) and
checks every rule of the problem:

  * a truck can only `load` at a warehouse and only what that warehouse has in stock
  * a truck can never carry more weight than its capacity
  * a truck can only `deliver` at a customer and only what it is carrying
  * every customer must receive exactly what they ordered
  * every truck must end the day at its home warehouse

Distances are Manhattan distances on the city grid.

Usage:
    python tools/validate.py solution.json [more.json ...]

A solution file is {"dayNumber": N, "steps": ["load truck=0 quantity=1 lego=0", ...]}.

Written after the competition to re-score every attempt on equal terms.
"""
import json
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def manhattan(a, b):
    return abs(a["X"] - b["X"]) + abs(a["Y"] - b["Y"])


@dataclass
class Report:
    day: int
    steps: int
    distance_per_truck: dict
    unmet_units: int = 0
    unmet_customers: int = 0
    over_delivered_units: int = 0
    trucks_not_home: int = 0
    violations: dict = field(default_factory=lambda: defaultdict(int))

    @property
    def total_distance(self):
        return sum(self.distance_per_truck.values())

    @property
    def max_truck_distance(self):
        return max(self.distance_per_truck.values())

    @property
    def valid(self):
        return (not self.violations and self.unmet_units == 0
                and self.over_delivered_units == 0 and self.trucks_not_home == 0)

    def summary(self):
        status = "VALID" if self.valid else "INVALID"
        lines = [
            f"day {self.day} | {status} | {self.steps} steps",
            f"  total distance      : {self.total_distance:,}",
            f"  longest truck route : {self.max_truck_distance:,}",
        ]
        if self.unmet_units:
            lines.append(f"  undelivered units   : {self.unmet_units:,} "
                         f"({self.unmet_customers} customers incomplete)")
        if self.over_delivered_units:
            lines.append(f"  over-delivered units: {self.over_delivered_units:,}")
        if self.trucks_not_home:
            lines.append(f"  trucks not home     : {self.trucks_not_home}")
        for name, count in self.violations.items():
            lines.append(f"  rule broken         : {name} x{count}")
        return "\n".join(lines)


def load_city():
    city = json.loads((DATA_DIR / "las_brickas.json").read_text())
    customers = {c["Id"]: c["Coordinates"] for c in city["Customers"]}
    warehouses = {w["Id"]: w["Coordinates"] for w in city["Warehouses"]}
    return customers, warehouses


def validate(steps, day_number):
    customer_xy, warehouse_xy = load_city()
    day = json.loads((DATA_DIR / f"day_{day_number}.json").read_text())

    weight = {l["Id"]: l["Weight"] for l in day["Legos"]}
    stock = {w["Id"]: {s["LegoId"]: s["Quantity"] for s in w["Stock"]}
             for w in day["Warehouses"]}
    remaining = defaultdict(int)  # (customer, lego) -> units still owed
    for c in day["Customers"]:
        for o in c["Orders"]:
            remaining[(c["Id"], o["LegoId"])] += o["Quantity"]

    trucks = {}
    for t in day["Trucks"]:
        home = t["AffiliatedWarehouseId"]
        trucks[t["Id"]] = {
            "home": home, "capacity": t["Capacity"], "at": ("warehouse", home),
            "xy": warehouse_xy[home], "cargo": defaultdict(int), "distance": 0,
        }

    v = defaultdict(int)
    for raw in steps:
        action, *args = raw.split()
        kv = dict(a.split("=") for a in args)
        truck = trucks.get(int(kv["truck"]))
        if truck is None:
            v["unknown truck"] += 1
            continue

        if action in ("move_to_warehouse", "move_to_customer"):
            kind = "warehouse" if action == "move_to_warehouse" else "customer"
            target = int(kv[kind])
            xy = (warehouse_xy if kind == "warehouse" else customer_xy)[target]
            truck["distance"] += manhattan(truck["xy"], xy)
            truck["xy"], truck["at"] = xy, (kind, target)

        elif action == "load":
            qty, lego = int(kv["quantity"]), int(kv["lego"])
            kind, where = truck["at"]
            if kind != "warehouse":
                v["load away from a warehouse"] += 1
                continue
            if stock.get(where, {}).get(lego, 0) < qty:
                v["load more than warehouse stock"] += 1
            else:
                stock[where][lego] -= qty
            truck["cargo"][lego] += qty
            load = sum(weight[l] * q for l, q in truck["cargo"].items())
            if load > truck["capacity"]:
                v["truck over capacity"] += 1

        elif action == "deliver":
            qty, lego = int(kv["quantity"]), int(kv["lego"])
            kind, where = truck["at"]
            if kind != "customer":
                v["deliver away from a customer"] += 1
                continue
            if truck["cargo"][lego] < qty:
                v["deliver what the truck does not carry"] += 1
            truck["cargo"][lego] -= qty
            remaining[(where, lego)] -= qty

        else:
            v[f"unknown action '{action}'"] += 1

    owed = {k: q for k, q in remaining.items() if q > 0}
    return Report(
        day=day_number,
        steps=len(steps),
        distance_per_truck={tid: t["distance"] for tid, t in trucks.items()},
        unmet_units=sum(owed.values()),
        unmet_customers=len({cust for cust, _ in owed}),
        over_delivered_units=sum(-q for q in remaining.values() if q < 0),
        trucks_not_home=sum(t["at"] != ("warehouse", t["home"]) for t in trucks.values()),
        violations=v,
    )


def main(paths):
    for p in paths:
        solution = json.loads(Path(p).read_text())
        print(f"== {Path(p).name}")
        print(validate(solution["steps"], solution["dayNumber"]).summary())


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
