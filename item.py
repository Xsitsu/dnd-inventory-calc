class Item:
	def __init__(self, item_name, weight_lb, gold):
		self.item_name = item_name
		self.weight_lb = weight_lb
		self.gold = gold

	def __str__(self):
		return f"Item({self.item_name}, {self.weight_lb}lbs, {self.gold}gp)"

