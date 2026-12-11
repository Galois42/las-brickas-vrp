import json
from collections import defaultdict

# Load data
brickas = None
with open('las_brickas.json') as f:
    brickas = json.load(f)

day = None
with open('day_2.json') as f:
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

# id to weight
weights = {}
for lego in day["Legos"]:
    weights[lego["Id"]] = lego["Weight"]


# id to stock
class Warehouse:
    def __init__(self, id, stock):
        self.id = id
        self.coords = whInfo[id].coords
        self.stock = stock


warehouses = {}
for w in day["Warehouses"]:
    warehouses[w["Id"]] = Warehouse(w["Id"], w["Stock"])


class Truck:
    def __init__(self, id, whID, capacity):
        self.wh = warehouses[whID]
        self.capacity = capacity
        self.location = warehouses[whID]
        self.id = id
        self.carrying = defaultdict(int)  # lego -> quantity
        self.orders = []
        self.dist = 0

    def move_to_warehouse(self, wh):
        oldLocation = self.location
        self.location = wh
        self.dist += manhattan_distance(oldLocation.coords, self.location.coords)
        print(f"\"move_to_warehouse truck={self.id} warehouse={wh.id}\",")

    def load(self, quantity, lego):
        self.carrying[lego] += quantity
        print(f"\"load truck={self.id} quantity={quantity} lego={lego}\",")

    def move_to_customer(self, c):
        oldLocation = self.location
        self.location = c
        self.dist += manhattan_distance(oldLocation.coords, self.location.coords)
        print(f"\"move_to_customer truck={self.id} customer={c.id}\",")

    def deliver(self, quantity, lego):
        self.carrying[lego] -= quantity
        print(f"\"deliver truck={self.id} quantity={quantity} lego={lego}\",")

    def get_current_weight(self):
        return sum(self.carrying[lego_id] * weights[lego_id] for lego_id in self.carrying)


# id to Truck
trucks = {}
for t in day["Trucks"]:
    trucks[t["Id"]] = Truck(t["Id"], t["AffiliatedWarehouseId"], t["Capacity"])


class Order:
    def __init__(self, cID, orders):
        self.customer = customers[cID]
        self.orders = orders
        # Calculate total weight of this order
        self.total_weight = sum(item["Quantity"] * weights[item["LegoId"]] for item in orders)


orders = []
for o in day["Customers"]:
    orders.append(Order(o["Id"], o["Orders"]))


def manhattan_distance(loc1, loc2):
    return abs(loc1["X"] - loc2["X"]) + abs(loc1["Y"] - loc2["Y"])


def distance_to_warehouse(order, warehouse):
    return manhattan_distance(order.customer.coords, warehouse.coords)


# Find nearest neighbor considering both distance from current location and distance to warehouse
def find_best_next_order(current_loc, remaining_orders, warehouse, alpha=0.7):
    if not remaining_orders:
        return None

    # Calculate a score that balances distance to the next customer and how far that takes us from the warehouse
    best_order = None
    best_score = float('inf')

    for order in remaining_orders:
        # Distance from current location to this order
        distance_to_order = manhattan_distance(current_loc, order.customer.coords)

        # How far this order is from the warehouse
        distance_from_wh = distance_to_warehouse(order, warehouse)

        # Lower score is better - weigh current distance more than warehouse distance
        score = alpha * distance_to_order + (1 - alpha) * distance_from_wh

        if score < best_score:
            best_score = score
            best_order = order

    return best_order


# Main optimization function
def optimize_deliveries():
    t = trucks[0]  # Using the first truck
    warehouse = warehouses[0]  # Using the first warehouse

    # Calculate what we need to deliver
    lego_needs = defaultdict(int)
    for order in orders:
        for item in order.orders:
            lego_needs[item["LegoId"]] += item["Quantity"]

    # Load the truck with what we need
    for lego_id, quantity in lego_needs.items():
        t.load(quantity, lego_id)

    remaining_orders = orders.copy()

    # Plan the route
    while remaining_orders:
        # If we're at the warehouse, find the best starting point
        if isinstance(t.location, Warehouse):
            current_order = find_best_next_order(t.location.coords, remaining_orders, warehouse)
        else:
            # Otherwise find the best next point from current location
            current_order = find_best_next_order(t.location.coords, remaining_orders, warehouse)

        if not current_order:
            break

        # Move to that customer
        t.move_to_customer(current_order.customer)

        # Deliver the order
        for item in current_order.orders:
            t.deliver(item["Quantity"], item["LegoId"])

        # Remove from remaining orders
        remaining_orders.remove(current_order)

    # Return to warehouse at the end
    t.move_to_warehouse(warehouse)

    return t.dist


# Execute the optimized plan
total_distance = optimize_deliveries()
print(total_distance)