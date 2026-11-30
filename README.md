# G03 - Robot Mission MAS 2027

Multi-Agent Systems project, 3rd year / M2 Artificial Intelligence, CentraleSupelec, 2026-2027.
Self-organisation of robots in a hostile environment.

Brief and launch slides: [`docs/brief/robot_mission_2026_2027.pdf`](docs/brief/robot_mission_2026_2027.pdf), [`docs/brief/Multi_Agent_Systems_Project_Launch_2026_2027.pptx`](docs/brief/Multi_Agent_Systems_Project_Launch_2026_2027.pptx).

Status: scaffold only. Sections marked TODO are filled in as each stage is completed.

---

## A. Understand the system

### 1. Context and objective
A fleet of robots must collect hazardous waste, transform it and carry it to a secure disposal cell. The grid is split west to east into three zones of increasing radioactivity:

| Zone | Radioactivity | Content |
|------|---------------|---------|
| z1 | low, 0 - 0.33 | random number of initial green wastes |
| z2 | medium, 0.33 - 0.66 | transit |
| z3 | high, 0.66 - 1 | waste disposal cell (easternmost column, random row) |

Waste chain: 2 green -> 1 yellow -> (2 yellow) -> 1 red -> disposal. Each robot can carry its output only up to its own eastern border, so the mission needs hand-overs between robot types.

### 2. Model assumptions and simplifications
TODO: grid size, wrap-around, one-robot-per-cell policy, number of robots per type, initial waste count, how the disposal cell is chosen.

### 3. Architecture

| File | Role |
|------|------|
| `objects.py` | Behaviourless agents: `Radioactivity` (zone, level), `WasteDisposalZone`, `Waste` (green/yellow/red) |
| `agents.py` | `GreenAgent`, `YellowAgent`, `RedAgent` with the percepts -> deliberate -> do loop |
| `model.py` | `RobotMission` model: grid, scheduling, data collection, and `do(agent, action)` |
| `supervisors.py` | Step 4: `Supervisor` interface, `MockSupervisor`, `SymbolicSupervisor`, `LLMSupervisor` |
| `run.py` | Launches a simulation |
| `server.py` | Visualisation |
| `docs/` | Experiment log, prompt log, decision log, brief |

```mermaid
flowchart LR
    A[Robot agent<br/>knowledge] -- action --> M[Model.do<br/>checks feasibility]
    M -- percepts of adjacent tiles --> A
    A -- reports --> S[Supervisor<br/>step 4]
    S -- directive (bias only) --> A
```

### 4. Agent roles and the perceive-deliberate-act cycle

| Robot | Zones | Task |
|-------|-------|------|
| Green | z1 | pick up 2 green, transform into 1 yellow, carry it east |
| Yellow | z1, z2 | pick up 2 yellow, transform into 1 red, carry it east |
| Red | z1, z2, z3 | pick up 1 red, carry it to the disposal zone and put it away |

```python
def step_agent(self):
    update(self.knowledge, percepts)
    action = deliberate(self.knowledge)
    percepts = self.model.do(self, action)
```

Rules:
- `self.knowledge` holds the agent's beliefs (at minimum, percepts and past actions).
- `deliberate()` may read only its argument, never any outside variable.
- The agent never mutates the world; it only submits an action, and the environment applies the consequences.

### 5. Environment, actions, constraints
Actions: move to an adjacent tile, pick up, transform, put down (and later: communicate, re-observe). `Model.do` verifies feasibility, because an agent may believe an action is feasible and be mistaken, then applies it and returns percepts as a dictionary `{pos: {tile contents}}`.

---

## B. Install and run

### 6. Prerequisites
Python 3.10+ (TODO: confirm tested version), packages in `requirements.txt`.

