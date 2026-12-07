# Multi-Agent Robotic Mission --- Architecture & Implementation Brief

**Purpose:** This document is the project handoff for Claude Code. Read
it before modifying the repository. It explains the project objective,
confirmed constraints, proposed architecture, agent behaviour,
communication, coordination, supervision experiments, evaluation plan,
and implementation priorities.

**Important:** This document combines (A) requirements explicitly stated
in the professor's emails and project discussions, with (B) proposed
engineering choices. These are labelled separately. Do not silently turn
a proposal into a fixed requirement. Where the original project brief
contains details not reproduced here, inspect the repository and the
official brief before implementation.

------------------------------------------------------------------------

## 1. Project in one paragraph

Build a multi-robot system in which **heterogeneous, autonomous robot
agents** cooperate to complete a shared waste-processing mission in a
constrained and potentially hostile environment. Each robot has its own
capabilities, local observations, internal knowledge/beliefs,
deliberation mechanism, and action policy. Robots do not automatically
have access to the complete world state. They exchange structured
messages, coordinate tasks, and act under resource, task-dependency,
movement, and environmental constraints. The simulator maintains the
authoritative physical world, validates proposed actions, executes valid
actions, and returns feedback. The project should first work without a
supervisor; then compare no supervisor, a symbolic supervisor, and an
LLM-based supervisor to evaluate whether supervision actually improves
performance.

**Core research framing:** multi-agent planning and coordination under
constraints and partial observability --- not simply a sequence of LLM
calls and not an LLM-controlled robot swarm.

## 2. Source-derived requirements and constraints

The following points are directly supported by the professor's emails
shared in the conversation.

### 2.1 Problem characteristics

The system must be designed with the following characteristics in mind:

-   **Partial observability:** each robot has only partial knowledge of
    the global situation.
-   **Heterogeneous capabilities and distributed resources:** robots
    have different capabilities; resources are distributed across
    robots.
-   **Action interdependence:** a robot's action may depend on actions
    performed by other robots.
-   **Task dependencies:** some operations must be completed before
    others can start.
-   **Unreliable communication:** communication may be delayed, lost,
    incomplete, or otherwise unreliable.
-   **Dynamic environment:** the environment may change while robots are
    making decisions.
-   **Global objective / local information:** autonomous entities must
    collectively achieve a global objective while acting with local
    information and limited resources.

### 2.2 Planning concepts

Model the mission using classical planning concepts:

-   **Initial state:** initial robot positions, available resources,
    waste distribution, and environmental conditions.
-   **Actions:** collecting, transforming, transporting, communicating,
    and other operations supported by the project brief.
-   **Preconditions:** conditions that must hold before an action can be
    performed.
-   **Effects:** changes caused by an executed action.
-   **Goal:** desired final configuration, such as collecting and
    storing all accessible waste, subject to the exact project brief.

A locally reasonable action may be globally inefficient or may prevent
mission completion. The system therefore needs to address:

1.  Task planning --- what must be done and in what order?
2.  Task allocation --- which robot should perform each task?
3.  Resource management --- are required robots/resources available?
4.  Path planning --- how should robots move?
5.  Coordination --- how do robots avoid conflicts and cooperate?
6.  Decision-making under uncertainty --- how do robots act on
    incomplete or possibly incorrect information?

### 2.3 Required architectural separation

The professor explicitly proposes these elements:

1.  **Environment and simulator**
    -   Maintains the authoritative world state.
    -   Includes robot positions, waste locations and quantities,
        available resources, and environmental constraints.
    -   Applies the consequences of executed actions.
2.  **Autonomous robot agents**
    -   Each robot maintains its own local knowledge.
    -   Each robot decides using what it perceives and what it receives
        from other robots.
    -   Each robot should not automatically access the simulator's
        complete state.
    -   Internally, a robot can be structured around perception,
        knowledge/belief, deliberation, and action proposal.
3.  **Communication layer**
    -   Explicit communication mechanism between robots.
    -   Messages should include sender, receiver, message type, content,
        timestamp, and confidence/reliability information where
        relevant.
    -   It should be possible to simulate delay, loss, duplication, and
        incomplete information.
4.  **Action validation and execution**
    -   A robot's decision and physical execution are separate.
    -   A robot proposes an action.
    -   The simulator checks whether it is physically feasible and
        consistent with environment rules.
    -   If valid, the simulator executes it and updates the world.
    -   The agent may have made a reasonable proposal based on local
        knowledge that is no longer feasible when it reaches the
        simulator.
