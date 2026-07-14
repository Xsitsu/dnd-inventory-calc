class Item
	def __init__(self, item_name, weight_lb, gold):
		self.item_name = item_name
		self.weight_lb = weight_lb
		self.gold = gold

	def __str__(self):
		return f"Item({item_name}, {weight_lb}lbs, {gold}gp"