### 7. Installation
```bash
git clone https://github.com/HarshaAryan/G03_robot__mission_MAS2027.git
cd G03_robot__mission_MAS2027
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 8. Launch the simulation and visualisation
```bash
python run.py        # headless run
python server.py     # visualisation (TODO: exact command once implemented)
```

### 9. Tests and experiments
```bash
pytest               # unit tests (TODO)
python experiments.py --stage 1 --runs 10   # TODO
```

### 10. Example and troubleshooting
TODO: example command, expected output, common issues.

LLM supervisor: set the key in your environment (for example `export LLM_API_KEY=...`); never commit it. Without a key, everything runs end to end with `MockSupervisor`.

---

## C. Understand the investigation

### 11. Stages and hypotheses

| Stage | Topic | Research question | Hypothesis |
|-------|-------|-------------------|------------|
| 1 | Emergence, no communication | How can local decisions yield collective performance? | TODO: a simple local policy is enough to complete the chain, at some efficiency cost |
| 2 | Cooperation, communication | Does communication really improve coordination? | TODO: it helps up to a threshold, beyond which message overhead dominates |
| 3 | Robustness, uncertainty | How does the system degrade and adapt? | TODO: belief-based agents degrade more gracefully than step-2 agents |
| 4 | Supervision, LLM | Does the LLM provide measurable value? | TODO |

Step 1 also requires: model design, a deliberate function using a knowledge base, a chart (e.g. wastes over time) and a visualisation.

Step 3 requires at least two of four uncertainty sources, all controlled by constructor parameters:
- (a) noisy perception, probability increasing with radioactivity
- (b) unreliable actions
- (c) unreliable communication, with loss `p_loss` and/or delay
- (d) permanent agent failures, with hazard rising with radioactivity

Plus: beliefs instead of a certainty map (Bayesian filtering or belief functions, to be justified), an explicit utility-based decision rule, information-gathering actions, and a conflict-resolution policy. `deliberate()` must never see the ground truth.

Step 4 adds a supervisor invoked every N >= 20 steps or on trigger events. It sees only a digest of agent reports and emits a structured directive that biases, never commands, the agents:

```json
{
  "assignments": [{"agent_id": "green_3", "role": "collector",
                   "sector": [[0, 0], [4, 9]], "priority": "green_waste"}],
  "global": {"risk_threshold": 0.3, "report_frequency": 5},
  "justification": "<2-3 sentences referring to the digest>"
}
```

Guardrails: schema validation, feasibility and safety invariants (for example a green robot is never sent into z2), fallback to the previous valid directive or the symbolic baseline, and no blocking of the simulation. Caching keyed by a hash of the digest, call and token counting.

### 12. Parameters and comparison conditions
- Step 3: vary one noise parameter at a time; compare step-2 agents against uncertainty-aware agents on the same chart.
- Step 4: three conditions (no supervisor, `SymbolicSupervisor`, `LLMSupervisor`; `MockSupervisor` for offline and reproducible debugging); cadence N in {10, 25, 50, infinity}; step-3 noise turned up.

### 13. Metrics, runs and seeds
- Steps to completion, wastes stored, failed or wasted actions, messages exchanged, belief calibration, rejected-directive rate, LLM calls and approximate token cost.
- At least 10 runs per configuration with fixed seeds (TODO: seed list); report mean and dispersion, never a single run.
- With the LLM enabled, also report dispersion across two runs with the same seed.

### 14. Results
TODO: charts (labelled axes and units), tables, interpretation. Store plots in `results/` and traces in `traces/`.

### 15. What worked, failed, surprised
TODO.

---

## D. Understand the team's work

### 16. Decisions
See [`docs/decision_log.md`](docs/decision_log.md).

### 17. Task allocation
Group G03 (TODO: names and contributions). See the task board in [`docs/decision_log.md`](docs/decision_log.md).

### 18. AI tools used and verification
See [`docs/prompt_log.md`](docs/prompt_log.md). AI outputs are verified by running the code, adding tests and checking feasibility constraints; the group remains responsible for scientific choices.

### 19. Limitations and future work
TODO.

### 20. Learning outcomes
TODO.

Experiment log: [`docs/experiment_log.md`](docs/experiment_log.md).

---

## Deliverables checklist
- [ ] Clean repo, no temporary files or duplicates, `requirements.txt`, `.gitignore`
- [ ] No API keys, passwords or personal data
- [ ] Complete README (this file)
- [ ] Reproducible experiments, fixed seeds, plots with means and dispersion
- [ ] Traces for representative runs, comparisons against the required baselines
- [ ] Step 3 note (1-2 pages): uncertainty model, belief representation, decision rule, conflict resolution, charts
- [ ] Step 4: three supervisors, traces per condition, charts, audit of three directives (faithful / plausible but unverifiable / contradicted), 2-3 page answers
- [ ] Final project report in the repository

## Assessment weights
Multi-agent modelling 25%, understanding interactions 20%, experiments and analysis 25%, uncertainty and LLM evaluation 20%, implementation 10%.
