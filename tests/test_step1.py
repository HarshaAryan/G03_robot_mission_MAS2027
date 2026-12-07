# Group: G03 | Created: 2026-12-07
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


def test_reference_configuration():
    """Defaults follow section 1.5 of the brief."""
    m = make_model()
    assert (m.width, m.height, m.zone_width, m.max_steps) == (24, 8, 8, 2000)
    counts = {cls: sum(isinstance(r, cls) for r in m.robots)
              for cls in (GreenAgent, YellowAgent, RedAgent)}
    assert counts == {GreenAgent: 2, YellowAgent: 2, RedAgent: 1}
    assert m.disposal_pos == (23, 4)  # easternmost column, middle row, fixed
    assert m.target_stored == 3


def test_robots_perceive_zone_not_radioactivity():
    """Percepts give the zone (1-3), never the exact radioactivity number."""
    m = make_model()
    for r in m.robots:
        for content in r.percepts["cells"].values():
            assert content["zone"] in (1, 2, 3)
            assert "radioactivity" not in content


@pytest.mark.parametrize("seed", range(10))
def test_mission_completes(seed):
    m = make_model(seed)
    while m.running:
        m.step()
    assert m.stored == m.target_stored