5.  **Optional high-level supervisor**
    -   It is an optional/experimental component in the architecture
        proposal.
    -   It must not have unrestricted access to the simulator's
        authoritative state.
    -   Its decisions must be based on information explicitly provided
        to it.

### 2.4 Supervisor comparison expected by the professor

The professor's second email says the project should compare:

-   A system **without supervision**.
-   A system with a **symbolic supervisor**.
-   A system with an **LLM supervisor**.

The goal is to assess the benefits and costs of each approach. The
important question is not merely whether an LLM can be added, but
whether it improves the system.

Treat this comparison as an expected project deliverable unless the
professor explicitly approves a change in scope.

### 2.5 Course and delivery expectations

According to the professor's email:

-   No formal written submission was expected at that point.
-   Progress is monitored during sessions.
-   The professor needs access to the GitHub repository.
-   The deadline communicated for the minimum functional version and
    architecture/design/hypotheses/metrics was extended from **7
    December to 8 December**.
-   By that date, the minimum expectation was a functional interface,
    robot, and environment satisfying the project brief's constraints,
    plus a clear architecture, hypotheses, and evaluation metrics.
-   The professor pointed students to course resources on classical MAS
    (Money Model), visualization, data/batch execution, and a revised
    ReAct practical session.

The current date/deadline should be checked against any newer course
communication before relying on it.

------------------------------------------------------------------------

## 3. What this project is not

Avoid these architectural mistakes:

-   Do not make LangGraph, an LLM framework, or a workflow engine the
    foundation of the robot system.
-   Do not create a central controller that makes every low-level
    decision for every robot in the primary decentralized configuration.
-   Do not give each robot unrestricted access to the simulator's
    complete world state.
-   Do not equate message transport with coordination. A communication
    bus moves messages; it does not decide which robot should do what.
-   Do not equate a workflow graph with a planning algorithm. A workflow
    describes execution flow; a planner selects actions to reach goals
    under constraints.
-   Do not let a supervisor bypass robot autonomy or directly mutate the
    authoritative world state.
-   Do not treat an action proposal as an executed action. Only the
    simulator can validate and apply physical effects.
-   Do not assume an LLM is required inside every robot. The base robot
    system can use deterministic policies and classical
    planning/coordination methods.

LangGraph may be useful for a supervisory workflow if justified, but it
does not automatically provide task allocation, path planning,
distributed coordination, conflict resolution, partial-observability
modelling, or shared-resource management.

------------------------------------------------------------------------

## 4. Proposed high-level architecture

This is the recommended design direction, not a claim that every
mechanism is mandated by the professor.

``` mermaid
flowchart TB
    ENV["Environment / Simulator<br/>Authoritative world state"]
    VALID["Action validation and execution"]
    MON["Read-only monitoring / visualization"]

    subgraph FLEET["Autonomous heterogeneous robot agents"]
      R1["Robot Agent A<br/>Perception • Beliefs • Deliberation • Action proposal"]
      R2["Robot Agent B<br/>Perception • Beliefs • Deliberation • Action proposal"]
      R3["Robot Agent C<br/>Perception • Beliefs • Deliberation • Action proposal"]
    end

    NET["Communication layer<br/>Mailboxes • Message delivery • Delay/loss/duplication"]
    COORD["Distributed coordination protocol<br/>Task announcements • Negotiation • Allocation"]
    SUP["Optional supervisor<br/>None / Symbolic / LLM"]

    ENV -->|"local observations"| R1
    ENV -->|"local observations"| R2
    ENV -->|"local observations"| R3

    R1 <--> NET
    R2 <--> NET
    R3 <--> NET
    NET <--> COORD

    R1 -->|"proposed action"| VALID
    R2 -->|"proposed action"| VALID
    R3 -->|"proposed action"| VALID
    VALID --> ENV

    ENV --> MON
    R1 -. "bounded status summary" .-> SUP
    R2 -. "bounded status summary" .-> SUP
    R3 -. "bounded status summary" .-> SUP
    SUP -. "strategic recommendation" .-> NET
```

### Architectural principles

1.  **The simulator owns reality.** It is the authoritative source of
    physical state and action outcomes.
2.  **Each robot owns its local decision process.** Robots reason from
    local observations, their beliefs, and received messages.
3.  **Communication is explicit.** No hidden shared-memory shortcut
    should make every robot omniscient.
