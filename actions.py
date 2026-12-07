# Group: G03 | Created: 2026-12-07 | Members: <NAMES>
"""Action proposals submitted by agents to Model.do."""

EAST, WEST, NORTH, SOUTH = (1, 0), (-1, 0), (0, 1), (0, -1)
DIRECTIONS = (EAST, WEST, NORTH, SOUTH)


def move(direction):
    return {"type": "move", "dir": direction}


def pickup(color):
    return {"type": "pickup", "color": color}


TRANSFORM = {"type": "transform"}
DROP = {"type": "drop"}
WAIT = {"type": "wait"}
