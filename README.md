# G03 - Robot Mission MAS 2027

Multi-Agent Systems project (CentraleSupelec, 2026-2027): robots collect, transform and store hazardous waste in a three-zone environment.

Status: **Phase 1 (Step 1, agents without communication) is implemented.** Steps 2-4 (communication, uncertainty, supervisor) are planned, see the last section.

Course documents: [`docs/brief/`](docs/brief/). Architecture notes: [`docs/multi_agent_robotic_mission_architecture_brief.md`](docs/multi_agent_robotic_mission_architecture_brief.md).

## Quick start

```bash
cd G03_robot__mission_MAS2027
./run.sh                      # macOS/Linux: creates .venv, installs, opens the visualisation
./run.sh headless --seed 1    # no browser: prints a summary, saves results/step1_wastes.png
python -m pytest              # tests (after activating .venv)
```

On Windows use `run.bat` and `run.bat headless --seed 1`. The visualisation is at http://localhost:8765; press play (or step) in the page. Tested with Python 3.14 and Mesa 3.5.

---

## 1. The mission

The grid is split west to east into three zones. Radioactivity rises towards the east, and each robot type tolerates only up to a limit.

```
 west                                                          east
 x=0        x=4 | x=5        x=9 | x=10                 x=14
 +--------------+---------------+------------------------+
 |  Z1  low     |  Z2  medium   |  Z3  high              |
 |  0 - 0.33    |  0.33 - 0.66  |  0.66 - 1              |
 |              |               |                    [D] |  D = disposal cell
 |  G G G  ...  |               |                        |      (random row, last column)
 |  (green      |               |                        |
 |   wastes     |               |                        |
 |   start here)|               |                        |
 +--------------+---------------+------------------------+
   Green robot:   z1 only         ^border z1/z2   ^border z2/z3
   Yellow robot:  z1 + z2
   Red robot:     z1 + z2 + z3
```

| Robot | Allowed zones | Task |
|-------|---------------|------|
| Green | z1 | pick up 2 green, transform into 1 yellow, drop it on the z1/z2 border |
| Yellow | z1, z2 | pick up 2 yellow, transform into 1 red, drop it on the z2/z3 border |
| Red | z1, z2, z3 | pick up 1 red, carry it to the disposal cell and put it away |

No robot can finish the chain alone, so the mission needs **hand-overs at the zone borders**:

```mermaid
flowchart LR
    W1["4 green wastes<br/>in z1"] -->|"Green robots<br/>pick 2, transform"| Y1["2 yellow wastes<br/>dropped at z1/z2 border"]
    Y1 -->|"Yellow robots<br/>pick 2, transform"| R1["1 red waste<br/>dropped at z2/z3 border"]
    R1 -->|"Red robot<br/>pick 1, carry east"| D["Stored in the<br/>disposal cell"]
```

The mission ends when `n_waste // 4` red wastes are stored (4 green -> 2 yellow -> 1 red) or after `max_steps` (1000). Defaults: 15x10 grid, 3 robots per type, 12 green wastes, so 3 red wastes must be stored.

---

## 2. Who is in control

There is no central controller. Each robot decides alone from what it can see; the model only checks and applies what robots ask for.

```mermaid
flowchart TB
    subgraph MODEL["RobotMission (model.py): the environment owns reality"]
        TRUTH["Ground truth<br/>grid, wastes, radioactivity, positions"]
        DO["do(agent, action)<br/>1. check feasibility<br/>2. apply effects<br/>3. return new percepts"]
    end
    subgraph ROBOT["One robot (agents.py)"]
        K[("knowledge<br/>own state + memory")]
        DEL["deliberate(knowledge)<br/>pure function"]
    end
    TRUTH -. "only the own cell and 4 neighbours" .-> DO
    DO -- "percepts" --> K
    K --> DEL
    DEL -- "action proposal" --> DO
    DO --> TRUTH
```

