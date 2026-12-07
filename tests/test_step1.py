# Group: G03 | Created: 2026-12-07 | Members: <NAMES>
import pytest

from actions import EAST, TRANSFORM, move, pickup
from agents import GreenAgent, RedAgent, YellowAgent
from model import RobotMission


def make_model(seed=0):
    return RobotMission(seed=seed)


def test_robots_never_leave_their_zones():
    m = make_model()
    limits = {GreenAgent: 1, YellowAgent: 2, RedAgent: 3}
    while m.running:
        m.step()
        for r in m.robots:
            assert m.zone_of(r.pos[0]) <= limits[type(r)]


def test_green_cannot_enter_z2():
    m = make_model()
    green = next(r for r in m.robots if isinstance(r, GreenAgent))
    m.grid.move_agent(green, (m.zone_width - 1, 0))
    assert m._apply(green, move(EAST)) is False


def test_transform_needs_two_wastes():
    m = make_model()
    green = next(r for r in m.robots if isinstance(r, GreenAgent))
    green.carrying = ["green"]
    assert m._apply(green, TRANSFORM) is False
    green.carrying = ["green", "green"]
    assert m._apply(green, TRANSFORM) is True
    assert green.carrying == ["yellow"]


def test_pickup_fails_without_waste():
    m = make_model()
    yellow = next(r for r in m.robots if isinstance(r, YellowAgent))
    assert m._apply(yellow, pickup("yellow")) is False


@pytest.mark.parametrize("seed", range(10))
def test_mission_completes(seed):
    m = make_model(seed)
    while m.running:
        m.step()
    assert m.stored == m.target_stored
