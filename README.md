# Robot Mission MAS 2027

Multi-agent simulation (CentraleSupelec, M2 AI, 2026-2027): green, yellow and red robots collect, transform and store hazardous waste across three radioactivity zones (z1, z2, z3).

## A. Understand the system
1. Context and objective
2. Assumptions and simplifications
3. Architecture (`agents.py`, `objects.py`, `model.py`, `run.py`, `server.py`, `supervisors.py`)
4. Agent roles and perceive-deliberate-act cycle
5. Environment, actions, constraints, handovers

## B. Install and run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run.py
pytest
```

## C. Investigation
Stages: 1 no communication, 2 communication, 3 uncertainty, 4 LLM supervisor (None / Symbolic / LLM).
Hypotheses, parameters, metrics, seeds (>= 10 runs, mean and dispersion), results: TODO.

## D. Team
Decisions, task allocation, AI tools used and verification, limitations, learning outcomes: TODO. See `docs/`.

## Secrets
No API keys in the repo; the LLM key is read from the environment. Runs end to end with `MockSupervisor`.
