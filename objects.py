# Group: G03 | Created: 2026-12-07 | Members: <NAMES>
"""Passive objects (no behaviour): radioactivity, waste disposal zone, waste."""
import mesa

# Radioactivity range per zone, west (z1) to east (z3)
ZONE_RANGES = {1: (0.0, 0.33), 2: (0.33, 0.66), 3: (0.66, 1.0)}
WASTE_COLORS = ("green", "yellow", "red")


class Radioactivity(mesa.Agent):
    """One per cell: its zone and radioactivity level."""

    def __init__(self, model, zone):
        super().__init__(model)
        self.zone = zone
        low, high = ZONE_RANGES[zone]
        self.level = model.random.uniform(low, high)


class WasteDisposalZone(mesa.Agent):
    """Cell in the easternmost column where red waste is put away."""


class Waste(mesa.Agent):
    def __init__(self, model, color):
        super().__init__(model)
        self.color = color
