# G03 - Robot Mission MAS 2027

Multi-Agent Systems project (CentraleSupelec, 2026-2027): robots collect, transform and store hazardous waste in a three-zone environment.

Status: **Step 1 (agents without communication) is done on the reference configuration of the brief (section 1.5). Step 2 (communication) is in progress: the message layer and hand-over announcements work; claims and discovery messages are next** (open tasks: [`docs/team_tasks.md`](docs/team_tasks.md)). Steps 3-4 (uncertainty, supervisor) are planned; hypotheses and metrics are fixed in [`docs/hypotheses_and_metrics.md`](docs/hypotheses_and_metrics.md).

Course documents: [`docs/brief/`](docs/brief/). Architecture notes: [`docs/multi_agent_robotic_mission_architecture_brief.md`](docs/multi_agent_robotic_mission_architecture_brief.md).

## Quick start

```bash
cd G03_robot_mission_MAS2027
./run.sh                      # macOS/Linux: creates .venv, installs, opens the visualisation
./run.sh headless --seed 0    # one run: prints a summary, saves results/step1_wastes.png
./run.sh headless --batch     # reference seeds 0-9: mean and std, saves results/step1_batch.csv and .png
./run.sh headless --compare   # step 1 vs step 2 on seeds 0-9: results/step2_vs_step1.csv and .png
python -m pytest              # tests (after activating .venv)
```

On Windows use `run.bat`, `run.bat headless --seed 0`, `run.bat headless --batch` and `run.bat headless --compare`. Add `--communication` to `--seed` or `--batch` for step 2 agents; in the visualisation, tick "Step 2: hand-over messages". The visualisation is at http://localhost:8765; press play (or step) in the page. Tested with Python 3.14 and Mesa 3.5.

---

## 1. The mission

The grid is split west to east into three zones of 8 columns. Radioactivity rises towards the east, and each robot type is only allowed up to a given zone.

```
 west                                                                  east
 x=0              x=7 | x=8             x=15 | x=16            x=23
 +--------------------+--------------------+--------------------+
 |  Z1  low           |  Z2  medium        |  Z3  high          |  y=7
 |  0 - 0.33          |  0.33 - 0.66       |  0.66 - 1          |
 |                    |                    |                    |
 |  G G G  ...        |                    |                [D] |  y=4  D = disposal cell
 |  (12 green wastes  |                    |                    |       (last column, middle row, fixed)
 |   start here)      |                    |                    |
 |                    |                    |                    |  y=0
 +--------------------+--------------------+--------------------+
   Green robot:   z1 only   ^border z1/z2        ^border z2/z3
   Yellow robot:  z1 + z2
   Red robot:     z1 + z2 + z3
```

| Robot  | Allowed zones | Task                                                                  |
| ------ | ------------- | --------------------------------------------------------------------- |
| Green  | z1            | pick up 2 green, transform into 1 yellow, drop it on the z1/z2 border |
| Yellow | z1, z2        | pick up 2 yellow, transform into 1 red, drop it on the z2/z3 border   |
| Red    | z1, z2, z3    | pick up 1 red, carry it to the disposal cell and put it away          |

No robot can finish the chain alone, so the mission needs **hand-overs at the zone borders**:

```mermaid
flowchart LR
    W1["4 green wastes<br/>in z1"] -->|"Green robots<br/>pick 2, transform"| Y1["2 yellow wastes<br/>dropped at z1/z2 border"]
    Y1 -->|"Yellow robots<br/>pick 2, transform"| R1["1 red waste<br/>dropped at z2/z3 border"]
    R1 -->|"Red robot<br/>pick 1, carry east"| D["Stored in the<br/>disposal cell"]
```

### Reference configuration (brief, section 1.5)

These are the defaults of `RobotMission()`; every reported figure uses them.

