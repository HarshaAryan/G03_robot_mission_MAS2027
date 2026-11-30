# Group: <GROUP_NUMBER> | Created: 2026-11-30 | Members: <NAMES>
"""Step 4 supervisors behind a common interface. No API key in the repo: read from env."""


class Supervisor:
    def decide(self, digest: dict):
        """Return a directive dict, or None to keep the previous one."""
        raise NotImplementedError


class MockSupervisor(Supervisor):
    """Deterministic, scripted, offline."""


class SymbolicSupervisor(Supervisor):
    """Hand-written rule (e.g. sectors proportional to estimated remaining waste)."""


class LLMSupervisor(Supervisor):
    """Calls an LLM; key from environment; cache by digest hash; validate schema."""
