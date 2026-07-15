class Container:
	def __init__(self, container_name, container_item=None):
		self.container_name = container_name
		self._container_item = container_item

		self.items = []
		self._item_index = dict()

		self.containers = []

		self.weight_lb = container_item.weight_lb if container_item else 0
		self.gold = container_item.gold if container_item else 0

	def __str__(self):
		return f"Container({self.container_name})"

	def add_item(self, item, count):
		if item.item_name in self._item_index:
			idx = self._item_index[item.item_name]
			existing_item, existing_count = self.items[idx]
			self.items[idx] = (existing_item, existing_count + count)
		else:
			self._item_index[item.item_name] = len(self.items)
			self.items.append((item, count))

		self.weight_lb += item.weight_lb * count
		self.gold += item.gold * count

	def add_container(self, container):
		self.containers.append(container)

	def total_weight(self):
		return self.weight_lb + sum(c.total_weight() for c in self.containers)

	def total_gold(self):
		return self.gold + sum(c.total_gold() for c in self.containers)
