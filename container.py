class Container:
	def __init__(self, container_name, container_item):
	self.container_name	= container_name
	self._container_item = container_item

	self.items_dict = dict()

	self.weight_lb = container_item.weight_lb
	self.gold = container_item.gold

	def __str__(self):
		return f"Container({self.container_name})"

	def add_item(self, item, count):
		# items_dict[item.item_name] += count
		# handle cases where no entry for this item exists yet

		# update container's weight_lb and gold properties
		# based on how many of this item we are adding

