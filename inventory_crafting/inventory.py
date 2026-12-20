"""In-memory inventory with a limit on the total number of items."""

from collections.abc import Mapping
from threading import Lock

from .contracts import CapacityExceededError, InsufficientItemsError, ItemId


def _validate_item(item: ItemId) -> None:
    if not isinstance(item, str):
        raise TypeError("item must be a string")
    if not item.strip():
        raise ValueError("item must contain a non-whitespace character")


def _validated_quantities(quantities: Mapping[ItemId, int]) -> dict[ItemId, int]:
    if not isinstance(quantities, Mapping):
        raise TypeError("quantities must be a mapping")
    snapshot = dict(quantities)
    for item, quantity in snapshot.items():
        _validate_item(item)
        if isinstance(quantity, bool) or not isinstance(quantity, int):
            raise TypeError("quantity must be an integer")
        if quantity <= 0:
            raise ValueError("quantity must be positive")
    return snapshot


class Inventory:
    """Store item counts and apply capacity-limited inventory operations."""

    def __init__(self, capacity: int) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, int):
            raise TypeError("capacity must be an integer")
        if capacity < 0:
            raise ValueError("capacity cannot be negative")
        self._capacity = capacity
        self._items: dict[ItemId, int] = {}
        self._used = 0
        self._lock = Lock()

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def used(self) -> int:
        with self._lock:
            return self._used

    def count(self, item: ItemId) -> int:
        _validate_item(item)
        with self._lock:
            return self._items.get(item, 0)

    def add(self, item: ItemId, quantity: int = 1) -> None:
        _validate_item(item)
        self.apply(consume={}, produce={item: quantity})

    def remove(self, item: ItemId, quantity: int = 1) -> None:
        _validate_item(item)
        self.apply(consume={item: quantity}, produce={})

    def apply(self, *, consume: Mapping[ItemId, int], produce: Mapping[ItemId, int]) -> None:
        consumed = _validated_quantities(consume)
        produced = _validated_quantities(produce)

        with self._lock:
            for item, quantity in consumed.items():
                if self._items.get(item, 0) < quantity:
                    raise InsufficientItemsError(f"not enough of {item!r}")

            used_after = self._used - sum(consumed.values()) + sum(produced.values())
            if used_after > self._capacity:
                raise CapacityExceededError(f"inventory capacity of {self._capacity} exceeded")

            for item, quantity in consumed.items():
                remaining = self._items[item] - quantity
                if remaining:
                    self._items[item] = remaining
                else:
                    del self._items[item]
            for item, quantity in produced.items():
                self._items[item] = self._items.get(item, 0) + quantity
            self._used = used_after
