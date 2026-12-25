# Group: G03 | Created: 2026-12-07
"""RobotMission model: grid, scheduling, data collection and Model.do."""
import mesa

from actions import DIRECTIONS
from agents import GreenAgent, RedAgent, RobotAgent, YellowAgent
from communication import CommunicationLayer
from objects import Radioactivity, Waste, WasteDisposalZone


def count_waste(color):
    def reporter(model):
        return sum(1 for a in model.agents if isinstance(a, Waste) and a.color == color)

    return reporter


class RobotMission(mesa.Model):
    # Defaults = reference configuration of the project brief (section 1.5)
    def __init__(self, width=24, height=8, n_green=2, n_yellow=2, n_red=1,
                 n_waste=12, max_steps=2000, communication=False, seed=None):
        super().__init__(rng=seed)
        self.communication = communication  # step 2 on/off; off = step 1 behaviour
        self.comm = CommunicationLayer()
        self.width, self.height = width, height
        self.zone_width = width // 3
        self.max_steps = max_steps
        self.n_waste = n_waste
        self.stored = 0
        self.failed_actions = 0
        self.grid = mesa.space.MultiGrid(width, height, torus=False)

        for x in range(width):
            for y in range(height):
                self.grid.place_agent(Radioactivity(self, self.zone_of(x)), (x, y))

        # Easternmost column, middle row, fixed (brief 1.5)
        self.disposal_pos = (width - 1, height // 2)
        self.grid.place_agent(WasteDisposalZone(self), self.disposal_pos)

        for _ in range(n_waste):
            x = self.random.randrange(self.zone_width)
            y = self.random.randrange(height)
            self.grid.place_agent(Waste(self, "green"), (x, y))

        self.robots = []
        for cls, n in ((GreenAgent, n_green), (YellowAgent, n_yellow), (RedAgent, n_red)):
            for _ in range(n):
                robot = cls(self)
                x = self.random.randrange(self.zone_width * cls.max_zone)
                self.grid.place_agent(robot, (x, self.random.randrange(height)))
                self.robots.append(robot)
        for robot in self.robots:
            robot.percepts = self.get_percepts(robot, "ok")

        self.datacollector = mesa.DataCollector(model_reporters={
            "Green waste": count_waste("green"),
            "Yellow waste": count_waste("yellow"),
            "Red waste": count_waste("red"),
            "Carried": lambda m: sum(len(r.carrying) for r in m.robots),
            "Stored": lambda m: m.stored,
            "Failed actions": lambda m: m.failed_actions,
            "Messages": lambda m: m.comm.total_sent,
        })
        self.datacollector.collect(self)

    def zone_of(self, x):
        return min(x // self.zone_width, 2) + 1

    @property
    def target_stored(self):
        return self.n_waste // 4  # 4 green -> 2 yellow -> 1 red

    def _cell_content(self, pos):
        # Robots perceive the zone (1 low, 2 medium, 3 high), never the exact
        # radioactivity number (brief 1.2 and 3.1).
        content = {"wastes": [], "robots": 0, "zone": None, "disposal": False}
        for a in self.grid.get_cell_list_contents([pos]):
            if isinstance(a, Waste):
                content["wastes"].append(a.color)
            elif isinstance(a, RobotAgent):
                content["robots"] += 1
            elif isinstance(a, Radioactivity):
                content["zone"] = a.zone
            elif isinstance(a, WasteDisposalZone):
                content["disposal"] = True
        return content

    def get_percepts(self, agent, result):
        x, y = agent.pos
        cells = {}
        for pos in [(x, y)] + [(x + dx, y + dy) for dx, dy in DIRECTIONS]:
            if not self.grid.out_of_bounds(pos):
                cells[pos] = self._cell_content(pos)
        return {"pos": agent.pos, "cells": cells, "result": result}

    def _wastes_at(self, pos, color):
        return [a for a in self.grid.get_cell_list_contents([pos])
                if isinstance(a, Waste) and a.color == color]

    def _apply(self, agent, action):
        """Return True if the action was feasible and performed."""
        kind = action["type"]
        if kind == "wait":
            return True
        if kind == "move":
            x, y = agent.pos
            target = (x + action["dir"][0], y + action["dir"][1])
            if self.grid.out_of_bounds(target) or self.zone_of(target[0]) > agent.max_zone:
                return False
            self.grid.move_agent(agent, target)
            return True
        if kind == "pickup":
            wastes = self._wastes_at(agent.pos, action["color"])
            if (not wastes or action["color"] != agent.input_color
                    or len(agent.carrying) >= agent.need
                    or agent.output_color in agent.carrying):
                return False
            self.grid.remove_agent(wastes[0])
            wastes[0].remove()
            agent.carrying.append(action["color"])
            return True
        if kind == "transform":
            if agent.output_color is None or agent.carrying != [agent.input_color] * agent.need:
                return False
            agent.carrying = [agent.output_color]
            return True
        if kind == "drop":
            if not agent.carrying:
                return False
            color = agent.carrying[0]
            if agent.pos == self.disposal_pos:
                if color != "red":
                    return False
                self.stored += 1
            else:
                self.grid.place_agent(Waste(self, color), agent.pos)
            agent.carrying.pop(0)
            return True
        return False

    def do(self, agent, action):
        """Check feasibility, apply consequences, return the agent's new percepts."""
        ok = self._apply(agent, action)
        if not ok:
            self.failed_actions += 1
        return self.get_percepts(agent, "ok" if ok else "failed")

    def step(self):
        robots = list(self.robots)
        self.random.shuffle(robots)
        for robot in robots:
            robot.step_agent()
        if self.communication:
            self.comm.deliver(self.robots)  # read by each robot at its next turn
        self.datacollector.collect(self)
        if self.stored >= self.target_stored or self.steps >= self.max_steps:
            self.running = False
