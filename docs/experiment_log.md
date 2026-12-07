# Experiment log

## Stage 1 - agents without communication
- Question: can a simple local policy complete the waste chain?
- Hypothesis: yes, but slowly, because robots only discover wastes by walking next to them.
- Setup: 15x10 grid, 3 robots per type, 12 green wastes, 1000 max steps, seeds 0-29.
- Result: all 30 runs complete, mean 233 steps, mean 1.6 failed actions.
- Bug found: seed 4 deadlocked at 2/3 stored, two robots each held one waste and never met. Fix: release rule (drop a lone partial load after 30 idle steps, ignore wastes for 40 steps). After the fix, 30/30 complete.
- Decision: keep; the 30 and 40 step values are untuned.

## Stage 2 - communication (TODO)
## Stage 3 - uncertainty (TODO)
## Stage 4 - LLM supervisor (TODO)
