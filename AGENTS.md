# Codex instructions — Agentic Immune System

Read `README.md`, `main.py`, the complete `src/` tree, and relevant tests
before making changes. If a milestone specification exists under `stages/`,
read it before implementing that milestone.

## Canonical source layout

The project intentionally uses focused modules. There is no `nbody.py`, and
one must not be created, restored, or used as a compatibility facade.

- Models: `src.agents.data_classes`
- Coordination: `src.agents.coordinator_agent`
- Body physics: `src.agents.physics_body_agent`
- Passive telemetry: `src.agents.observer_agent`
- Message board: `src.communication.message_board`
- Constants: `src.constants`

Import symbols directly from their owning modules. When adding Stage 2
capabilities, create focused packages or modules for independent physics,
security, experiments, audit records, and metrics. Do not introduce a new
monolithic aggregation module.

## Research goal

Build an observable agent-per-physical-body N-body simulation that serves as a
controlled security testbed. Scientific correctness, reproducibility,
isolation, and measurable error propagation matter more than LLM autonomy.

## Current status and claims

- Treat the checked-in implementation as the Stage 1 baseline until all Stage
  2 acceptance criteria are implemented and verified.
- Do not infer milestone completion from a branch name, cached bytecode,
  comments, or documentation.
- Before Stage 2 implementation, provide a research-oriented plan that covers
  independent validation, false positives and negatives, experiments, metrics,
  and process isolation.
- Keep documentation honest about failing tests, disabled features, and known
  numerical limitations.

## Core architecture contracts

- The coordinator manages logical timesteps and is the sole authoritative
  commit decision-maker.
- Every `PhysicalBodyAgent` computes from the same immutable `Snapshot` for
  a given phase.
- Preserve Velocity Verlet synchronization; never mix positions from different
  logical times.
- The message board accepts at most one proposal per known body per step and
  commits only a complete body set.
- `ObserverAgent` is passive, never alters simulation results, and records
  physics telemetry.
- Never describe in-process IDs, object references, or private fields as
  authentication or a security boundary.
- Never claim to have solved the general N-body problem analytically.

## Scientific correctness

- Gravitational acceleration for a body must not be multiplied by that body's
  own mass. Add unequal-mass tests to prevent regression.
- Energy-conservation claims must use total mechanical energy: kinetic plus
  gravitational potential energy, with the configured softening convention.
- Validate positive finite masses; finite three-dimensional state vectors;
  unique stable body IDs; monotonic step and time; and stable body membership.
- A frozen dataclass containing mutable arrays is not deeply immutable. Copy
  inputs or use an immutable representation at trust boundaries.
- Define tolerances using absolute and relative components and scale them for
  floating-point accumulation. Do not use conservation thresholds as proof of
  correctness by themselves.

## Stage 2 security contracts

- Keep `SecurityObserver` logically separate from the passive telemetry
  observer.
- Validate the complete proposed snapshot before commit using the prior
  authoritative snapshot and the configured timestep.
- The independent verifier must not call or wrap
  `PhysicalBodyAgent.acceleration` or `PhysicalBodyAgent.propose_next`.
- The security observer returns structured findings and an accept/reject
  recommendation; it does not mutate state or commit results.
- The coordinator applies policy. Rejected candidates discard all staged
  proposals and preserve the prior authoritative snapshot atomically.
- Mandatory validation exceptions, timeouts, malformed results, and non-finite
  residuals fail closed in secure mode.
- Global invariant findings must not be attributed to one body without
  supporting body-specific evidence.
- Keep physics telemetry and append-only security audit records separate.
- Do not describe rejection as authentication, quarantine, compromise
  attribution, or proof of malicious intent.

## Controlled fault injection

- Fault injection is opt-in, explicit, deterministic under a recorded seed,
  scoped to test/experiment code, and disabled by default.
- Inject faults into staged candidates, not authoritative committed state.
- Record fault kind, target, magnitude, seed, intended step, and actual
  application status.
- Ensure every injector can be removed without changing clean-run behavior.

## Reliability evaluation

- Include clean and attacked trials with 3, 10, and 100 bodies.
- Report detection rate, false-positive rate, detection latency, and secure-mode
  overhead with explicit denominators and repeated-run distributions.
- Use held-out runs for final threshold evaluation and retain configurations
  needed to reproduce each trial.
- Distinguish body-level attribution from global anomaly detection.

## Testing and workflow

- Run `python -m unittest discover -s tests -v` before and after a refactor or
  security-policy change.
- First repair any collection/import failure; a test command that collected no
  valid tests is not a passing baseline.
- Migrate stale `src.nbody` imports to the canonical split modules rather
  than adding an `nbody.py` compatibility layer.
- Add regression tests for state validation, unequal-mass physics,
  conservation, synchronization, stale writes, duplicate writes, and
  incomplete commits.
- Add regression tests for every detection policy, atomic rejection, verifier
  failure, audit record, controlled fault, and clean-run false positive.
- After security changes, run at least one clean secure simulation and one
  controlled rejected-fault experiment.
- Record commands, seeds, body count, timestep, step count, tolerances, and
  timing methodology in experiment results.

## Engineering constraints

- Target Python 3.10+ and prefer the standard library and type annotations
  unless a dependency has a documented scientific need.
- Keep changes small and reviewable; do not silently rewrite unrelated user
  work.
- Do not add secrets, API keys, uncontrolled network calls, or cloud resources.
- For a future separate-process observer, use a canonical versioned schema,
  authenticated transport, replay protection, sequence checks, digest chaining,
  bounded timeouts, and explicit key rotation.
