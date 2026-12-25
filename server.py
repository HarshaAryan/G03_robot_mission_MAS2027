# Group: G03 | Created: 2026-12-07
"""Visualisation. Start with: solara run server.py"""
from mesa.visualization import SolaraViz, make_plot_component, make_space_component

from agents import RobotAgent
from model import RobotMission
from objects import Radioactivity, Waste, WasteDisposalZone

ZONE_COLORS = {1: "#dff2d8", 2: "#fff4bf", 3: "#f6cfcf"}
WASTE_COLORS = {"green": "tab:green", "yellow": "gold", "red": "tab:red"}


def agent_portrayal(agent):
    if isinstance(agent, Radioactivity):
        return {"color": ZONE_COLORS[agent.zone], "marker": "s", "size": 600, "zorder": 0}
    if isinstance(agent, WasteDisposalZone):
        return {"color": "black", "marker": "X", "size": 300, "zorder": 1}
    if isinstance(agent, Waste):
        return {"color": WASTE_COLORS[agent.color], "marker": "s", "size": 90,
                "zorder": 2, "edgecolors": "black"}
    if isinstance(agent, RobotAgent):
        return {"color": WASTE_COLORS[agent.label], "marker": "o", "size": 200,
                "zorder": 3, "edgecolors": "black"}
    return {}


def shape_grid(ax):
    """Square cells, wide figure for the 24 x 8 reference grid."""
    ax.set_aspect("equal")
    ax.figure.set_size_inches(10, 3.8)


# Defaults = reference configuration of the brief (section 1.5)
model_params = {
    "n_green": {"type": "SliderInt", "value": 2, "label": "Green robots", "min": 1, "max": 8, "step": 1},
    "n_yellow": {"type": "SliderInt", "value": 2, "label": "Yellow robots", "min": 1, "max": 8, "step": 1},
    "n_red": {"type": "SliderInt", "value": 1, "label": "Red robots", "min": 1, "max": 8, "step": 1},
    "n_waste": {"type": "SliderInt", "value": 12, "label": "Initial green wastes", "min": 4, "max": 40, "step": 4},
    "communication": {"type": "Checkbox", "value": False, "label": "Step 2: hand-over messages"},
    "width": 24,
    "height": 8,
    "seed": 0,
}

model1 = RobotMission(seed=0)  # reference configuration

page = SolaraViz(
    model1,
    components=[
        make_space_component(agent_portrayal, post_process=shape_grid),
        make_plot_component({"Green waste": "tab:green", "Yellow waste": "gold",
                             "Red waste": "tab:red", "Stored": "black"}),
    ],
    model_params=model_params,
    name="Robot Mission",
)
page
