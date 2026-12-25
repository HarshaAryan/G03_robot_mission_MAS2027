# Group decision log

| Date | Decision | Options | Why |
|------|----------|---------|-----|
| 2026-12-07 | Mesa 3 + Solara | Mesa, custom code | Matches the course material |
| 2026-12-07 | Agents detect zone borders from percepts, not from grid constants | Hard-code border column | Keeps `deliberate` free of ground truth |
| 2026-12-07 | Release rule for lone partial loads | Let robots take wastes from each other | Simplest fix that keeps the action set unchanged |
| 2026-12-08 | Model defaults = reference configuration of the revised brief (24x8, 2/2/1 robots, disposal at (23, 4), 2000 steps, seeds 0-9) | Keep 15x10 and 3/3/3 | Brief 1.5: every reported figure must use it |
| 2026-12-08 | Percepts give the zone (1-3), not the radioactivity value | Keep the value until step 3 | Brief 1.2 and 3.1; agents must not read their own noise level |
| 2026-12-08 | Hypotheses and metrics fixed in `hypotheses_and_metrics.md` | Decide per step | Asked for by 8 December |
| 2026-12-25 | Messages go through a communication layer and are delivered at the end of the step, read at the robot's next turn | Robots write directly into each other's knowledge | Keeps `deliberate` reading only its own knowledge; loss and delay (step 3) can be added in one place |
| 2026-12-25 | First message type: hand-over announcement, sent to every robot of the next type | Send to the nearest robot only; announce every discovery | Smallest change that tests H3; addressing one robot needs claims, left as the next task |
| 2026-12-25 | Own percepts override received messages | Trust the last message | A message can be out of date; what the robot sees now is certain (in step 2) |
| 2026-12-25 | `communication=False` keeps the exact step 1 behaviour | Separate step 2 agent classes | Same seeds give a paired comparison; checked seed by seed |
| open | Keep the LLM supervisor as specified, or propose an alternative | | The professor invited our own proposal |

# Task board

| Owner | Task | Status | Evidence |
|-------|------|--------|----------|
| G03 | Step 1 implementation | done | tests/, results/ |
| G03 | Step 1 on the reference configuration | done | results/step1_batch.csv |
| Hiba | Step 2a: communication layer, hand-over announcements, step 1 vs step 2 comparison | done | communication.py, tests/test_step2.py, results/step2_vs_step1.csv |
| | Step 2b: claims (one robot per waste) | todo | see docs/team_tasks.md |
| | Step 2c: waste-discovery messages | todo | see docs/team_tasks.md |
| | Hand-over waiting-time metric | todo | see docs/team_tasks.md |
| | Step 2 experiments: explain seed 3, message-frequency study | todo | see docs/team_tasks.md |
| | Steps 3-4 | todo | |
