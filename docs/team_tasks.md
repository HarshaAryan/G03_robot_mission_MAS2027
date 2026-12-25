# Open tasks (step 2 onwards)

Each task is small enough for one person and touches few files. Put your name in the task board of [`decision_log.md`](decision_log.md) when you take one, work on your own branch, and merge to `main` when the tests pass (`python -m pytest`). Before starting: `git pull origin main`.

What already exists (step 2a):

- `communication.py`: `Message` (msg_id, sender, receiver, msg_type, content, timestamp) and `CommunicationLayer` with `send(...)` and `deliver(robots)`. A receiver is `"role:<label>"` (every robot of a type) or `"id:<unique_id>"` (one robot).
- `agents.py`: `compose_messages(knowledge, action, result)` decides what a robot sends after acting; `update()` reads `knowledge["inbox"]`. Only one type so far: `WASTE_AVAILABLE`.
- `RobotMission(communication=True)` turns it on; `python run.py --compare` gives step 1 vs step 2 on seeds 0-9.

Rule for every task: `deliberate()` reads only `knowledge`, and `communication=False` must still give the step 1 numbers (`tests/test_step2.py::test_communication_off_is_step1`).

## Task A - claims: one robot per waste (H4)

Problem: a hand-over message goes to both yellow robots; both walk to the same waste and one pickup fails (failed actions 1.2 -> 1.9).

- Add a `CLAIM {pos}` message type in `communication.py`.
- When a robot chooses a goal from `known_wastes`, it sends a claim to the robots of its own type. A robot that receives a claim for a position drops it from its goals. Ties (two claims in the same step): smallest distance wins, then smallest `unique_id`.
- Where: `deliberate()` (the "approach remembered waste" rule) and `update()` in `agents.py`.
- Done when: failed actions drop on seeds 0-9 (`python run.py --compare`), and a test shows two robots never chase the same claimed waste.

## Task B - waste-discovery messages (H3, second half)

Problem: only hand-overs are announced; the 12 green wastes are still found by walking.

- A robot that sees a waste it cannot use (or one it will not take now) sends `WASTE_AVAILABLE` to the robots that can. Avoid repeating the same report every step (remember what was already sent).
- Where: `compose_messages()` in `agents.py`. It already receives the knowledge with the latest percepts.
- Done when: a comparison "hand-overs only" vs "hand-overs + discoveries" on seeds 0-9, with the number of messages, is in `experiment_log.md`.

## Task C - hand-over waiting-time metric (H2)

- For each waste dropped at a border, record the step of the drop and the step it is picked up again; report the mean waiting time per colour.
- Where: `Model._apply()` in `model.py` (drop and pickup are handled there) and a new reporter in the `DataCollector`; add the column to `batch()` in `run.py`.
- Done when: the waiting time per colour appears in `results/step1_batch.csv` and `results/step2_batch.csv`, and H2 in `hypotheses_and_metrics.md` is updated with it.

## Task D - step 2 analysis

- Explain why seed 3 is slower with messages (305 -> 383 steps) and why seed 5 has more red waiting time with messages (16.7 % -> 49.1 %). Use a single run (`python run.py --seed 3 --communication`) and the visualisation.
- Message-frequency study (slide 15 of the launch deck): vary how often robots report (for example a status message every k steps, k in {1, 5, 10, 20, never}) and plot steps and messages against k.
- Done when: the findings and charts are in `experiment_log.md` and section 6b of the README.

## Later

- Step 3 (uncertainty): noisy perception and message loss and delay. Loss and delay go in `CommunicationLayer.deliver()`, so the robots do not change.
- Step 4 (supervisor): Mock, Symbolic and LLM supervisors; the group still has to decide about the LLM part.
