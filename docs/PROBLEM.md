# Las Brickas: the problem

*Reconstructed from the competition data files and the API format our scripts used. The original statement belongs to the CS Games organisers.*

## The city

`data/las_brickas.json` holds the fixed map:

- **1,000 customers** and **10 warehouses**, each with integer `(X, Y)` coordinates in a 5,000 × 5,000 grid.
- Distance between two points is the **Manhattan distance** `|x1 − x2| + |y1 − y2|`.

## A day

Each `data/day_N.json` describes one instance:

- `Trucks`: an id, a home warehouse (`AffiliatedWarehouseId`) and a weight `Capacity`.
- `Warehouses`: the stock of each Lego set.
- `Customers`: the sets and quantities each customer ordered.
- `Legos`: the weight of each set.

| | Day 1 | Day 2 | Day 3 |
|---|---|---|---|
| Customers with orders | 1 | 1,000 | 1,000 |
| Order lines / units | 1 / 1 | 5,009 / 12,519 | 5,013 / 12,583 |
| Lego types (weight) | 1 (1) | 100 (all weight 1) | 100 (weight 1 to 9) |
| Warehouses used | 1 | 1 (unlimited stock) | 10 (total stock = total demand) |
| Trucks (capacity) | 1 (100) | 1 (unlimited) | 7 (22 to 96) |

## A solution

A list of text commands that the server replays in order:

```
load truck=<id> quantity=<n> lego=<id>              # at a warehouse, from its stock
move_to_customer truck=<id> customer=<id>
deliver truck=<id> quantity=<n> lego=<id>            # at a customer, from the truck
move_to_warehouse truck=<id> warehouse=<id>
```

Rules, as enforced by `tools/validate.py`:

1. A truck loads only at a warehouse, and only what that warehouse has in stock.
2. The total weight on a truck never exceeds its capacity.
3. A truck delivers only at a customer, and only what it carries.
4. Every customer receives exactly what they ordered.
5. Every truck ends at its home warehouse.

## Objective

Minimise distance driven. With a single truck (days 1 and 2) that is the total distance. On day 3 our scripts minimised the **longest single truck route**, since the trucks drive in parallel. The repo reports both measures, because we can't confirm today which one the server used.

## Why it is hard

- Day 2 is a travelling-salesman tour over 1,001 points: exact methods are out of reach in three hours, so it's a heuristics game.
- Day 3 adds capacity, multiple depots and split stock: a multi-depot, capacitated, pickup-and-delivery variant. Stock exactly matches demand, so a careless choice of warehouse early on can force long trips at the end.