| Question | Answer |
|----------|--------|
| Who decides what a robot does? | The robot itself, in `deliberate()` |
| Who changes the world? | Only `RobotMission.do()` |
| Can a robot cheat or break a rule? | No: an infeasible action is ignored and counted as a failed action |
| Can a robot see the whole map? | No: it sees only its own cell and the 4 neighbours, plus what it remembers |
| Who tells robots the order? | Nobody: robots are shuffled randomly every step |
| Do robots talk to each other? | Not in Step 1. They coordinate only indirectly, through wastes left on the grid |

### One simulation step

```mermaid
sequenceDiagram
    participant M as RobotMission.step()
    participant R as Robot (random order)
    participant D as deliberate()
    M->>M: shuffle the robot list
    loop for each robot
        M->>R: step_agent()
        R->>R: update(knowledge, percepts)
        R->>D: deliberate(knowledge)
        D-->>R: action (move / pickup / transform / drop / wait)
        R->>M: do(robot, action)
        M->>M: feasible? apply or count as failed
        M-->>R: new percepts
    end
    M->>M: collect data, check end condition
```

---

## 3. How a robot decides (the rules)

`deliberate()` in [agents.py](agents.py) is one ordered rule list, shared by all three robot types. The first rule that applies wins. The types differ only in their configuration:

| Setting | Green | Yellow | Red |
|---------|-------|--------|-----|
| `input` (waste it collects) | green | yellow | red |
| `output` (waste it produces) | yellow | red | none |
| `need` (input wastes to carry) | 2 | 2 | 1 |
| `max_radioactivity` it tolerates | 0.33 | 0.66 | 1.0 |

```mermaid
flowchart TD
    S([deliberate]) --> Q1{"Carrying the<br/>output waste?<br/>red: carrying a red?"}
    Q1 -- yes --> Q1a{"Red robot?"}
    Q1a -- no --> Q1b{"At the east border<br/>of my zone?"}
    Q1b -- yes --> A1["DROP: hand over"]
    Q1b -- no --> A2["MOVE east"]
    Q1a -- yes --> Q1c{"On the<br/>disposal cell?"}
    Q1c -- yes --> A3["DROP: store it"]
    Q1c -- no --> Q1d{"Disposal cell<br/>in sight?"}
    Q1d -- yes --> A4["MOVE onto it"]
    Q1d -- no --> A5["MOVE east, then<br/>up or down along the last column"]
    Q1 -- no --> Q2{"Holding a full<br/>input set (2)?"}
    Q2 -- yes --> A6["TRANSFORM"]
    Q2 -- no --> Q3{"Input waste on my cell<br/>and room to carry it?"}
    Q3 -- yes --> A7["PICK UP"]
    Q3 -- no --> Q4{"Holding a lone load<br/>for over 30 steps?"}
    Q4 -- yes --> A8["DROP it, then ignore<br/>wastes for 40 steps"]
    Q4 -- no --> Q5{"Remember an input<br/>waste somewhere?"}
    Q5 -- yes --> A9["MOVE towards the nearest"]
    Q5 -- no --> A10["MOVE to the least<br/>visited neighbour"]
```

### How the code maps to the rules

| Behaviour | Where |
|-----------|-------|
| Merge percepts into memory, remember or forget wastes | `update()` |
| Which neighbour cells may I enter (exists and radioactivity <= my limit) | `_allowed_moves()` |
| Detect my zone border: next cell east is off-grid or more radioactive than I tolerate | `_at_east_border()` |
| Random walk that prefers unvisited cells | `_least_visited()` |
| Walk towards a remembered waste | `_toward()` (Manhattan distance) |
| Rule list | `deliberate()` |
| Per-type configuration | `GreenAgent`, `YellowAgent`, `RedAgent` class attributes |
| Feasibility and effects of actions | `RobotMission._apply()` and `do()` in [model.py](model.py) |

Design points:
- `deliberate()` reads only its `knowledge` argument, never the model or the grid. Randomness comes from the RNG stored in the knowledge.
- Robots find the zone border from the radioactivity they see, not from a hard-coded column.
- The robot proposes, the environment disposes: `do()` re-checks every action, because a robot's belief may be outdated (for example the waste it targeted was picked up by another robot).

### What `do()` accepts

