# Group: <GROUP_NUMBER> | Created: 2026-11-30 | Members: <NAMES>
"""GreenAgent, YellowAgent, RedAgent: percepts -> deliberate -> do."""


def deliberate(knowledge: dict) -> dict:
    """Pure function of `knowledge`; must not read anything else."""
    raise NotImplementedError


class RobotAgent:
    def __init__(self, knowledge=None):
        self.knowledge = knowledge or {}

    def step_agent(self, percepts):
        self.knowledge["percepts"] = percepts
        action = deliberate(self.knowledge)
        return action


class GreenAgent(RobotAgent):
    """Zone z1 only: 2 green -> 1 yellow, carry east."""


class YellowAgent(RobotAgent):
    """Zones z1-z2: 2 yellow -> 1 red, carry east."""


class RedAgent(RobotAgent):
    """Zones z1-z3: carry 1 red to the disposal zone."""