4.  **Coordination is a protocol/algorithm.** It should be independently
    testable and replaceable.
5.  **Action execution is centralized only in the physical simulator.**
    This is not a centralized intelligence or fleet controller; it is
    the environment enforcing the rules of the simulated world.
6.  **Monitoring is read-only.** A dashboard may display global state
    for humans and experiments but must not silently influence robot
    decisions.
7.  **Supervision is pluggable and bounded.** The same robot system
    should run with no supervisor, a symbolic supervisor, or an LLM
    supervisor.

------------------------------------------------------------------------

## 5. Internal architecture of one robot

Every robot should implement the same conceptual interface, while its
capabilities, resources, and policies may differ.

``` mermaid
flowchart TD
    OBS["Local observation from simulator"]
    IN["Incoming messages"]
    PER["Perception"]
    BEL["Local knowledge / belief state"]
    DEL["Deliberation / decision policy"]
    PROP["Action proposal"]
    VAL["Simulator validation"]
    EXEC["Action execution"]
    FB["Execution feedback / new observation"]

    OBS --> PER
    IN --> BEL
    PER --> BEL
    BEL --> DEL
    DEL --> PROP
    PROP --> VAL
    VAL -->|"accepted"| EXEC
    VAL -->|"rejected + reason"| FB
    EXEC --> FB
    FB --> PER
```

### 5.1 Perception

Receives only what the robot is allowed to observe, for example:

-   Nearby cells/locations.
-   Visible waste or objects.
-   Nearby obstacles or hazards.
-   Local resource information.
-   Nearby robots if the simulation allows detection.
-   Incoming messages (messages should be handled by the communication
    interface and incorporated into beliefs).

Do not pass the complete simulator state into this module unless the
official project brief explicitly requires full observability.

### 5.2 Local knowledge / belief state

Stores what this robot currently believes, not necessarily what is
globally true.

Potential information:

-   Own position and status.
-   Own inventory/capacity/resources.
-   Own capabilities.
-   Current task and task history.
-   Known waste locations and quantities.
-   Reported positions/statuses of other robots.
-   Known task dependencies.
-   Last-update timestamps and confidence/reliability.
-   Uncertainty or stale-information markers.

Distinguish:

-   **World state:** actual simulator state.
-   **Belief state:** what a particular robot currently believes.
-   **Memory/history:** previous observations, actions, failures, and
    outcomes.

A robot's belief may be wrong or stale. That is a feature to model and
evaluate, not something to silently repair by reading the global state.

### 5.3 Deliberation

Selects what the robot should do next using its own beliefs,
capabilities, goals, constraints, and current task commitments.

Candidate decisions include:

-   Continue current task.
-   Select a locally feasible task.
-   Announce a newly discovered task.
-   Bid on another robot's announced task.
-   Request help or a required resource.
-   Move toward a task or destination.
-   Wait because a precondition is not yet satisfied.
-   Replan after an action is rejected or information changes.

Start with deterministic, inspectable policies. Avoid introducing
machine learning or an LLM into every robot unless the project brief or
a later experiment specifically calls for it.

### 5.4 Action proposal

The robot should produce a structured proposal rather than directly
mutating the world.

Example shape (adapt to the existing codebase):

``` python
ActionProposal(
    robot_id="yellow_01",
    action_type="move",
    parameters={"destination": [5, 8]},
    task_id="task_012",
    based_on_observation_version=42
)
```

The exact fields must match the repository's existing action model where
one exists. The example is illustrative, not a requirement to create
this exact class.

### 5.5 Feedback

The simulator returns an explicit result:

-   Accepted/executed.
-   Rejected, with reason.
-   Partial completion, if supported.
-   Updated observation.
-   Resource/inventory changes.

The robot updates its beliefs and replans after feedback.

------------------------------------------------------------------------

## 6. Environment, action validation, and execution

The environment is the authoritative world model. It should own:

-   Grid/map and environmental conditions.
-   Actual robot positions.
-   Actual waste locations and quantities.
-   Actual resources and capacities.
-   Obstacles and physical constraints.
-   Action preconditions and effects.
-   Mission goal and termination conditions.

Suggested interaction contract:

1.  Simulator generates a local observation for a robot.
2.  Robot updates its local belief.
3.  Robot selects and proposes an action.
4.  Simulator validates the proposal against the current authoritative
    state.
5.  If valid, simulator applies action effects.
6.  If invalid, simulator rejects it and returns a reason.
7.  Robot receives feedback and updates its belief.

