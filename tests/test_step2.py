# Group: G03 | Created: 2026-12-25
"""Step 2: communication layer and hand-over announcements."""
import pytest

from actions import DROP, WAIT
from agents import GreenAgent, RedAgent, YellowAgent, compose_messages, update
from communication import WASTE_AVAILABLE, CommunicationLayer
from model import RobotMission


def finish(model):
    while model.running:
        model.step()
    return model


def test_communication_off_is_step1():
    """With communication off, nothing is sent and seed 0 gives the step 1 result."""
    m = finish(RobotMission(seed=0, communication=False))
    assert m.comm.total_sent == 0
    assert (m.steps, m.failed_actions) == (254, 0)


def test_layer_delivers_by_role_and_not_to_sender():
    m = RobotMission(seed=0)
    green = next(r for r in m.robots if isinstance(r, GreenAgent))
    layer = CommunicationLayer()
    layer.send(green.unique_id, "role:yellow", WASTE_AVAILABLE, {"color": "yellow", "pos": (7, 2)}, 5)
    layer.deliver(m.robots)
    for r in m.robots:
        assert len(r.mailbox) == (1 if isinstance(r, YellowAgent) else 0)
    assert layer.sent[WASTE_AVAILABLE] == 1


def test_message_reaches_deliberate_only_through_knowledge():
    """A received announcement becomes a known waste in the robot's knowledge."""
    m = RobotMission(seed=0)
    yellow = next(r for r in m.robots if isinstance(r, YellowAgent))
    layer = CommunicationLayer()
    seen = yellow.percepts["cells"]
    far = next((7, y) for y in range(8) if (7, y) not in seen)
    msg = layer.send(0, "role:yellow", WASTE_AVAILABLE, {"color": "yellow", "pos": far}, 1)
    yellow.knowledge["inbox"] = [msg]
    update(yellow.knowledge, yellow.percepts)
    assert yellow.knowledge["known_wastes"].get(far) == "yellow"
    assert yellow.knowledge["inbox"] == []


def test_own_percept_overrides_a_message():
    """A report about a cell the robot sees empty right now is discarded."""
    m = RobotMission(seed=0)
    yellow = next(r for r in m.robots if isinstance(r, YellowAgent))
    here = yellow.percepts["pos"]
    layer = CommunicationLayer()
    msg = layer.send(0, "role:yellow", WASTE_AVAILABLE, {"color": "yellow", "pos": here}, 1)
    yellow.knowledge["inbox"] = [msg]
    update(yellow.knowledge, yellow.percepts)
    assert here not in yellow.knowledge["known_wastes"]


def test_only_hand_overs_are_announced():
    m = RobotMission(seed=0)
    green = next(r for r in m.robots if isinstance(r, GreenAgent))
    red = next(r for r in m.robots if isinstance(r, RedAgent))
    k = dict(green.knowledge, pos=(7, 3), carrying=["yellow"])
    assert compose_messages(k, DROP, "ok") == [
        ("role:yellow", WASTE_AVAILABLE, {"color": "yellow", "pos": (7, 3)})]
    assert compose_messages(k, DROP, "failed") == []
    assert compose_messages(k, WAIT, "ok") == []
    assert compose_messages(dict(k, carrying=["green"]), DROP, "ok") == []  # released partial load
    assert compose_messages(dict(red.knowledge, carrying=["red"]), DROP, "ok") == []


@pytest.mark.parametrize("seed", range(10))
def test_mission_completes_with_communication(seed):
    m = finish(RobotMission(seed=seed, communication=True))
    assert m.stored == m.target_stored
    # 12 green -> 6 yellow hand-overs (to yellow robots) + 3 red hand-overs (to the red robot)
    assert m.comm.sent[WASTE_AVAILABLE] == 9
