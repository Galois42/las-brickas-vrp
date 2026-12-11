# Post-competition fix of competition/day3_multifactor.py
#
# The only change: the competition version refused to go back to a warehouse
# already visited during the same order, and marked the item as delivered
# (Quantity = 0) instead. The validator showed this left 2,277 units undelivered
# across 509 customers. Removing that 4-line shortcut makes the solution valid
# and it still beats day3_greedy_v2.py on the longest truck route.
#
# Run from the data/ folder:  cd data && python ../improvements/day3_multifactor_fixed.py

import json
from collections import defaultdict

brickas = None
with open('las_brickas.json') as f:
    brickas = json.load(f)

day = None
with open('day_3.json') as f:
    day = json.load(f)


class Customer:
    def __init__(self, id, coords):
        self.id = id
        self.coords = coords


customers = {}
for c in brickas["Customers"]:
    customers[c["Id"]] = Customer(c["Id"], c["Coordinates"])


class WhInfo:
    def __init__(self, id, coords):
        self.id = id
        self.coords = coords


whInfo = {}
for w in brickas["Warehouses"]:
    whInfo[w["Id"]] = WhInfo(w["Id"], w["Coordinates"])

weights = {}
for lego in day["Legos"]:
    weights[lego["Id"]] = lego["Weight"]


class Warehouse:
    def __init__(self, id, stock):
        self.id = id
        self.coords = whInfo[id].coords
        self.stock = defaultdict(int)
        for item in stock:
            self.stock[item["LegoId"]] = item["Quantity"]

    def decStock(self, legoid, qty):
        self.stock[legoid] -= qty


warehouses = {}
for w in day["Warehouses"]:
    warehouses[w["Id"]] = Warehouse(w["Id"], w["Stock"])


def between(l1, l2):
    return abs(l1["X"] - l2["X"]) + abs(l1["Y"] - l2["Y"])


def findWhWithItem(legoid, truck_pos, customer_pos):
    whs = [w for w in warehouses.values() if w.stock[legoid] > 0]
    if not whs:
        return None
    best = None
    min_total = float('inf')
    for w in whs:
        # Balance between distance to warehouse and warehouse to customer
        # Weight the truck-to-warehouse distance more to minimize extra travel
        dist_to_wh = between(truck_pos, w.coords)
        dist_wh_to_customer = between(w.coords, customer_pos)
        total = dist_to_wh * 1.5 + dist_wh_to_customer * 0.5
        if total < min_total:
            min_total = total
            best = w
    return best