The simulator should not choose a better action on behalf of the robot.
It should validate and execute, not act as a hidden planner.

The simulator may reject an action that was reasonable under stale local
information. This is an important scenario for testing partial
observability and communication delay.

------------------------------------------------------------------------

## 7. Communication architecture

### 7.1 Recommended starting point: hybrid communication

Proposed design:

-   **Event-driven messages** for discoveries, task announcements, bids,
    task acceptance/rejection, completion, help requests, and failures.
-   **Periodic heartbeats/status updates** to help peers maintain a
    rough view of robot availability.
-   Each robot has an incoming mailbox/queue.
-   Messages are delivered by a transport component, not interpreted as
    commands by the transport component.
-   Communication conditions are configurable for experiments.

Do not broadcast the complete world state on every step.

### 7.2 Message envelope

Messages should use a consistent structured envelope. The professor
specifically mentions sender, receiver, type, content, timestamp, and
confidence/reliability where relevant.

Illustrative schema:

``` json
{
  "message_id": "msg_000123",
  "sender_id": "green_01",
  "receiver_id": "yellow_01",
  "message_type": "TASK_ANNOUNCEMENT",
  "timestamp": 120,
  "content": {
    "task_id": "task_012",
    "waste_type": "yellow",
    "location": [5, 8],
    "quantity": 1
  },
  "confidence": 0.9,
  "expires_at": 150
}
```

The exact waste types, fields, and time units must be taken from the
project code/brief. Do not invent unsupported domain rules.

### 7.3 Message types to consider

Use only the message types needed by the actual project:

-   `STATUS` / `HEARTBEAT`
-   `WASTE_DISCOVERED`
-   `TASK_ANNOUNCEMENT`
-   `BID`
-   `AWARD` / `TASK_ACCEPTED` / `TASK_REJECTED`
-   `TASK_COMPLETED`
-   `TASK_FAILED`
-   `HELP_REQUEST`
-   `RESOURCE_REQUEST`
-   `INFORMATION_UPDATE`

Messages should be idempotent where possible. Use unique message/task
IDs, timestamps or sequence numbers, expiry, and duplicate handling. A
robot should not execute the same task twice merely because a message
was delivered twice.

### 7.4 Communication failure model

Make the communication layer configurable so experiments can introduce:

-   Delivery delay.
-   Message loss.
-   Duplicate delivery.
-   Out-of-order delivery.
-   Stale information.
-   Partial/incomplete information.

Do not assume that a sent message was received. Where appropriate, use
acknowledgements, timeouts, retries, expiry, and task
leases/commitments. Avoid infinite retry loops.

### 7.5 Transport versus protocol

Keep these concepts separate:

-   **Transport:** deliver a message to a mailbox, possibly with
    delay/loss/duplication.
-   **Protocol:** define what a message means and what a robot should do
    after receiving it.
-   **Coordination algorithm:** determine how agents collectively select
    task assignments or resolve conflicts.

A simple in-process Python message broker is likely sufficient for the
simulation. Do not introduce Kafka, a network service, or distributed
deployment unless the existing project requirements justify it.

------------------------------------------------------------------------

## 8. Task planning, task dependencies, and allocation

These are related but distinct concerns.

### 8.1 Task planning

Represents what operations must occur and their dependencies.

A task can conceptually contain:

-   Task ID.
-   Operation/type.
-   Required capabilities.
-   Preconditions.
-   Required resources.
-   Location.
-   Effects/result.
-   Dependencies on earlier tasks.
-   Status.

Use the actual task model and operations defined in the project brief
and repository.

For example, if one operation produces material that another robot must
collect, the downstream task cannot be completed before the upstream
operation creates that material. The exact transformation rules must
come from the project specification; do not infer them from robot colour
alone.

### 8.2 Task allocation

Determines which eligible robot should perform a task.

**Recommended first baseline: decentralized auction / Contract Net-style
negotiation.**

Illustrative sequence:

1.  A robot discovers or creates a task.
2.  It announces the task to eligible peers.
3.  Interested robots calculate local bids from information they
    possess.
4.  Robots submit bids.
5.  The task initiator or a protocol-defined participant awards the task
    using a deterministic tie-break rule.
6.  The winner acknowledges and commits.
7.  Other participants record the outcome.
8.  The winner executes and reports completion/failure.

Important nuance: a task initiator may coordinate one auction
transaction without becoming a permanent central fleet controller. The
protocol must define who awards the task and how ties, timeouts, and
initiator failure are handled.

