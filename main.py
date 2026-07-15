#!/usr/bin/python3

import sys
import argparse

import parser
import container

JSON_FILE_PATH = "./items.json"


class BadFileException:
	pass


ap = argparse.ArgumentParser()
ap.add_argument("equipment_list", help="Path to a plaintext file listing equipment as 'item_name,quantity' per line")
args = ap.parse_args()


def parse_equipment_list(path, item_dict):
	root = container.Container("", None)
	stack = [root]

	with open(path, 'r') as f:
		lines = f.readlines()

	for line_num, line in enumerate(lines, start=1):
		line = line.split('#', 1)[0]
		stripped = line.strip()

		if not stripped:
			continue

		if stripped.startswith('>'):
			container_name = stripped[1:].strip()
			new_container = container.Container(container_name, item_dict.get(container_name))
			stack[-1].add_container(new_container)
			stack.append(new_container)
			continue

		if stripped.startswith('<'):
			if len(stack) == 1:
				raise ValueError(f"Line {line_num} is malformed: no container is open to close")

			stack.pop()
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

		stack[-1].add_item(item_dict[item_name], quantity)

	if len(stack) != 1:
		raise ValueError(f"Container '{stack[-1].container_name}' was never closed")

	return root


def collect_rows(cont, depth, prepared):
	indent = "  " * depth

	for item, count in cont.items:
		line_weight = item.weight_lb * count
		line_gold = item.gold * count
		row = (f"{indent}{item.item_name}", str(count), f"{line_gold}gp", f"{line_weight}lbs")
		prepared.append(('item', row))

	for child in cont.containers:
		prepared.append(('open', depth, child.container_name))
		collect_rows(child, depth + 1, prepared)

		row = (f"{indent}{child.container_name} total", "", f"{child.total_gold()}gp", f"{child.total_weight()}lbs")
		prepared.append(('total', row))


def main():
	p = parser.Parser(JSON_FILE_PATH)
	item_dict = p.parse()

	root = parse_equipment_list(args.equipment_list, item_dict)

	prepared = []
	collect_rows(root, 0, prepared)

	total_row = ("Total", "", f"{root.total_gold()}gp", f"{root.total_weight()}lbs")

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
			_, depth, name = entry
			print(f"{'  ' * depth}> {name}")
		elif tag == 'total':
			print()
			print_row(entry[1])
			print()
		else:
			print_row(entry[1])

	print()
	print_row(total_row)


main()

