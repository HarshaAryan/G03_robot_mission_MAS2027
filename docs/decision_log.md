# Group decision log

| Date | Decision | Options | Why |
|------|----------|---------|-----|
| 2026-12-07 | Mesa 3 + Solara | Mesa, custom code | Matches the course material |
| 2026-12-07 | Agents detect zone borders from percepts, not from grid constants | Hard-code border column | Keeps `deliberate` free of ground truth |
| 2026-12-07 | Release rule for lone partial loads | Let robots take wastes from each other | Simplest fix that keeps the action set unchanged |
| 2026-12-08 | Model defaults = reference configuration of the revised brief (24x8, 2/2/1 robots, disposal at (23, 4), 2000 steps, seeds 0-9) | Keep 15x10 and 3/3/3 | Brief 1.5: every reported figure must use it |
| 2026-12-08 | Percepts give the zone (1-3), not the radioactivity value | Keep the value until step 3 | Brief 1.2 and 3.1; agents must not read their own noise level |
| 2026-12-08 | Hypotheses and metrics fixed in `hypotheses_and_metrics.md` | Decide per step | Asked for by 8 December |
| open | Keep the LLM supervisor as specified, or propose an alternative | | The professor invited our own proposal |

# Task board

| Owner | Task | Status | Evidence |
|-------|------|--------|----------|
| G03 | Step 1 implementation | done | tests/, results/ |
| G03 | Step 1 on the reference configuration | done | results/step1_batch.csv |
| G03 | Hand-over waiting-time metric | todo | |
| G03 | Steps 2-4 | todo | |
