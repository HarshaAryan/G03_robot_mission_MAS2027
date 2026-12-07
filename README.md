# G03 - Robot Mission MAS 2027

Multi-Agent Systems project (CentraleSupelec, 2026-2027): robots collect, transform and store hazardous waste in a three-zone environment.

Status: **Phase 1 (Step 1, agents without communication) is implemented.** Steps 2-4 (communication, uncertainty, supervisor) are planned, see the end.

Course documents: [`docs/brief/`](docs/brief/). Architecture notes: [`docs/multi_agent_robotic_mission_architecture_brief.md`](docs/multi_agent_robotic_mission_architecture_brief.md).

## Mission

The grid is split west to east into three zones: z1 (radioactivity 0-0.33), z2 (0.33-0.66), z3 (0.66-1). Green wastes start in z1. The disposal cell is a random cell of the easternmost column.

| Robot | Allowed zones | Task |
|-------|---------------|------|
| Green | z1 | pick up 2 green, transform into 1 yellow, drop it on the z1/z2 border |
| Yellow | z1, z2 | pick up 2 yellow, transform into 1 red, drop it on the z2/z3 border |
| Red | z1, z2, z3 | pick up 1 red, carry it to the disposal cell and put it away |

No robot can finish the chain alone, so the mission requires hand-overs at zone borders.

## Architecture

| File | Role |
|------|------|
| `objects.py` | Passive objects: `Radioactivity`, `WasteDisposalZone`, `Waste` |
| `actions.py` | Action proposals: move, pickup, transform, drop, wait |
| `agents.py` | `GreenAgent`, `YellowAgent`, `RedAgent`; `update`, `deliberate`, `step_agent` |
| `model.py` | `RobotMission`: grid, scheduling, data collection, `do(agent, action)` |
| `run.py` | Headless run, prints a summary and saves the chart |
| `server.py` | Solara visualisation |
| `tests/` | pytest tests |

```mermaid
flowchart LR
    A["Robot agent<br/>knowledge"] -- "action proposal" --> M["Model.do<br/>validates and applies"]
    M -- "percepts: own cell + 4 neighbours" --> A
```

Control flow of one agent step (`RobotAgent.step_agent`):

```python
update(self.knowledge, percepts)
action = deliberate(self.knowledge)
percepts = self.model.do(self, action)
```

- `deliberate()` reads only its `knowledge` argument; the grid is never accessible to it.
- Only `Model.do()` changes the world. An infeasible action does nothing and is counted in `failed_actions`.
- Percepts are a dictionary: `{"pos", "cells": {pos: {wastes, robots, radioactivity, disposal}}, "result"}`.

### Agent policy (Step 1)
Knowledge: position, carried wastes, remembered positions of seen input wastes, visit counts per cell.

Priority of rules in `deliberate`:
1. Carrying the output waste: go east and drop it at the zone border (red robot: look for the disposal cell and drop it there).
2. Holding a full set of input wastes: transform.
3. Input waste on the current cell and room to carry it: pick up.
4. Otherwise go to the nearest remembered input waste, else to the least visited neighbouring cell.

The robot knows its zone limit only as a maximum radioactivity it tolerates, and detects a border when the next cell to the east exceeds it.

Deadlock rule: if a robot holds a lone partial load (for example 1 green) for 30 steps without seeing any waste, it drops it and ignores wastes for 40 steps, so another robot can pair it. Without this, two robots each holding one waste can block the mission forever (seen with seed 4).

## Install and run

```bash
git clone https://github.com/HarshaAryan/G03_robot__mission_MAS2027.git
cd G03_robot__mission_MAS2027
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run.py --seed 0        # headless, saves results/step1_wastes.png
solara run server.py          # visualisation in the browser
python -m pytest              # tests
```

Tested with Python 3.14 and Mesa 3.5. A FutureWarning about the `seed` keyword and deprecated visualisation helpers is expected.

Default model: 15x10 grid, 3 robots per type, 12 green wastes. The mission ends when `n_waste // 4` red wastes are stored (4 green -> 2 yellow -> 1 red) or after `max_steps` (1000).

## Step 1 results

Example, seed 0: all 3 red wastes stored after 119 steps, 1 failed action. Over seeds 0-29 all runs complete, mean 233 steps and 1.6 failed actions. Chart: [`results/step1_wastes.png`](results/step1_wastes.png).

Not yet done: repeated-run statistics with dispersion, a formal hypothesis and metric set (Phase 2).

## Known limitations
- No communication: robots find wastes only by walking next to them.
- With `n_waste` not a multiple of 4, the leftovers cannot be completed.
- The yellow waste dropped at a border is found by chance, which is slow.
- A pickup race (two robots target the same waste) causes the failed actions.

## Plan (Phase 2)
1. Step 2: messages (mailbox), waste and hand-over announcements, claims.
2. Step 3: noisy perception and message loss/delay, Bayesian beliefs, utility-based decisions.
3. Step 4: `MockSupervisor`, `SymbolicSupervisor`, `LLMSupervisor` with schema validation, fallback and caching.
4. Experiments over at least 10 seeds with mean and dispersion, reports in `docs/`.

## Team
Group G03: <NAMES>. AI usage is logged in [`docs/prompt_log.md`](docs/prompt_log.md).
