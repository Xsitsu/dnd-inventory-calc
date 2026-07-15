#!/usr/bin/python3

import sys
import argparse

import parser

JSON_FILE_PATH = "./items.json"


class BadFileException:
	pass


ap = argparse.ArgumentParser()
ap.add_argument("equipment_list", help="Path to a plaintext file listing equipment as 'item_name,quantity' per line")
args = ap.parse_args()


def parse_equipment_list(path, item_dict):
	entries = []

	with open(path, 'r') as f:
		lines = f.readlines()

	for line_num, line in enumerate(lines, start=1):
		line = line.split('#', 1)[0]

		if not line.strip():
			continue

		columns = line.split(',')
		if len(columns) != 2:
			raise ValueError(f"Line {line_num} is malformed: expected 2 comma-separated columns, found {len(columns)}: '{line.strip()}'")

		item_name = columns[0].strip()
		quantity_str = columns[1].strip()

		if not item_name:
			raise ValueError(f"Line {line_num} is malformed: item name is empty")

		if item_name not in item_dict:
			raise ValueError(f"Line {line_num} is malformed: unknown item '{item_name}'")

		try:
			quantity = int(quantity_str)
		except ValueError:
			raise ValueError(f"Line {line_num} is malformed: quantity '{quantity_str}' is not an integer") from None

		if quantity < 0:
			raise ValueError(f"Line {line_num} is malformed: quantity '{quantity}' cannot be negative")

		entries.append((item_dict[item_name], quantity))

	return entries


def main():
	p = parser.Parser(JSON_FILE_PATH)
	item_dict = p.parse()

	entries = parse_equipment_list(args.equipment_list, item_dict)

	total_weight = 0
	total_gold = 0

	rows = []
	for item, quantity in entries:
		line_weight = item.weight_lb * quantity
		line_gold = item.gold * quantity

		total_weight += line_weight
		total_gold += line_gold

		rows.append((item.item_name, str(quantity), f"{line_gold}gp", f"{line_weight}lbs"))

	headers = ("Item", "Qty", "Gold", "Weight")
	widths = [len(header) for header in headers]
	for row in rows:
		for i, value in enumerate(row):
			widths[i] = max(widths[i], len(value))

	def print_row(values):
		name, qty, gold, weight = values
		print(f"{name.ljust(widths[0])}  {qty.rjust(widths[1])}  {gold.rjust(widths[2])}  {weight.rjust(widths[3])}")

	print_row(headers)
	print_row(["-" * w for w in widths])
	for row in rows:
		print_row(row)

	print()
	print(f"Total weight: {total_weight}lbs")
	print(f"Total gold: {total_gold}gp")


main()