Potential bid-cost factors (only if relevant to the official rules):

-   Estimated travel distance/time.
-   Current workload.
-   Capacity/resource availability.
-   Capability compatibility.
-   Risk or environmental exposure.
-   Deadline/urgency.
-   Uncertainty of the information.

Illustrative objective:

\[ C\_{ij} = `\alpha `{=tex}D\_{ij} + `\beta `{=tex}W_i +
`\gamma `{=tex}R\_{ij} + `\delta `{=tex}U\_{ij} \]

where (C\_{ij}) is the estimated cost for robot (i) to execute task (j).
This is only a possible heuristic, not a source-mandated formula. Ensure
all factors are defined and scaled consistently before using it.

### 8.3 DCOP as an advanced research direction

The satellite-scheduling paper discussed in the project conversation is
relevant as a conceptual reference for distributed constraint
optimization and iterative pricing. It is not automatically the required
algorithm for this project.

Potential DCOP algorithms to investigate include DSA, MGM, and Max-Sum.
Before implementing one, define:

-   Variables and their owners.
-   Domains.
-   Constraints.
-   Objective/cost functions.
-   Which information is local to each agent.
-   Message exchange rules.
-   Termination/convergence criteria.
-   Behaviour under lost or delayed messages.

Do not claim a system is DCOP merely because robots exchange bids. A
distributed auction and a DCOP are different coordination mechanisms.

A sensible progression is: 1. Implement a working decentralized
baseline. 2. Add an auction protocol if appropriate. 3. Add a formal
DCOP algorithm only if the research scope and time allow. 4. Compare
algorithms under the same scenarios and metrics.

### 8.4 Path planning

Path planning is distinct from task allocation. The task allocator
decides which robot should perform a task; the robot's navigation
policy/planner decides how to reach it.

Use the existing movement/pathfinding implementation if available.
Preserve physical movement rules, obstacles, hazards, and collision
constraints from the project brief. Do not replace path planning with a
task auction.

------------------------------------------------------------------------

## 9. Optional supervisor: three experimental configurations

The robot architecture and coordination layer should be shared across
all three configurations. Only the supervisor mode should change.

### Configuration A --- No supervisor

-   Robots perceive, deliberate, communicate, allocate/negotiate, and
    act autonomously.
-   No high-level component provides strategic recommendations.
-   This is the decentralized baseline.

### Configuration B --- Symbolic supervisor

-   Receives a bounded, explicit summary from the system.
-   Applies deterministic rules or symbolic logic.
-   Produces structured strategic recommendations.
-   Does not directly mutate the world or bypass action validation.

### Configuration C --- LLM supervisor

-   Receives the same type of bounded information summary as the
    symbolic supervisor.
-   Produces a structured recommendation.
-   Its output must be validated against allowed actions, constraints,
    and schema.
-   It must not receive unrestricted access to the simulator's
    authoritative state.
-   It must not directly execute physical actions.
-   Measure latency, cost, invalid outputs, and actual mission impact.

Potential supervisory responsibilities (subject to instructor/project
brief approval):

-   Suggest strategic priorities between zones/tasks.
-   Identify bottlenecks from the provided summary.
-   Recommend a change in task priorities.
-   Recommend requesting assistance or reallocating attention.

Avoid making the supervisor dictate every low-level movement step.
Robots should retain local autonomy.

### Fair comparison

Keep constant across configurations:

-   Same environment and mission rules.
-   Same robot capabilities and initial conditions.
-   Same local robot policies.
-   Same communication conditions.
-   Same coordination algorithm, unless coordination algorithm itself is
    the variable being tested.
-   Same scenario seeds where possible.

Change only the supervisory mode for a fair supervisor comparison.

------------------------------------------------------------------------

## 10. Monitoring and robot status

The project needs visibility into every robot's status, but monitoring
must not become a hidden central decision-maker.

Use two separate concepts:

### 10.1 Robot's own status

A robot knows its own actual local state, such as:

-   Position.
-   Inventory/capacity.
-   Current action/task.
-   Availability.
-   Current belief/known tasks.
-   Last action result.
-   Last communication activity.

### 10.2 Other robots' reported status

A robot only knows what it has observed or received in messages.
Reported status should include a timestamp and may become stale.

### 10.3 Global dashboard / experiment logger

A read-only monitor may inspect the simulator's state for visualization
and evaluation:

