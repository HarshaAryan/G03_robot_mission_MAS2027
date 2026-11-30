# Group: <GROUP_NUMBER> | Created: 2026-11-30 | Members: <NAMES>
"""RobotMission model: grid setup and Model.do(agent, action) (environment is sole judge)."""


class RobotMission:
    def __init__(self, width=15, height=10, seed=0, **params):
        self.width, self.height, self.seed = width, height, seed
        self.params = params

    def do(self, agent, action):
        """Check feasibility, apply consequences, return percepts of adjacent tiles."""
        raise NotImplementedError
