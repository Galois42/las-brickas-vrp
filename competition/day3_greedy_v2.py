import json
from collections import defaultdict
import requests
import random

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
        total = between(truck_pos, w.coords) + between(w.coords, customer_pos)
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
    def move_to_warehouse(self, wh):
       oldLocation = self.location
       self.location = wh
       self.dist += between(oldLocation.coords, wh.coords)
       print(f"\"move_to_warehouse truck={self.id} warehouse={wh.id}\",")
    def load(self, quantity, lego):
       self.location.decStock(lego, quantity)
       print(f"\"load truck={self.id} quantity={quantity} lego={lego}\",")
    def move_to_customer(self, c):
       oldLocation = self.location
       self.location = c
       self.dist += between(oldLocation.coords, c.coords)
       print(f"\"move_to_customer truck={self.id} customer={c.id}\",")
    def deliver(self, quantity, lego):
       print(f"\"deliver truck={self.id} quantity={quantity} lego={lego}\",")

    def fulfillOrder(self, o):
       while o.getSet():
          left = self.capacity
          has = []
          while left > 0 and o.getSet():
             s = o.getSet()
             setid = s["LegoId"]
             required = s["Quantity"]
             w = findWhWithItem(setid, self.location.coords, o.customer.coords)
             if not w:
                 break
             self.move_to_warehouse(w)
             max_possible = min(left // weights[setid], required, w.stock[setid])
             if max_possible <= 0:
                 break
             self.load(max_possible, setid)
             s["Quantity"] -= max_possible
             left -= max_possible * weights[setid]
             has.append({"Quantity": max_possible, "LegoId": setid})
          if not has:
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
       self.sets = sorted(orders, key=lambda s: weights[s["LegoId"]])
    def getSet(self):
       for s in self.sets:
          if s["Quantity"] > 0:
             return s
       return False

orders = []
for o in day["Customers"]:
    orders.append(Order(o["Id"], o["Orders"]))

def get_min_warehouse_distance(customer_coords):
    min_dist = float('inf')
    for wh in warehouses.values():
        dist = between(wh.coords, customer_coords)
        if dist < min_dist:
            min_dist = dist
    return min_dist

orders.sort(key=lambda o: get_min_warehouse_distance(o.customer.coords))

def getBestTruck(o):
    best_truck = None
    min_total = float('inf')
    for t in trucks.values():
        if not o.sets:
            continue
        first_set = o.sets[0]
        if first_set["Quantity"] <= 0:
            continue
        legoid = first_set["LegoId"]
        customer_pos = o.customer.coords
        best_wh = findWhWithItem(legoid, t.location.coords, customer_pos)
        if not best_wh:
            continue
        dist_truck_to_wh = between(t.location.coords, best_wh.coords)
        dist_wh_to_cust = between(best_wh.coords, customer_pos)
        estimated_total = t.dist + dist_truck_to_wh + dist_wh_to_cust
        if estimated_total < min_total:
            min_total = estimated_total
            best_truck = t
    return best_truck if best_truck else next(iter(trucks.values()))

while len(orders) > 0:
    o = orders[0]
    t = getBestTruck(o)
    t.fulfillOrder(o)
    orders.remove(o)

for t in trucks.values():
    t.move_to_warehouse(t.wh)

print(max(t.dist for t in trucks.values()))