| Parameter         | Value                                                                         |
| ----------------- | ----------------------------------------------------------------------------- |
| Grid              | 24 x 8, three zones of 8 columns, z1 to the west                              |
| Disposal cell     | easternmost column, middle row (`(23, 4)`), fixed                           |
| Initial wastes    | 12 green, random in z1, nothing elsewhere                                     |
| Robots            | 2 green, 2 yellow, 1 red                                                      |
| Carrying capacity | at most 2 wastes (green and yellow carry 2, red carries 1)                    |
| Moves             | one cell per step to one of the 4 neighbours; never outside the allowed zones |
| Occupancy         | several robots and wastes may share a cell                                    |
| Activation        | one activation per robot per step, random order redrawn every step            |
| Termination       | all wastes stored (12 green -> 6 yellow -> 3 red stored) or 2000 steps        |
| Seeds             | experiments use seeds 0 to 9                                                  |

Other values (grid size, robot numbers, wastes) can be passed to `RobotMission(...)` or changed with the sliders in the visualisation; they are variants, not the reference.

---

## 2. The problem seen as planning

The project is a multi-agent planning problem under constraints and partial observability: robots with different capabilities must reach a common goal, the tasks depend on each other, and each robot sees only its neighbourhood.

| Planning element | In our model                                                                                                                     |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Initial state    | robot positions, 12 green wastes in z1, radioactivity per cell, the disposal cell, empty loads                                   |
| Actions          | `move`, `pickup`, `transform`, `drop`, `wait` ([actions.py](actions.py))                                                |
| Preconditions    | checked by `Model.do()`, see the table in section 4                                                                            |
| Effects          | applied only by `Model.do()`: the robot moves, a waste leaves or enters the grid, a load changes colour, a red waste is stored |
| Goal             | 3 red wastes stored in the disposal cell                                                                                         |

The task dependencies are a chain: 2 green must be collected before a transform, the transform before the yellow hand-over, and so on. The six sub-problems and where we handle them:

| Sub-problem                          | Step 1 (now)                                      | Planned                                                 |
| ------------------------------------ | ------------------------------------------------- | ------------------------------------------------------- |
| Task planning (what, in which order) | fixed rule list per robot type                    | unchanged                                               |
| Task allocation (who does what)      | implicit: first robot to arrive takes the waste   | claims by message (step 2), supervisor sectors (step 4) |
| Resource management                  | carrying capacity, robot zones                    | shared view of free robots and loads (step 2)           |
| Path planning                        | greedy Manhattan moves, least-visited exploration | unchanged; targets come from messages                   |
| Coordination                         | indirect, through wastes dropped at borders       | announcements and claims (step 2)                       |
| Decision under uncertainty           | none (perfect percepts)                           | Bayesian beliefs and expected utility (step 3)          |

---

## 3. Who is in control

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
    TRUTH -. "only the own cell and 4 neighbours,<br/>zone instead of radioactivity" .-> DO
    DO -- "percepts" --> K
    K --> DEL
    DEL -- "action proposal" --> DO
    DO --> TRUTH