-   Robot positions and status.
-   Task states.
-   Waste distribution.
-   Message activity.
-   Accepted/rejected actions.
-   Mission progress.
-   Metrics.

This is for humans and experiment measurement. It must not feed hidden
global state into agents.

------------------------------------------------------------------------

## 11. Research hypotheses and evaluation

The professor expects a clear idea of hypotheses and metrics. The
following are proposed hypotheses to refine with the instructor.

### Hypothesis 1 --- Decentralized feasibility

Can autonomous robots complete the mission without a centralized
decision-maker?

Possible metrics: - Mission completion rate. - Mission completion
time. - Waste processed/collected. - Number of deadlocks or stalled
tasks.

### Hypothesis 2 --- Communication reliability

How do message delays/loss/duplication affect coordination?

Possible metrics: - Message count and bytes. - Delivery rate. - Task
allocation conflicts. - Stale-message decisions. - Mission completion
rate/time under different communication conditions.

### Hypothesis 3 --- Supervision

Does symbolic supervision improve performance over no supervision?

Possible metrics: - Completion rate/time. - Throughput. - Workload
balance. - Invalid action rate. - Number of replans or failed
assignments.

### Hypothesis 4 --- LLM supervision

Does an LLM supervisor provide measurable additional benefit over a
symbolic supervisor, and at what cost?

Possible metrics: - Mission success and completion time. -
Recommendation usefulness / accepted recommendation rate. - Invalid or
infeasible recommendation rate. - Supervisor response latency. -
API/token cost. - Robustness to incomplete or stale summaries.

### Additional metrics

-   Total distance travelled.
-   Resource utilization.
-   Workload distribution.
-   Number of task conflicts/duplicate assignments.
-   Number of invalid action proposals.
-   Number of help requests.
-   Recovery time after robot failure.
-   Performance under different initial conditions.

Run repeated experiments with controlled seeds and report
averages/variation where practical. Do not compare configurations using
different maps or initial conditions without explaining the difference.

------------------------------------------------------------------------

## 12. Technology guidance

Do not choose tools before inspecting the current repository. Reuse
existing code and dependencies wherever possible.

Likely sufficient for an initial simulation:

-   Python for agents, environment, protocols, and experiments.
-   Existing project UI/visualization framework.
-   Python dataclasses or Pydantic for structured messages and
    proposals, depending on current dependencies.
-   An in-process message broker/mailboxes for simulated communication.
-   Existing pathfinding implementation, if present.
-   Standard logging/CSV/JSON output for metrics.
-   Matplotlib or the project's existing visualization tools.

Avoid adding these without a demonstrated need:

-   LangGraph as the core robot orchestrator.
-   Kafka or a separate message-broker service.
-   A database/shared knowledge graph that makes all agents omniscient.
-   Multi-agent LLM frameworks for every robot.
-   Distributed microservices or real network deployment.

A real distributed deployment is not required merely because the
simulated agents are conceptually decentralized. In-process agents can
still have separate local state and communicate only through explicit
messages. The important property is the information and decision
architecture, not the number of operating-system processes.

------------------------------------------------------------------------

## 13. Suggested code organization

This is a conceptual target. Adapt it to the existing repository rather
than creating duplicate structures or moving everything unnecessarily.

``` text
project/
├── environment/
│   ├── simulator.py          # Authoritative world state and simulation step
│   ├── observations.py       # Local observation generation
│   ├── action_validator.py   # Preconditions and physical feasibility
│   └── world_models.py       # Existing domain models, if needed
│
├── agents/
│   ├── base_agent.py         # Common agent interface
│   ├── robot_agent.py        # Agent lifecycle / integration
│   ├── perception.py         # Local observations
│   ├── belief_state.py       # Agent-local knowledge
│   ├── deliberation.py       # Local decision policy
│   └── action_proposal.py    # Structured proposed actions
│
├── communication/
│   ├── message.py            # Message envelope/schema
│   ├── mailbox.py            # Per-agent incoming queues
│   ├── transport.py          # Delivery, delay, loss, duplication
│   └── protocols.py          # Message handling / acknowledgements
│
├── coordination/
│   ├── task_model.py         # Tasks, preconditions, dependencies
│   ├── allocator.py          # Replaceable allocation interface
│   ├── auction.py            # Optional Contract Net/auction baseline
│   └── dcop/                 # Optional formal DCOP implementation
│
├── supervisors/
│   ├── base_supervisor.py    # Common supervisor interface
│   ├── no_supervisor.py
│   ├── symbolic_supervisor.py
│   └── llm_supervisor.py
│
├── monitoring/
│   ├── telemetry.py          # Read-only events and metrics
│   └── dashboard_adapter.py  # Existing UI integration
│
├── experiments/
│   ├── scenarios.py
│   ├── run_experiment.py
│   └── metrics.py
│
└── tests/
    ├── test_agent_locality.py
    ├── test_action_validation.py
    ├── test_communication.py
    ├── test_task_dependencies.py
    └── test_supervisor_modes.py
```

