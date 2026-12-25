# Group: G03 | Created: 2026-12-25
"""Communication layer (step 2): structured messages and mailboxes.

Robots never talk to each other directly. A robot gives a message to the
layer with `send`; at the end of the step the layer delivers it to the
mailbox of every receiver. The robot reads its mailbox at its next turn, in
`update()`, so messages reach `deliberate()` only through `knowledge`.

Delivery is reliable and takes one step. Loss and delay (brief, step 3,
source (c)) can be added in `deliver()` without changing the robots.
"""
from collections import Counter
from dataclasses import dataclass, field
from itertools import count

# Message types
WASTE_AVAILABLE = "WASTE_AVAILABLE"  # "a waste of colour c lies at pos"


@dataclass(frozen=True)
class Message:
    """Envelope suggested by the professor: sender, receiver, type, content, time."""

    msg_id: int
    sender: int  # unique_id of the sending robot
    receiver: str  # "role:<label>" (all robots of a type) or "id:<unique_id>"
    msg_type: str
    content: dict
    timestamp: int  # step at which it was sent


@dataclass
class CommunicationLayer:
    sent: Counter = field(default_factory=Counter)  # number of messages sent, by type
    _outbox: list = field(default_factory=list)
    _ids: count = field(default_factory=lambda: count(1))

    def send(self, sender, receiver, msg_type, content, timestamp):
        msg = Message(next(self._ids), sender, receiver, msg_type, dict(content), timestamp)
        self._outbox.append(msg)
        self.sent[msg_type] += 1
        return msg

    def deliver(self, robots):
        """Move every pending message into the mailbox of its receivers."""
        pending, self._outbox = self._outbox, []
        for msg in pending:
            kind, _, name = msg.receiver.partition(":")
            for robot in robots:
                if robot.unique_id == msg.sender:
                    continue
                if (kind == "role" and robot.label == name) or \
                        (kind == "id" and str(robot.unique_id) == name):
                    robot.mailbox.append(msg)

    @property
    def total_sent(self):
        return sum(self.sent.values())
