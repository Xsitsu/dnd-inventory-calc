#!/usr/bin/python3

import sys
import argparse

import parser

JSON_FILE_PATH = "./items.json"


class BadFileException:
	pass


ap = argparse.ArgumentParser()
args = ap.parse_args()


def main():
	p = parser.Parser(JSON_FILE_PATH)
	item_dict = p.parse()

	for name, item in item_dict.items():
		print(item)


main()

