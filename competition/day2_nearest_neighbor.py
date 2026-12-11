import json
from collections import defaultdict
import requests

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
		self.carrying = defaultdict(int) # lego -> quantity
		self.orders = []
		self.dist = 0
	def move_to_warehouse(self, wh):
		oldLocation = self.location
		self.location = wh
		self.dist += abs(oldLocation.coords["X"] - self.location.coords["X"])
		self.dist += abs(oldLocation.coords["Y"] - self.location.coords["Y"])
		print(f"\"move_to_warehouse truck={self.id} warehouse={wh.id}\",")
	def load(self, quantity, lego):
		self.carrying[lego] += quantity
		print(f"\"load truck={self.id} quantity={quantity} lego={lego}\",")
	def move_to_customer(self, c):
		oldLocation = self.location
		self.location = c
		self.dist += abs(oldLocation.coords["X"] - self.location.coords["X"])
		self.dist += abs(oldLocation.coords["Y"] - self.location.coords["Y"])
		print(f"\"move_to_customer truck={self.id} customer={c.id}\",")
	def deliver(self, quantity, lego):
		self.carrying[lego] -= quantity
		print(f"\"deliver truck={self.id} quantity={quantity} lego={lego}\",")

# id to Truck
trucks = {}
for t in day["Trucks"]:
	trucks[t["Id"]] = Truck(t["Id"], t["AffiliatedWarehouseId"], t["Capacity"])

class Order:
	def __init__(self, cID, orders):
		self.customer = customers[cID]
		self.orders = orders
orders = []
for o in day["Customers"]:
	orders.append(Order(o["Id"], o["Orders"]))

# print(day)

# test = {
# 	"credentials": {
# 		"teamName": "uOttaCommit",
# 		"password": "<REDACTED>"
# 	},
# 	"dayNumber": 1,
# 	"steps": [
# 		"load truck=0 quantity=1 lego=0",
# 		"move_to_customer truck=0 customer=0",
# 		"deliver truck=0 quantity=1 lego=0",
# 		"move_to_warehouse truck=0 warehouse=0"
# 	]
# }

t = trucks[0]
w = warehouses[0]
for s in w.stock:
	quan = 0
	for o in orders:
		for sset in o.orders:
			if sset["LegoId"] == s["LegoId"]:
				quan += sset["Quantity"]
	t.load(quan, s["LegoId"])

def between(l1, l2):
	return abs(l1["X"] - l2["X"]) + abs(l1["Y"] - l2["Y"])

def getNextOrder():
	if isinstance(t.location, Warehouse):
		return orders[0]
	closestOrder = orders[0]
	for o in orders:
		if between(t.location.coords, o.customer.coords) < between(t.location.coords, closestOrder.customer.coords):
			closestOrder = o
	return closestOrder

while len(orders) > 0:
	o = getNextOrder()
	t.move_to_customer(o.customer)
	for sset in o.orders:
		t.deliver(sset["Quantity"], sset["LegoId"])
	orders.remove(o)

t.move_to_warehouse(w)
print(t.dist)