Do not create all these files blindly. First map the current repository
and identify which equivalents already exist.

------------------------------------------------------------------------

## 14. Interfaces to keep modular

Use small interfaces so components can be replaced without rewriting the
system. The following are conceptual examples, not mandatory exact
signatures.

``` python
class RobotAgent:
    def observe(self, observation): ...
    def receive(self, message): ...
    def deliberate(self): ...
    def propose_action(self): ...
    def apply_feedback(self, result): ...


class CommunicationTransport:
    def send(self, message): ...
    def broadcast(self, message): ...
    def deliver_pending(self, current_step): ...


class TaskAllocator:
    def announce(self, task): ...
    def submit_bid(self, bid): ...
    def resolve(self, task_id): ...


class ActionValidator:
    def validate(self, robot_id, proposal, world_state): ...


class Supervisor:
    def recommend(self, bounded_summary): ...
```

The simulator calls the agent to obtain a proposal, validates it,
executes it if valid, and returns feedback. The exact scheduling/tick
mechanism should fit the existing simulation design.

------------------------------------------------------------------------

## 15. Important correctness and reliability rules

1.  **No omniscient agents:** agent code must not access the simulator's
    full world state directly.
2.  **No direct world mutation by agents:** agents return proposals; the
    simulator applies effects.
3.  **No implicit communication:** agents share information through
    explicit messages or explicitly defined observations.
4.  **No duplicate task execution:** use task IDs, commitments,
    duplicate handling, and clear task states.
5.  **No permanent ownership assumption:** define what happens when an
    assigned robot fails, becomes unavailable, or does not acknowledge.
6.  **No infinite waiting:** use timeouts/expiry and recovery behaviour
    for incomplete negotiations.
7.  **No stale information treated as truth:** preserve timestamps and
    confidence/reliability where useful.
8.  **No supervisor bypass:** supervisory recommendations must be
    validated and must not directly alter the world.
9.  **No hidden central planner:** the primary decentralized mode must
    remain operational without the supervisor.
10. **Deterministic reproducibility:** make simulation seeds and
    communication settings configurable for experiments.
11. **Preserve project constraints:** the official brief and existing
    code are authoritative for exact movement, waste, capacity,
    transformation, collision, and mission rules.
12. **Do not invent domain rules:** if a rule is unclear, record it as
    an open question and ask rather than guessing.

------------------------------------------------------------------------

## 16. Implementation plan

Prioritize a working, understandable system over infrastructure
complexity.

### Phase 0 --- Repository audit (first)

-   Inspect the repository structure, README, project brief, existing
    environment, robots, UI, tests, and run instructions.
-   Identify current interfaces and existing constraints.
-   Identify what already works and what is missing.
-   Do not rewrite functioning code just to match the proposed folder
    layout.
-   Produce a short audit before making architectural changes.

### Phase 1 --- Functional environment and robot loop

-   Preserve/complete the interface, robot, and environment required by
    the official brief.
-   Ensure local observations can be generated.
-   Ensure each robot can propose an action.
-   Ensure simulator validation and execution work.
-   Ensure feedback returns to the robot.
-   Demonstrate a complete mission scenario.

### Phase 2 --- Agent-local state

-   Add or verify each robot's own belief/knowledge state.
-   Ensure local state is updated from observations and messages.
-   Add tests proving agents cannot read hidden global state.

### Phase 3 --- Communication

-   Implement structured messages and per-agent mailboxes.
-   Add direct messaging and broadcast only as required.
-   Add configurable delay/loss/duplication.
-   Handle duplicates, stale messages, acknowledgements, and timeouts.

### Phase 4 --- Coordination

-   Implement task announcements and task dependencies.
-   Add a simple decentralized task-allocation baseline if required.
-   Make the allocation mechanism replaceable.
-   Consider a formal DCOP algorithm only after the baseline works.

### Phase 5 --- Supervisor experiments