| Action | Feasible when |
|--------|---------------|
| move | the target cell exists and its zone is allowed for the robot type |
| pickup | a waste of the robot's input colour is on the cell, it has room, and it is not carrying its output |
| transform | it carries exactly `need` input wastes (not red robots) |
| drop | it carries something; on the disposal cell only red waste, which then counts as stored |
| wait | always |

### How robots move

```mermaid
stateDiagram-v2
    [*] --> Search
    Search --> Pick: input waste on my cell
    Search --> Approach: input waste remembered
    Approach --> Pick: reached it
    Pick --> Search: still need more wastes
    Pick --> Transform: carrying a full set
    Transform --> Deliver: output waste created
    Deliver --> Search: dropped at the border or disposal
    Search --> Release: lone load kept 30 steps without a target
    Release --> Search: dropped, ignore wastes for 40 steps
```

- **Search**: step to a neighbouring cell, preferring the least visited one, so the robot sweeps its zone instead of dithering. Whenever a neighbouring cell holds an input waste, it is written into memory.
- **Approach**: greedy steps that reduce the Manhattan distance to the nearest remembered waste.
- **Deliver**: green and yellow robots walk east until the next cell would be too radioactive, then drop. A red robot walks east to the last column, slides along it until it sees the disposal cell, and drops there.
- **Release**: a safety rule against deadlock. Without it, two robots each holding one waste can wait for each other forever (this happened with seed 4).

---

## 4. Code structure

| File | Role |
|------|------|
| `objects.py` | Passive objects: `Radioactivity`, `WasteDisposalZone`, `Waste` |
| `actions.py` | Action proposals: move, pickup, transform, drop, wait |
| `agents.py` | `GreenAgent`, `YellowAgent`, `RedAgent`; `update`, `deliberate`, `step_agent` |
| `model.py` | `RobotMission`: grid, scheduling, data collection, `do(agent, action)` |
| `run.py` | Headless run: summary and chart |
| `server.py` | Solara visualisation |
| `run.sh`, `run.bat` | One-command launchers |
| `tests/` | pytest tests |

Percepts returned by `do()`: `{"pos", "cells": {pos: {wastes, robots, radioactivity, disposal}}, "result": "ok" or "failed"}`.

Visualisation legend: pale green, yellow and pink cells are z1, z2 and z3; coloured circles are robots; small squares are wastes; the black cross is the disposal cell.

---

## 5. Step 1 results

- Seed 0: all 3 red wastes stored after 119 steps, 1 failed action.
- Seeds 0-29 (15x10, 3 robots per type, 12 wastes): all runs complete, mean 233 steps, mean 1.6 failed actions.
- Chart: [`results/step1_wastes.png`](results/step1_wastes.png) (green, yellow and red wastes on the grid, and wastes stored, over time).
- Tests: 14 pytest tests pass (zone limits, transform and pickup rules, 10 seeds complete).

Not yet done: formal hypotheses, repeated-run statistics with dispersion, parameter sweeps (Phase 2). Logs: [`docs/experiment_log.md`](docs/experiment_log.md), [`docs/decision_log.md`](docs/decision_log.md), [`docs/prompt_log.md`](docs/prompt_log.md).

## 6. Known limitations
- No communication: robots find wastes only by walking next to them, so the search is slow and the same cell may be visited by several robots.
- Two robots can target the same waste; the loser's pickup fails (this causes the failed actions).
- With `n_waste` not a multiple of 4, the leftovers cannot be completed.
- The release rule values (30 and 40 steps) are not tuned.
- The visualisation prints Mesa deprecation warnings (`make_space_component`, dict portrayals); it works.

## 7. Plan (Phase 2)
1. Step 2: messages (mailbox), waste and hand-over announcements, claims to avoid duplicate work.
2. Step 3: noisy perception and message loss or delay, Bayesian beliefs, utility-based decisions.
3. Step 4: `MockSupervisor`, `SymbolicSupervisor`, `LLMSupervisor` with schema validation, fallback and caching.
4. Experiments over at least 10 seeds with mean and dispersion, reports in `docs/`.

## Team
Group G03: <NAMES>. AI usage is logged in [`docs/prompt_log.md`](docs/prompt_log.md).
