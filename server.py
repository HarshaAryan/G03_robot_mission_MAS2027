# Group: G03 | Created: 2026-12-07 | Members: <NAMES>
"""Visualisation. Start with: solara run server.py"""
from mesa.visualization import SolaraViz, make_plot_component, make_space_component

from agents import RobotAgent
from model import RobotMission
from objects import Radioactivity, Waste, WasteDisposalZone

ZONE_COLORS = {1: "#dff2d8", 2: "#fff4bf", 3: "#f6cfcf"}
WASTE_COLORS = {"green": "tab:green", "yellow": "gold", "red": "tab:red"}


def agent_portrayal(agent):
    if isinstance(agent, Radioactivity):
        return {"color": ZONE_COLORS[agent.zone], "marker": "s", "size": 330, "zorder": 0}
    if isinstance(agent, WasteDisposalZone):
        return {"color": "black", "marker": "X", "size": 150, "zorder": 1}
    if isinstance(agent, Waste):
        return {"color": WASTE_COLORS[agent.color], "marker": "s", "size": 60,
                "zorder": 2, "edgecolors": "black"}
    if isinstance(agent, RobotAgent):
        return {"color": WASTE_COLORS[agent.label], "marker": "o", "size": 110,
                "zorder": 3, "edgecolors": "black"}
    return {}


model_params = {
    "n_green": {"type": "SliderInt", "value": 3, "label": "Green robots", "min": 1, "max": 8, "step": 1},
    "n_yellow": {"type": "SliderInt", "value": 3, "label": "Yellow robots", "min": 1, "max": 8, "step": 1},
    "n_red": {"type": "SliderInt", "value": 3, "label": "Red robots", "min": 1, "max": 8, "step": 1},
    "n_waste": {"type": "SliderInt", "value": 12, "label": "Initial green wastes", "min": 4, "max": 40, "step": 4},
    "width": 15,
    "height": 10,
    "seed": 0,
}

model1 = RobotMission(seed=0)

page = SolaraViz(
    model1,
    components=[
        make_space_component(agent_portrayal),
        make_plot_component(["Green waste", "Yellow waste", "Red waste", "Stored"]),
    ],
    model_params=model_params,
    name="Robot Mission",
)
page
