"""Shared contracts for inventory and crafting."""

from collections.abc import Mapping
from typing import Protocol

ItemId = str


class InventoryPort(Protocol):
    """Inventory operations available to a crafting implementation."""

    @property
    def capacity(self) -> int:
        """Maximum total number of units."""

    @property
    def used(self) -> int:
        """Current total number of units."""

    def count(self, item: ItemId) -> int:
        """Return the quantity on hand, or zero for an unknown item."""

    def apply(self, *, consume: Mapping[ItemId, int], produce: Mapping[ItemId, int]) -> None:
        """Consume and produce quantities as one all-or-nothing operation."""


class InventoryError(ValueError):
    """A valid operation cannot be applied to the current inventory."""


class InsufficientItemsError(InventoryError):
    """The inventory lacks a required input quantity."""


class CapacityExceededError(InventoryError):
    """The resulting total would exceed inventory capacity."""
