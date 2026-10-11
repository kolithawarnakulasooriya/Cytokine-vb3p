# Agentic Immune System: N-body security testbed

This repository is a local, synchronous, agent-per-physical-body N-body
simulation. Its purpose is to support reproducible experiments in independent
physics verification, fault detection, and secure state commitment.

## Project status

The checked-in code is a **Stage 1 prototype**. It contains the coordinator,
physical-body agents, in-process message board, Velocity Verlet stepping, and a
passive telemetry observer.

Stage 2 is **not yet implemented in this working tree**. In particular, there
is currently no independent security observer, controlled fault injector,
pre-commit rejection policy, security audit log, or detection/overhead metrics.
The branch name alone must not be treated as evidence that a milestone is
complete.

## Setup and current CLI

Python 3.10 or newer is required. Install the declared dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Run the current simulation with an explicit initial-state file:

```bash
python main.py --agents init_states.json --steps 1000 --dt 0.001
```

Run the test suite:

```bash
python -m unittest discover -s tests -v
```

The CLI currently accepts `--csv`, but CSV writing is disabled in
`main.py`; do not rely on that option until it is restored and tested.

## Current architecture

![Coordinator, body agents, message board, and observer](images/image.png)

- `CoordinatorAgent` owns the logical timestep and is the only component
  that commits authoritative state.
- `PhysicalBodyAgent` represents one body and proposes its next state.
- `CommonMessageBoard` stores the committed snapshot, accepts one proposal
  per known body per step, and refuses incomplete commits.
- `ObserverAgent` passively records post-commit telemetry.
- `main.py` loads initial states and runs the simulation.

### Source layout

```text
.
├── main.py
├── init_states.json
├── requirements.txt
├── src/
│   ├── constants.py
│   ├── agents/
│   │   ├── coordinator_agent.py
│   │   ├── data_classes.py
│   │   ├── observer_agent.py
│   │   └── physics_body_agent.py
│   └── communication/
│       └── message_board.py
└── tests/
    └── test_system.py
```

Canonical imports are:

- `BodyState` and `Snapshot` from `src.agents.data_classes`;
- `CoordinatorAgent` from `src.agents.coordinator_agent`;
- `PhysicalBodyAgent` from `src.agents.physics_body_agent`;
- `ObserverAgent` from `src.agents.observer_agent`;
- `CommonMessageBoard` from `src.communication.message_board`;
- `G` from `src.constants`.


For each timestep, all body agents read the same state at step k. The
coordinator first constructs the complete drift-position snapshot and then
agents calculate their updated velocities from that shared snapshot. The board
commits step k+1 only after receiving all proposals. This synchronization is a
core invariant and must be preserved.

## Known Stage 1 limitations

- The implementation is single-process and sequential. Object IDs and private
  attributes are bookkeeping mechanisms, not authentication or isolation.
- Gravity is direct all-pairs work, with O(N²) cost per timestep.
- `G = 1` and the sample data use dimensionless units.
- The current acceleration calculation includes the subject body's mass,
  making it a force-like quantity rather than gravitational acceleration for
  unequal masses. Stage 2 must correct this and add an unequal-mass regression
  test.
- The current observer reports kinetic energy only, not total mechanical
  energy. It therefore cannot support a valid total-energy conservation claim.
- Frozen dataclasses do not make the contained NumPy arrays deeply immutable.
- The observer is telemetry only. It does not detect, reject, quarantine, or
  authenticate anything.
- The code does not solve the general N-body problem analytically; it performs
  numerical integration.

## Stage 2 research plan

No Stage 2 code should be changed until a research-oriented implementation plan
has been reviewed. The plan should preserve the existing simulation semantics
and introduce the following components.

### 1. Repair and establish the scientific baseline

- Correct gravitational acceleration and calculate total mechanical energy,
  including softened potential energy when softening is enabled.
- Enforce finite values, stable body identity and mass, complete body sets,
  monotonic step/time, and deeply immutable or defensively copied snapshots.
- Add unequal-mass, conservation, stale-write, duplicate-write, and
  incomplete-commit regression tests.

### 2. Add independent candidate validation

Introduce a logically separate `SecurityObserver` that receives the previous
authoritative snapshot and a complete candidate snapshot. Its reference
calculation must not call the body agent's acceleration or proposal methods.
It should recompute expected Velocity Verlet positions and velocities from
independent code and return a structured recommendation containing:

- accept or reject;
- finding codes and severity;
- global invariant residuals;
- per-body position and velocity residuals when attributable;
- validation duration and evaluated step.

The security observer recommends policy; the coordinator remains the sole
commit authority.

### 3. Gate commits atomically

The coordinator should validate a complete candidate before the message board
publishes it. A rejected candidate must leave the prior authoritative snapshot
unchanged and discard all staged proposals. Mandatory verifier failures must
fail closed in secure mode.

### 4. Add controlled fault injection

Fault injection must be disabled by default, explicitly configured,
deterministic under a recorded seed, limited to candidate state, and reversible.
Initial experiments should cover position offsets, velocity offsets, stale
states, omitted proposals, duplicate proposals, mass changes, non-finite
values, and coordinated multi-body perturbations.

### 5. Evaluate reliability

Run clean and attacked experiments for 3, 10, and 100 bodies across multiple
seeds, timesteps, and perturbation magnitudes. Separate numerical instability
from injected attacks and record enough configuration data to reproduce every
trial.

Use the following primary metrics:

- Detection rate = detected injected trials / valid injected trials.
- False-positive rate = rejected clean steps / evaluated clean steps.
- Detection latency = first rejected step minus first affected candidate step;
  pre-commit detection should normally have zero-step latency.
- Simulation overhead = (secure wall time - baseline wall time) / baseline wall
  time, reported with repeated-run distributions rather than one measurement.
- Attribution accuracy = correctly identified affected bodies / detected
  trials for faults that have a body-level ground truth.

Report confusion matrices and confidence intervals. Thresholds must be
calibrated on clean runs and evaluated on held-out runs; they must not be tuned
on the same attacks used for final reporting.

## Separate-process observer target

A later isolation milestone should run the coordinator and observer in
different processes with a versioned, canonical message schema. Messages
should include a run ID, step, monotonic sequence number, previous-state digest,
candidate-state digest, nonce, timestamp, and key ID. Authenticate messages
with mutually authenticated TLS or signatures/MACs using process-specific
keys, and reject replay, reordering, schema mismatch, and digest-chain breaks.

The coordinator should use bounded timeouts and a fail-closed policy for
mandatory checks. Security audit records should be append-only and separate
from physics telemetry. This design improves isolation and message integrity;
it does not by itself prove that either process is uncompromised.

## Milestones

1. Stage 1: synchronized local body agents and an in-process message board
   (current baseline).
2. Stage 2: independent validation, anomaly findings, controlled fault
   injection, pre-commit rejection, audit records, and reliability experiments.
3. Stage 3: recovery policies and broader adversarial experiments.
4. Stage 4: process isolation, authenticated transport, authorization, and
   production observability.
