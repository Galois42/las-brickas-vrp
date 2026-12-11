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

# id to weight
weights = {}
for lego in day["Legos"]:
	weights[lego["Id"]] = lego["Weight"]

# id to stock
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

def findWhWithItem(legoid, pos):
	whs = [w for w in warehouses.values() if w.stock[legoid] > 0]
	best = whs[0]
	for w in whs:
		if between(w.coords, pos) < between(best.coords, pos):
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
		self.dist += abs(oldLocation.coords["X"] - self.location.coords["X"])
		self.dist += abs(oldLocation.coords["Y"] - self.location.coords["Y"])
		print(f"\"move_to_warehouse truck={self.id} warehouse={wh.id}\",")
	def load(self, quantity, lego):
		self.location.decStock(lego, quantity)
		print(f"\"load truck={self.id} quantity={quantity} lego={lego}\",")
	def move_to_customer(self, c):
		oldLocation = self.location
		self.location = c
		self.dist += abs(oldLocation.coords["X"] - self.location.coords["X"])
		self.dist += abs(oldLocation.coords["Y"] - self.location.coords["Y"])
		print(f"\"move_to_customer truck={self.id} customer={c.id}\",")
	def deliver(self, quantity, lego):
		print(f"\"deliver truck={self.id} quantity={quantity} lego={lego}\",")

	def fulfillOrder(self, o):
		while o.getSet():
			left = self.capacity
			has = []
			while left > 0 and o.getSet():
				s = o.getSet()
				quan = s["Quantity"]
				setid = s["LegoId"]
				w = findWhWithItem(setid, self.location.coords)
				self.move_to_warehouse(w)
				avail = min(left // weights[setid], quan, w.stock[setid])
				if avail == 0: break
				self.load(avail, setid)
				s["Quantity"] -= avail
				left -= avail
				has.append({"Quantity": avail, "LegoId":setid})
			self.move_to_customer(o.customer)
			for h in has:
				self.deliver(h["Quantity"], h["LegoId"])

# id to Truck
trucks = {}
for t in day["Trucks"]:
	trucks[t["Id"]] = Truck(t["Id"], t["AffiliatedWarehouseId"], t["Capacity"])

class Order:
	def __init__(self, cID, orders):
		self.customer = customers[cID]
		self.sets = orders
	def getSet(self):
		for s in self.sets:
			if s["Quantity"] > 0:
				return s
		return False
orders = []
for o in day["Customers"]:
	orders.append(Order(o["Id"], o["Orders"]))

def getNextOrder():
	return orders[0]

def getBestTruck():
	bestTruck = trucks[0]
	for t in trucks.values():
		if t.dist < bestTruck.dist:
			bestTruck = t
	return bestTruck

while len(orders) > 0:
	o = getNextOrder()
	t = getBestTruck()
	t.fulfillOrder(o)
	orders.remove(o)

for t in trucks.values():
	t.move_to_warehouse(t.wh)

print(max(t.dist for t in trucks.values()))
