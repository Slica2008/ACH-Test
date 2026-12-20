import unittest

from inventory_crafting.contracts import CapacityExceededError, InsufficientItemsError
from inventory_crafting.inventory import Inventory


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.inventory = Inventory(capacity=5)

    def test_add_and_count_by_id(self):
        self.assertEqual(self.inventory.count("wood"), 0)
        self.inventory.add("wood", 2)
        self.inventory.add("wood")
        self.inventory.add("Wood")
        self.assertEqual(self.inventory.count("wood"), 3)
        self.assertEqual(self.inventory.count("Wood"), 1)
        self.assertEqual(self.inventory.used, 4)

    def test_remove_partial_and_full_quantity(self):
        self.inventory.add("wood", 3)
        self.inventory.remove("wood")
        self.assertEqual(self.inventory.count("wood"), 2)
        self.inventory.remove("wood", 2)
        self.assertEqual(self.inventory.count("wood"), 0)
        self.assertEqual(self.inventory.used, 0)

    def test_capacity_is_shared_and_removal_frees_space(self):
        self.inventory.add("wood", 4)
        self.inventory.add("stone")
        with self.assertRaises(CapacityExceededError):
            self.inventory.add("stone")
        self.assertEqual(self.inventory.capacity, 5)
        self.assertEqual(self.inventory.count("stone"), 1)
        self.assertEqual(self.inventory.used, 5)
        self.inventory.remove("wood")
        self.inventory.add("stone")
        self.assertEqual(self.inventory.count("stone"), 2)
        self.assertEqual(self.inventory.used, 5)

    def test_removing_more_than_available_leaves_stock_intact(self):
        self.inventory.add("wood")
        with self.assertRaises(InsufficientItemsError):
            self.inventory.remove("wood", 2)
        with self.assertRaises(InsufficientItemsError):
            self.inventory.remove("stone")
        self.assertEqual(self.inventory.count("wood"), 1)
        self.assertEqual(self.inventory.used, 1)

    def test_zero_capacity(self):
        inventory = Inventory(0)
        inventory.apply(consume={}, produce={})
        with self.assertRaises(CapacityExceededError):
            inventory.add("wood")
        self.assertEqual(inventory.used, 0)

    def test_apply_uses_space_freed_by_consumption(self):
        self.inventory.add("wood", 4)
        self.inventory.add("stone")
        self.inventory.apply(consume={"wood": 4, "stone": 1}, produce={"plank": 5})
        self.assertEqual(self.inventory.count("wood"), 0)
        self.assertEqual(self.inventory.count("stone"), 0)
        self.assertEqual(self.inventory.count("plank"), 5)
        self.assertEqual(self.inventory.used, 5)

    def test_apply_can_consume_and_produce_same_item(self):
        self.inventory.add("wood", 2)
        self.inventory.apply(consume={"wood": 1}, produce={"wood": 2})
        self.assertEqual(self.inventory.count("wood"), 3)
        self.assertEqual(self.inventory.used, 3)

    def test_apply_cannot_use_outputs_to_meet_input_requirements(self):
        self.inventory.add("wood")
        with self.assertRaises(InsufficientItemsError):
            self.inventory.apply(consume={"wood": 1, "stone": 1}, produce={"stone": 1})
        self.assertEqual(self.inventory.count("wood"), 1)
        self.assertEqual(self.inventory.count("stone"), 0)
        self.assertEqual(self.inventory.used, 1)

    def test_apply_capacity_failure_preserves_inputs(self):
        self.inventory.add("wood", 2)
        with self.assertRaises(CapacityExceededError):
            self.inventory.apply(consume={"wood": 1}, produce={"plank": 5})
        self.assertEqual(self.inventory.count("wood"), 2)
        self.assertEqual(self.inventory.count("plank"), 0)
        self.assertEqual(self.inventory.used, 2)

    def test_invalid_capacity(self):
        with self.assertRaises(ValueError):
            Inventory(-1)
        for capacity in (True, 1.5, "5"):
            with self.subTest(capacity=capacity), self.assertRaises(TypeError):
                Inventory(capacity)

    def test_invalid_ids_and_quantities(self):
        for item, error in (("", ValueError), ("  ", ValueError), ([], TypeError)):
            with self.subTest(item=item):
                with self.assertRaises(error):
                    self.inventory.count(item)
                with self.assertRaises(error):
                    self.inventory.add(item)
                with self.assertRaises(error):
                    self.inventory.remove(item)
        for quantity, error in ((0, ValueError), (-1, ValueError), (True, TypeError), (1.5, TypeError)):
            with self.subTest(quantity=quantity):
                with self.assertRaises(error):
                    self.inventory.add("wood", quantity)
                with self.assertRaises(error):
                    self.inventory.remove("wood", quantity)
        self.assertEqual(self.inventory.used, 0)

    def test_invalid_batch_leaves_stock_intact(self):
        self.inventory.add("wood")
        with self.assertRaises(ValueError):
            self.inventory.apply(consume={"wood": 1}, produce={"plank": 1, "stone": 0})
        with self.assertRaises(TypeError):
            self.inventory.apply(consume=[], produce={})
        self.assertEqual(self.inventory.count("wood"), 1)
        self.assertEqual(self.inventory.count("plank"), 0)
        self.assertEqual(self.inventory.used, 1)


if __name__ == "__main__":
    unittest.main()
