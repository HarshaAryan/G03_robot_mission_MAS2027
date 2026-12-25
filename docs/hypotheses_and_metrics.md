# Hypotheses and metrics

Group G03. All experiments use the reference configuration of the brief (section 1.5): 24 x 8 grid, 2 green / 2 yellow / 1 red robots, 12 green wastes, disposal cell fixed at `(23, 4)`, 2000 steps maximum, seeds 0 to 9. Every result is reported as mean and standard deviation over the 10 seeds, never as a single run. Any variant is reported on top of the reference runs, not instead of them.

## Research question

Can heterogeneous robots that each see only their neighbourhood clean the environment without a central controller, and which additions (communication, beliefs under uncertainty, a strategic supervisor) actually make the collective faster or more robust, at what cost?

## Hypotheses

| Id | Step | Hypothesis | How we test it | Status |
|----|------|------------|----------------|--------|
| H1 | 1 | Decentralised robots with only local percepts and no communication complete the mission in every run. | Step 1 agents, seeds 0-9. | Supported: 10/10 complete, 382.9 +/- 161.7 steps |
| H2 | 1-2 | The single red robot is the bottleneck: red wastes wait at the z2/z3 border for a large part of the run. | Share of steps with a red waste on the grid; hand-over waiting time per colour. | Observed in Step 1: 61.5 % of the run on average; hand-over waiting time still to be measured |
| H3 | 2 | Announcing discovered wastes and hand-over drops reduces the steps to completion compared with Step 1 on the same seeds. | Step 1 vs Step 2 agents, seeds 0-9, same configuration. | Supported for hand-over announcements only: 382.9 -> 218.5 steps, 9/10 seeds faster (seed 3 slower). Discovery messages still to add |
| H4 | 2 | Claims ("I take this waste") reduce failed actions to close to zero. | Failed actions, Step 1 vs Step 2. | To test. Without claims, announcements raise failed actions (1.2 -> 1.9) because two yellow robots chase the same waste |
| H5 | 3 | Steps to completion grow with the perception noise, and belief-based agents degrade more slowly than Step 2 agents that take every percept and message at face value; the gap grows with the noise. | Four noise levels, both agent types in the same noisy environment, seeds 0-9. | To test |
| H6 | 3 | Because the agents assume the middle of their zone's radioactivity range, their beliefs are miscalibrated, most in z3. | Accuracy and calibration (ECE) per zone, at step 100 and at the end of the run. | To test |
| H7 | 4 | A symbolic supervisor (sector rule of the brief) improves on no supervisor; any gain comes from having a strategic layer, not from the LLM. | No supervisor vs symbolic vs LLM, seeds 0-9. | To test; the LLM part is still under discussion with the professor |

## Metrics

| Metric | Definition | Used for | Available now |
|--------|------------|----------|---------------|
| Completion | run ends with 3/3 red wastes stored before 2000 steps | H1 and all | yes |
| Steps to completion | `model.steps` at the end of the run | H1, H3, H5, H7 | yes |
| Failed actions | actions rejected by `Model.do()` | H4, H5 | yes |
| Wastes per colour over time | green, yellow, red on the grid, carried, stored | all charts | yes |
| Red waiting share | share of steps with at least one red waste on the grid | H2 | yes (computed from the collected data) |
| Hand-over waiting time | steps between a drop at a border and the pick-up by the next robot type | H2, H3 | to add |
| Messages exchanged | number of messages sent, by type (`model.comm.sent`, "Messages" column) | H3, H5, H7 | yes (step 2) |
| Wasted actions | moves towards a waste that is no longer there, re-observations | H5 | step 3 |
| Belief accuracy | share of observed cells whose most likely content is the true one, over time | H5, H6 | step 3 |
| Calibration | reliability diagram, 10 equal bins over [0, 1], cells observed at least once, at step 100 and at the end; summarised by the expected calibration error | H6 | step 3 |
| Supervisor metrics | rejected-directive rate, LLM calls, tokens, latency, share of actions taken under an expired directive | H7 | step 4 |

## Protocol

- One script run per configuration: `python run.py --batch` runs seeds 0-9 and writes one CSV line per seed and a mean +/- std chart.
- One parameter changed at a time; everything else stays at the reference values.
- Fixed seeds make every run reproducible.
- Results and decisions are written to `experiment_log.md` and `decision_log.md`.
