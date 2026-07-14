import json
from decimal import Decimal

import item

class Parser:
	def __init__(self, json_file):
		self.json_file = json_file

	def parse(self):
		item_dict = dict()

		with open(self.json_file, 'r') as f:
			entries = json.load(f, parse_float=Decimal)

		for entry in entries:
			item_dict[entry["item_name"]] = item.Item(entry["item_name"], entry["weight_lb"], entry["gold"])

		return item_dict