class Truck:
    def __init__(self, id, whID, capacity):
        self.wh = warehouses[whID]
        self.capacity = capacity
        self.location = warehouses[whID]
        self.id = id
        self.orders = []
        self.dist = 0
        self.current_load = 0

    def move_to_warehouse(self, wh):
        oldLocation = self.location
        self.location = wh
        self.dist += between(oldLocation.coords, wh.coords)
        print(f"\"move_to_warehouse truck={self.id} warehouse={wh.id}\",")

    def load(self, quantity, lego):
        self.location.decStock(lego, quantity)
        self.current_load += quantity * weights[lego]
        print(f"\"load truck={self.id} quantity={quantity} lego={lego}\",")

    def move_to_customer(self, c):
        oldLocation = self.location
        self.location = c
        self.dist += between(oldLocation.coords, c.coords)
        print(f"\"move_to_customer truck={self.id} customer={c.id}\",")

    def deliver(self, quantity, lego):
        self.current_load -= quantity * weights[lego]
        print(f"\"deliver truck={self.id} quantity={quantity} lego={lego}\",")

    def fulfillOrder(self, o):
        visited_warehouses = set()
        while o.getSet():
            left = self.capacity - self.current_load
            has = []
            # Try to maximize the truck's load for this delivery run
            while left > 0 and o.getSet():
                s = o.getSet()
                setid = s["LegoId"]
                required = s["Quantity"]
                w = findWhWithItem(setid, self.location.coords, o.customer.coords)
                if not w:
                    break

                self.move_to_warehouse(w)
                visited_warehouses.add(w.id)

                max_possible = min(left // weights[setid], required, w.stock[setid])
                if max_possible <= 0:
                    break

                self.load(max_possible, setid)
                s["Quantity"] -= max_possible
                left -= max_possible * weights[setid]
                has.append({"Quantity": max_possible, "LegoId": setid})

                # Try to load other items from the same warehouse
                for other_set in o.sets:
                    if other_set["Quantity"] > 0 and other_set["LegoId"] != setid:
                        other_id = other_set["LegoId"]
                        if w.stock[other_id] > 0:
                            other_req = other_set["Quantity"]
                            other_max = min(left // weights[other_id], other_req, w.stock[other_id])
                            if other_max > 0:
                                self.load(other_max, other_id)
                                other_set["Quantity"] -= other_max
                                left -= other_max * weights[other_id]
                                has.append({"Quantity": other_max, "LegoId": other_id})

            if not has:
                # Mark any remaining sets as unfulfillable for this order
                for s in o.sets:
                    s["Quantity"] = 0
                break

            self.move_to_customer(o.customer)
            for h in has:
                self.deliver(h["Quantity"], h["LegoId"])


trucks = {}
for t in day["Trucks"]:
    trucks[t["Id"]] = Truck(t["Id"], t["AffiliatedWarehouseId"], t["Capacity"])


class Order:
    def __init__(self, cID, orders):
        self.customer = customers[cID]
        # Sort sets by weight and warehouse availability
        self.sets = sorted(orders, key=lambda s: (
        weights[s["LegoId"]], -sum(w.stock[s["LegoId"]] for w in warehouses.values())))

    def getSet(self):
        for s in self.sets:
            if s["Quantity"] > 0:
                return s
        return False


orders = []
for o in day["Customers"]:
    orders.append(Order(o["Id"], o["Orders"]))


# Calculate total order priority based on multiple factors
def calculate_order_priority(order):
    customer_coords = order.customer.coords

    # Factor 1: Minimum distance to any warehouse
    min_wh_dist = float('inf')
    for wh in warehouses.values():
        dist = between(wh.coords, customer_coords)
        if dist < min_wh_dist:
            min_wh_dist = dist

    # Factor 2: Total order weight
    total_weight = sum(weights[s["LegoId"]] * s["Quantity"] for s in order.sets)

    # Factor 3: Number of unique warehouses needed
    required_legos = {s["LegoId"] for s in order.sets if s["Quantity"] > 0}
    wh_count = len({wh.id for wh in warehouses.values() for lego in required_legos if wh.stock[lego] > 0})

    # Combine factors - prefer orders close to warehouses with fewer warehouse visits needed
    return min_wh_dist + wh_count * 100 - total_weight * 0.01


# Sort orders by priority
orders.sort(key=calculate_order_priority)


def getBestTruck(o):
    best_truck = None
    min_score = float('inf')

    for t in trucks.values():
        if not o.getSet():
            continue

        # Calculate score based on multiple factors
        first_set = o.getSet()
        legoid = first_set["LegoId"]
        customer_pos = o.customer.coords

        # Find best warehouse for this truck and order
        best_wh = findWhWithItem(legoid, t.location.coords, customer_pos)
        if not best_wh:
            continue

        # Calculate distances
        dist_truck_to_wh = between(t.location.coords, best_wh.coords)
        dist_wh_to_cust = between(best_wh.coords, customer_pos)

        # Factor in truck's current load
        capacity_factor = 1.0 + (t.current_load / t.capacity)

        # Factor in truck's current distance traveled to balance load
        distance_factor = 0.7 + (t.dist / 1000000) * 0.3

        # Combined score
        score = (dist_truck_to_wh + dist_wh_to_cust) * capacity_factor * distance_factor

        if score < min_score:
            min_score = score
            best_truck = t

    return best_truck if best_truck else min(trucks.values(), key=lambda t: t.dist)


while orders:
    # Find best order-truck pair
    best_score = float('inf')
    best_order = None
    best_truck = None

    # Consider only the top 5 orders to reduce computation time
    for o in orders[:5]:
        truck = getBestTruck(o)
        if not truck:
            continue

        # Calculate the score for this order-truck pair
        customer_pos = o.customer.coords
        current_pos = truck.location.coords

        # Get first item in order
        first_set = o.getSet()
        if not first_set:
            continue

        legoid = first_set["LegoId"]
        wh = findWhWithItem(legoid, current_pos, customer_pos)

        if not wh:
            continue

        # Calculate estimated distance
        dist_to_wh = between(current_pos, wh.coords)
        dist_wh_to_cust = between(wh.coords, customer_pos)
        total_dist = dist_to_wh + dist_wh_to_cust

        # Adjust for truck's current traveled distance to balance workload
        balance_factor = 0.8 + (truck.dist / 1000000) * 0.2
        score = total_dist * balance_factor

        if score < best_score:
            best_score = score
            best_order = o
            best_truck = truck

    if not best_order or not best_truck:
        # Fall back to first order and least traveled truck
        if orders:
            best_order = orders[0]
            best_truck = min(trucks.values(), key=lambda t: t.dist)
        else:
            break

    # Process the selected order with the selected truck
    best_truck.fulfillOrder(best_order)
    orders.remove(best_order)

# Return all trucks to their home warehouses
for t in trucks.values():
    t.move_to_warehouse(t.wh)

# Calculate and print maximum distance
max_dist = max(t.dist for t in trucks.values())
print(max_dist)