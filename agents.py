# Group: G03 | Created: 2026-12-07
"""Robot agents: percepts -> deliberate -> do (+ messages from step 2)."""
import mesa

from actions import DIRECTIONS, DROP, EAST, TRANSFORM, WAIT, move, pickup
from communication import WASTE_AVAILABLE

PATIENCE = 30  # steps a robot keeps a partial load before releasing it
COOLDOWN = 40  # steps it then ignores wastes so another robot can take it


def update(knowledge, percepts):
    """Merge new percepts into the agent's knowledge base."""
    pos = percepts["pos"]
    cells = percepts["cells"]
    knowledge["pos"] = pos
    knowledge["cells"] = cells
    knowledge["last_result"] = percepts["result"]
    knowledge["visited"][pos] = knowledge["visited"].get(pos, 0) + 1
    knowledge["cooldown"] = max(0, knowledge["cooldown"] - 1)
    # Step 2: reports received from other robots. They are only as good as
    # the moment they were sent; what the robot sees itself (below) wins.
    for msg in knowledge["inbox"]:
        if msg.msg_type == WASTE_AVAILABLE and msg.content["color"] == knowledge["input"]:
            knowledge["known_wastes"][tuple(msg.content["pos"])] = msg.content["color"]
    knowledge["received"] += len(knowledge["inbox"])
    knowledge["inbox"] = []
    for cell_pos, content in cells.items():
        if knowledge["input"] in content["wastes"]:
            knowledge["known_wastes"][cell_pos] = knowledge["input"]
        else:
            knowledge["known_wastes"].pop(cell_pos, None)


def _allowed_moves(k):
    """Neighbouring cells that exist and whose zone the robot is allowed in."""
    x, y = k["pos"]
    moves = []
    for d in DIRECTIONS:
        target = (x + d[0], y + d[1])
        cell = k["cells"].get(target)
        if cell is not None and cell["zone"] <= k["max_zone"]:
            moves.append((d, target))
    return moves


def _least_visited(k, moves):
    """Random choice among the least visited candidate cells."""
    best = min(k["visited"].get(t, 0) for _, t in moves)
    choices = [d for d, t in moves if k["visited"].get(t, 0) == best]
    return k["rng"].choice(choices)


def _toward(k, moves, goal):
    """Move that most reduces the Manhattan distance to `goal`."""
    x, y = k["pos"]
    dist = abs(goal[0] - x) + abs(goal[1] - y)
    closer = [(d, t) for d, t in moves if abs(goal[0] - t[0]) + abs(goal[1] - t[1]) < dist]
    return _least_visited(k, closer) if closer else _least_visited(k, moves)


def _at_east_border(k):
    """True if the next cell to the east is off the grid or in a forbidden zone."""
    x, y = k["pos"]
    east = k["cells"].get((x + 1, y))
    return east is None or east["zone"] > k["max_zone"]


def deliberate(knowledge):
    """Choose an action from `knowledge` only (never from the model or grid)."""
    k = knowledge
    here = k["cells"][k["pos"]]
    carrying = k["carrying"]
    moves = _allowed_moves(k)

    # Delivering phase: carrying the output waste
    if k["output"] in carrying or (k["output"] is None and carrying):
        if k["output"] is None:  # red robot: look for the disposal zone
            if here["disposal"]:
                return DROP
            for pos, content in k["cells"].items():
                if content["disposal"]:
                    return move(next(d for d, t in moves if t == pos))
            east = [d for d, _ in moves if d == EAST]
            if east:
                return move(east[0])
            vertical = [(d, t) for d, t in moves if d[0] == 0]
            return move(_least_visited(k, vertical)) if vertical else WAIT
        if _at_east_border(k):
            return DROP
        east = [d for d, _ in moves if d == EAST]
        return move(east[0]) if east else WAIT

    if len(carrying) == k["need"] and k["output"] is not None:
        return TRANSFORM

    searching = len(carrying) < k["need"] and k["cooldown"] == 0
    if k["input"] in here["wastes"] and searching:
        return pickup(k["input"])

    # Release a lone partial load so other robots can complete a pair
    if carrying and not k["known_wastes"]:
        k["idle"] += 1
        if k["idle"] > PATIENCE:
            k["idle"], k["cooldown"] = 0, COOLDOWN
            return DROP
    else:
        k["idle"] = 0

    if not moves:
        return WAIT
    if searching and k["known_wastes"]:
        x, y = k["pos"]
        goal = min(k["known_wastes"], key=lambda p: abs(p[0] - x) + abs(p[1] - y))
        if goal != k["pos"]:
            return move(_toward(k, moves, goal))
    return move(_least_visited(k, moves))


def compose_messages(knowledge, action, result):
    """Messages to send after an action (step 2). Reads only `knowledge`.

    Hand-over announcement: a green or yellow robot that has just dropped its
    output waste at its border tells every robot of the next type where it is.
    Returns a list of (receiver, msg_type, content).
    """
    k = knowledge
    if action is not DROP or result != "ok" or k["output"] is None:
        return []
    if k["output"] not in k["carrying"]:  # a released partial load, not a hand-over
        return []
    return [(f"role:{k['output']}", WASTE_AVAILABLE, {"color": k["output"], "pos": k["pos"]})]


class RobotAgent(mesa.Agent):
    input_color = None
    output_color = None
    need = 2
    max_zone = 1  # highest zone allowed (perceived by the robot, enforced by Model.do)
    label = "robot"

    def __init__(self, model):
        super().__init__(model)
        self.carrying = []
        self.percepts = None
        self.mailbox = []  # filled by the communication layer
        self.knowledge = {
            "input": self.input_color,
            "output": self.output_color,
            "need": self.need,
            "max_zone": self.max_zone,
            "carrying": [],
            "known_wastes": {},
            "visited": {},
            "rng": self.random,
            "last_action": None,
            "idle": 0,
            "cooldown": 0,
            "inbox": [],
            "received": 0,
        }

    def step_agent(self):
        self.knowledge["inbox"], self.mailbox = self.mailbox, []
        update(self.knowledge, self.percepts)
        self.knowledge["carrying"] = list(self.carrying)
        action = deliberate(self.knowledge)
        self.knowledge["last_action"] = action
        self.percepts = self.model.do(self, action)
        if self.model.communication:
            for receiver, msg_type, content in compose_messages(
                    self.knowledge, action, self.percepts["result"]):
                self.model.comm.send(self.unique_id, receiver, msg_type, content, self.model.steps)

    def step(self):
        self.step_agent()


class GreenAgent(RobotAgent):
    """Zone z1 only: 2 green -> 1 yellow, carried to the z1/z2 border."""

    input_color, output_color, need = "green", "yellow", 2
    max_zone, label = 1, "green"


class YellowAgent(RobotAgent):
    """Zones z1-z2: 2 yellow -> 1 red, carried to the z2/z3 border."""

    input_color, output_color, need = "yellow", "red", 2
    max_zone, label = 2, "yellow"


class RedAgent(RobotAgent):
    """Zones z1-z3: carries 1 red waste to the disposal zone."""

    input_color, output_color, need = "red", None, 1
    max_zone, label = 3, "red"