```

| Question                                   | Answer                                                                                                 |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------ |
| Who decides what a robot does?             | The robot itself, in `deliberate()`                                                                  |
| Who changes the world?                     | Only `RobotMission.do()`                                                                             |
| Can a robot cheat or break a rule?         | No: an infeasible action is ignored and counted as a failed action                                     |
| Can a robot see the whole map?             | No: it sees only its own cell and the 4 neighbours, plus what it remembers                             |
| Does a robot know the radioactivity value? | No: it perceives only the zone (1 low, 2 medium, 3 high), as the brief requires (sections 1.2 and 3.1) |
| Who tells robots the order?                | Nobody: robots are shuffled randomly every step                                                        |
| Do robots talk to each other?              | Not in Step 1. They coordinate only indirectly, through wastes left on the grid                        |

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

## 4. How a robot decides (the rules)

`deliberate()` in [agents.py](agents.py) is one ordered rule list, shared by all three robot types. The first rule that applies wins. The types differ only in their configuration:

| Setting                             | Green  | Yellow | Red  |
| ----------------------------------- | ------ | ------ | ---- |
| `input` (waste it collects)       | green  | yellow | red  |
| `output` (waste it produces)      | yellow | red    | none |
| `need` (input wastes to carry)    | 2      | 2      | 1    |
| `max_zone` (highest zone allowed) | 1      | 2      | 3    |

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

| Behaviour                                                                      | Where                                                          |
| ------------------------------------------------------------------------------ | -------------------------------------------------------------- |
| Merge percepts into memory, remember or forget wastes                          | `update()`                                                   |
| Which neighbour cells may I enter (exists and zone <= my `max_zone`)         | `_allowed_moves()`                                           |
| Detect my zone border: next cell east is off-grid or in a zone I may not enter | `_at_east_border()`                                          |
| Random walk that prefers unvisited cells                                       | `_least_visited()`                                           |
| Walk towards a remembered waste                                                | `_toward()` (Manhattan distance)                             |
| Rule list                                                                      | `deliberate()`                                               |
| Per-type configuration                                                         | `GreenAgent`, `YellowAgent`, `RedAgent` class attributes |
| Feasibility and effects of actions                                             | `RobotMission._apply()` and `do()` in [model.py](model.py)  |

Design points:

- `deliberate()` reads only its `knowledge` argument, never the model or the grid. Randomness comes from the RNG stored in the knowledge.
- Robots find the zone border from the zone they perceive in the neighbouring cell, not from a hard-coded column, and never from the radioactivity value.
- The robot proposes, the environment disposes: `do()` re-checks every action, because a robot's belief may be outdated (for example the waste it targeted was picked up by another robot).

### What `do()` accepts (preconditions)

| Action    | Feasible when                                                                                      | Effect                                                              |
| --------- | -------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| move      | the target cell exists and its zone is allowed for the robot type                                  | robot moves one cell                                                |
| pickup    | a waste of the robot's input colour is on the cell, it has room, and it is not carrying its output | waste leaves the grid, joins the load                               |
| transform | it carries exactly `need` input wastes (not red robots)                                          | load becomes 1 waste of the output colour                           |
| drop      | it carries something; on the disposal cell only red waste                                          | waste placed on the cell, or counted as stored on the disposal cell |
| wait      | always                                                                                             | nothing                                                             |

Percepts returned by `do()`: `{"pos", "cells": {pos: {"wastes", "robots", "zone", "disposal"}}, "result": "ok" or "failed"}`.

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
- **Deliver**: green and yellow robots walk east until the next cell is in a zone they may not enter, then drop. The red robot walks east to the last column, slides along it until it sees the disposal cell, and drops there.
- **Release**: a safety rule against deadlock. Without it, two robots each holding one waste can wait for each other forever (this happened with seed 4 in an earlier configuration).

---

## 5. Code structure

| File                    | Role                                                                                      |
| ----------------------- | ----------------------------------------------------------------------------------------- |
| `objects.py`          | Passive objects: `Radioactivity`, `WasteDisposalZone`, `Waste`                      |
| `actions.py`          | Action proposals: move, pickup, transform, drop, wait                                     |
| `agents.py`           | `GreenAgent`, `YellowAgent`, `RedAgent`; `update`, `deliberate`, `step_agent` |
| `model.py`            | `RobotMission`: grid, scheduling, data collection, `do(agent, action)`                |
| `communication.py`    | Step 2: `Message` envelope and `CommunicationLayer` (send, deliver at the end of the step) |
| `run.py`              | Headless runs: one seed, the 10 reference seeds with mean and std, or step 1 vs step 2    |
| `server.py`           | Solara visualisation                                                                      |
| `run.sh`, `run.bat` | One-command launchers                                                                     |
| `tests/`              | pytest tests                                                                              |
| `docs/`               | brief, architecture, hypotheses and metrics, decision / experiment / prompt logs          |

Visualisation legend: pale green, yellow and pink cells are z1, z2 and z3; coloured circles are robots; small squares are wastes; the black cross is the disposal cell.

---

## 6. Step 1 results (reference configuration, seeds 0-9)

| Metric                                                | Mean   | Std   | Min  | Max  |
| ----------------------------------------------------- | ------ | ----- | ---- | ---- |
| Runs completed (3/3 stored)                           | 10/10  |       |      |      |
| Steps to completion                                   | 382.9  | 161.7 | 149  | 682  |
| Failed actions                                        | 1.2    | 1.3   | 0    | 4    |
| Share of the run with a red waste waiting on the grid | 61.5 % |       | 17 % | 86 % |

- Per-seed values: [`results/step1_batch.csv`](results/step1_batch.csv). Chart of wastes stored over time for the 10 seeds (mean +/- 1 std): [`results/step1_batch.png`](results/step1_batch.png).
- Example run (seed 0, 254 steps): [`results/step1_wastes.png`](results/step1_wastes.png), green, yellow and red wastes on the grid and wastes stored, over time.
- Observation: with a single red robot, red wastes wait at the z2/z3 border for most of the run. The red robot is the likely bottleneck; this is hypothesis H2 in [`docs/hypotheses_and_metrics.md`](docs/hypotheses_and_metrics.md).
- Tests: 16 pytest tests pass (reference configuration, zone-only percepts, zone limits, transform and pickup rules, seeds 0-9 complete).

## 6b. Step 2 so far: hand-over announcements (seeds 0-9)

When a green or yellow robot drops its output waste at its border, it sends one message to every robot of the next type: `WASTE_AVAILABLE {color, pos}`. The layer delivers it at the end of the step; the receiver reads it at its next turn and adds the position to its known wastes. Its own percepts override the message. With `communication=False` the run is exactly step 1.

| Metric (same seeds 0-9)                    | Step 1        | Step 2a       |
| ------------------------------------------ | ------------- | ------------- |
| Runs completed                             | 10/10         | 10/10         |
| Steps to completion, mean +/- std          | 382.9 +/- 161.7 | 218.5 +/- 99.1 |
| Seeds faster than step 1                   |               | 9/10 (seed 3 slower) |
| Red waste waiting on the grid              | 61.5 %        | 21.1 %        |
| Failed actions, mean                       | 1.2           | 1.9           |
| Messages per run                           | 0             | 9             |

- Chart (one grey line per seed, black = mean +/- 1 std): [`results/step2_vs_step1.png`](results/step2_vs_step1.png); per seed: [`results/step2_vs_step1.csv`](results/step2_vs_step1.csv).
- Reading: telling the next robot where the hand-over waste is removes most of the waiting at the borders, which supports H3 and is consistent with H2 (the waiting, more than the red robot itself, was the cost).
- Cost: the message goes to both yellow robots, so both walk to the same waste and one pickup fails. That is why failed actions go up, and why claims are the next task (H4).
- Tests: 31 pytest tests pass (16 for step 1, 15 for step 2).

Logs: [`docs/experiment_log.md`](docs/experiment_log.md), [`docs/decision_log.md`](docs/decision_log.md), [`docs/prompt_log.md`](docs/prompt_log.md).

## 7. Known limitations

- Step 2 only announces hand-overs. The 12 initial green wastes are still found by walking next to them, and the same cell may be visited by several robots.
- Two robots can target the same waste; the loser's pickup fails. Hand-over announcements make this more frequent until claims are added.
- Messages are always delivered, one step later (no loss or delay yet; that is step 3).
- With `n_waste` not a multiple of 4, the leftovers cannot be completed, and the robots do not notice it yet (brief 1.5 asks agents to notice it in that variant).
- The release rule values (30 and 40 steps) are not tuned.
- The visualisation prints Mesa deprecation warnings (`make_space_component`, dict portrayals); it works.

## 8. Plan

1. **Step 2 - communication**: done: message layer (sender, receiver, type, content, timestamp) and hand-over announcements. Next: claims to stop two robots chasing the same waste, waste-discovery messages, the hand-over waiting-time metric and a message-frequency study ([`docs/team_tasks.md`](docs/team_tasks.md)).
2. **Step 3 - uncertainty**: noisy perception (mandatory) plus unreliable communication, both scaled by the local radioactivity; a Bayesian belief over {empty, green, yellow, red} per cell with the brief's sensor model and decay towards the prior; an expected-utility decision rule, a tunable re-observe action, a conflict-resolution rule; accuracy and calibration measured.
3. **Step 4 - supervisor**: `MockSupervisor`, `SymbolicSupervisor` (sector rule of the brief) and `LLMSupervisor`, with schema validation, feasibility checks, fallback, directive lifetime and caching. The professor has said the LLM part may not be realistic and invited our own proposal; the group still has to decide whether to keep it as specified or propose an alternative.
4. All experiments on the reference configuration, seeds 0-9, mean and dispersion.