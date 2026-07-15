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
	open_container = None

	with open(path, 'r') as f:
		lines = f.readlines()

	for line_num, line in enumerate(lines, start=1):
		line = line.split('#', 1)[0]
		stripped = line.strip()

		if not stripped:
			continue

		if stripped.startswith('>'):
			if open_container is not None:
				raise ValueError(f"Line {line_num} is malformed: cannot open container '{stripped[1:].strip()}' while container '{open_container}' is still open")

			open_container = stripped[1:].strip()
			entries.append(('open', open_container))
			continue

		if stripped.startswith('<'):
			if open_container is None:
				raise ValueError(f"Line {line_num} is malformed: no container is open to close")

			entries.append(('close',))
			open_container = None
			continue

		columns = stripped.split(',')
		if len(columns) != 2:
			raise ValueError(f"Line {line_num} is malformed: expected 2 comma-separated columns, found {len(columns)}: '{stripped}'")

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

		entries.append(('item', item_dict[item_name], quantity))

	if open_container is not None:
		raise ValueError(f"Container '{open_container}' was never closed")

	return entries


def main():
	p = parser.Parser(JSON_FILE_PATH)
	item_dict = p.parse()

	entries = parse_equipment_list(args.equipment_list, item_dict)

	prepared = []
	total_weight = 0
	total_gold = 0

	container_name = None
	container_weight = 0
	container_gold = 0

	for entry in entries:
		if entry[0] == 'item':
			_, item, quantity = entry
			line_weight = item.weight_lb * quantity
			line_gold = item.gold * quantity
			row = (item.item_name, str(quantity), f"{line_gold}gp", f"{line_weight}lbs")
			prepared.append(('item', row))

			total_weight += line_weight
			total_gold += line_gold
			if container_name is not None:
				container_weight += line_weight
				container_gold += line_gold
		elif entry[0] == 'open':
			container_name = entry[1]
			container_weight = 0
			container_gold = 0
			prepared.append(entry)
		elif entry[0] == 'close':
			row = (f"{container_name} total", "", f"{container_gold}gp", f"{container_weight}lbs")
			prepared.append(('total', row))
			container_name = None
		else:
			prepared.append(entry)

	total_row = ("Total", "", f"{total_gold}gp", f"{total_weight}lbs")

	headers = ("Item", "Qty", "Gold", "Weight")
	widths = [len(header) for header in headers]
	for entry in prepared:
		if entry[0] in ('item', 'total'):
			for i, value in enumerate(entry[1]):
				widths[i] = max(widths[i], len(value))
	for i, value in enumerate(total_row):
		widths[i] = max(widths[i], len(value))

	def print_row(values):
		name, qty, gold, weight = values
		print(f"{name.ljust(widths[0])}  {qty.rjust(widths[1])}  {gold.rjust(widths[2])}  {weight.rjust(widths[3])}")

	print_row(headers)
	print_row(["-" * w for w in widths])

	for entry in prepared:
		tag = entry[0]

		if tag == 'open':
			print(f"> {entry[1]}")
		elif tag == 'total':
			print()
			print_row(entry[1])
			print()
		else:
			print_row(entry[1])

	print()
	print_row(total_row)


main()

