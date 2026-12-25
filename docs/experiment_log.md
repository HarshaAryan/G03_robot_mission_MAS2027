# Experiment log

## Stage 1 - agents without communication
- Question: can a simple local policy complete the waste chain?
- Hypothesis: yes, but slowly, because robots only discover wastes by walking next to them.
- First setup (before the revised brief): 15x10 grid, 3 robots per type, 12 green wastes, 1000 max steps, seeds 0-29.
- Result: all 30 runs complete, mean 233 steps, mean 1.6 failed actions.
- Bug found: seed 4 deadlocked at 2/3 stored, two robots each held one waste and never met. Fix: release rule (drop a lone partial load after 30 idle steps, ignore wastes for 40 steps). After the fix, 30/30 complete.
- Decision: keep; the 30 and 40 step values are untuned.

## Stage 1b - reference configuration of the revised brief (2026-12-08)
- Setup: 24x8 grid, 2 green / 2 yellow / 1 red robots, 12 green wastes, disposal cell fixed at (23, 4), 2000 max steps, seeds 0-9. Robots now perceive the zone (1-3) instead of the radioactivity value.
- Command: `python run.py --batch`.
- Result: 10/10 complete; steps 382.9 +/- 161.7 (min 149, max 682); failed actions 1.2 +/- 1.3 (min 0, max 4).
- Observation: a red waste lies on the grid for 61.5 % of the run on average (17 % to 86 %), so the single red robot looks like the bottleneck (hypothesis H2).
- Files: `results/step1_batch.csv`, `results/step1_batch.png`, `results/step1_wastes.png` (seed 0).

## Stage 2a - communication layer + hand-over announcements (2026-12-25)
- Question: does telling the next robot type where a hand-over waste was dropped shorten the mission (H3)?
- What changed: `communication.py` (message envelope, one-step delivery); green and yellow robots send one `WASTE_AVAILABLE` message to every robot of the next type when they drop their output at their border. Receivers add the position to `known_wastes`; their own percepts override it. Nothing else changes: `communication=False` gives exactly the Stage 1b numbers (checked seed by seed).
- Command: `python run.py --compare` (same seeds 0-9 with and without messages).
- Result (step 1 -> step 2): 10/10 complete in both; steps 382.9 +/- 161.7 -> 218.5 +/- 99.1 (-43 %); red waiting share 61.5 % -> 21.1 %; failed actions 1.2 -> 1.9; 9 messages per run (6 to yellow robots, 3 to the red robot).
- Observations:
  - 9 seeds out of 10 are faster. Seed 3 is slower (305 -> 383 steps): to explain.
  - Failed actions go up: one message reaches both yellow robots, so both walk to the same waste and the loser's pickup fails. This is the duplicate-work problem that claims should fix (H4).
  - Seed 5 has a higher red waiting share with messages (16.7 % -> 49.1 %) even though it finishes sooner: to explain.
- Files: `results/step2_vs_step1.csv`, `results/step2_vs_step1.png`, `results/step2_batch.csv`, `results/step2_batch.png`, `results/step2_wastes.png` (seed 0).
- Next (open tasks, see `docs/team_tasks.md`): claims, waste-discovery messages, hand-over waiting-time metric, message-frequency experiment.

## Stage 2b - claims and discoveries (TODO)
## Stage 3 - uncertainty (TODO)
## Stage 4 - supervisor (TODO)