-   Define a common bounded summary schema.
-   Implement no-supervisor and symbolic-supervisor modes.
-   Add the LLM supervisor only after the baseline and symbolic version
    are reliable.
-   Validate structured supervisor outputs before applying
    recommendations.
-   Log supervisor latency, cost, and effects.

### Phase 6 --- Evaluation

-   Create reproducible scenarios and seeds.
-   Run the same scenarios across supervisor configurations.
-   Record metrics and failure cases.
-   Compare results rather than relying on anecdotal demonstrations.

------------------------------------------------------------------------

## 17. Open design questions --- do not silently assume answers

These need to be checked against the official project brief, existing
code, or instructor guidance:

1.  What are the exact robot types, capabilities, capacities, and
    permitted actions?
2.  What are the exact waste types and transformation rules?
3.  What are the exact mission goal and termination conditions?
4.  What are the exact movement, collision, hazard, and resource
    constraints?
5.  What does the current interface already implement?
6.  What is the intended scale: number of robots, grid size, and
    simulation steps?
7.  Is a formal distributed allocation algorithm (e.g. DCOP) expected,
    or is a simpler decentralized protocol sufficient?
8.  What authority should the symbolic/LLM supervisor have: strategic
    priorities only, or task-level recommendations?
9.  Is an LLM supervisor comparison mandatory in the final assessed
    version, or can an alternative research proposal be approved?
10. Which aspects of partial observability and communication failure
    must be demonstrated?

The professor's emails support the conceptual requirements, but do not
provide all exact domain mechanics. Obtain those from the project brief
and current implementation.

------------------------------------------------------------------------

## 18. Research references mentioned in the project discussion

Use these as literature leads. Verify the papers and their specific
claims before citing them in a report.

1.  Kannan, S. S., Venkatesh, V. L. N., & Min, B.-C. (2024). *SMART-LLM:
    Smart Multi-Agent Robot Task Planning using Large Language Models*.
    arXiv:2309.10062.
2.  Chen, Y., et al. (2024). *Scalable Multi-Robot Collaboration with
    Large Language Models: Centralized or Decentralized Systems?*
    arXiv:2309.15943.
3.  Kambhampati, S., et al. (2024). *LLMs Can't Plan, But Can Help
    Planning in LLM-Modulo Frameworks*. ICML 2024. arXiv:2402.01817.
4.  Zhang, H., et al. (2024). *Building Cooperative Embodied Agents
    Modularly with Large Language Models*. ICLR 2024. arXiv:2307.02485.
5.  Wang, Rahman, Durugkar, Liebman & Stone (2024). *N-Agent Ad Hoc
    Teamwork*. NeurIPS 2024. arXiv:2404.10740.
6.  *When Is Diversity Rewarded in Cooperative Multi-Agent Learning?*
    ICLR 2026. OpenReview: https://openreview.net/forum?id=uJCGMBO6Qx.
7.  Zilberstein et al. (2026). *Distributed Constraint Optimization via
    Online Learning and Iterative Pricing with Application to
    Large-Scale Satellite Scheduling*. arXiv:2607.25835.

The DCOP/satellite-scheduling paper is a potentially relevant conceptual
reference for distributed optimization and iterative pricing. Do not
assume it prescribes the project's exact algorithm.

------------------------------------------------------------------------

## 19. Instructions to Claude Code

Before coding:

1.  Read this document fully.
2.  Inspect the repository and identify the existing architecture.
3.  Read the official project brief and extract every concrete domain
    constraint.
4.  Map current code to the components described here.
5.  Identify gaps and propose the smallest safe implementation plan.
6.  Report ambiguities instead of inventing rules.
7.  Preserve working functionality and existing public interfaces unless
    a change is justified.
8.  Make changes incrementally and add tests for each architectural
    boundary.
9.  Keep the primary robot system functional with no supervisor and no
    LLM credentials.
10. Do not add large frameworks or infrastructure without a concrete
    requirement.

**First requested output from Claude Code:** a repository audit
containing (a) current components and entry points, (b) existing domain
constraints found in the brief/code, (c) what is already functional, (d)
gaps relative to this architecture, (e) risks or ambiguities, and (f) a
prioritized implementation plan. Do not begin a large refactor before
presenting this audit.

## 20. One-sentence design principle

**Independent robots make local decisions from partial information; they
coordinate through explicit, potentially unreliable messages; the
simulator alone validates and executes physical actions; and optional
supervisors are evaluated as bounded strategic advisors rather than as a
central brain.**
