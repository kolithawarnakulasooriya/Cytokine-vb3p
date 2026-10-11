# Codex Task: Implement Stage 2 — Agentic Immune Detection System

## Role

Act as a Senior AI Systems Architect, Distributed Systems Engineer, Computational Physicist, and Cybersecurity Research Engineer.

You are developing **Cytokine**, a research prototype for an Agentic Immune System that protects cooperative agent swarms against compromised or malfunctioning agents.

**Repository:** https://github.com/kolithawarnakulasooriya/Cytokine-vb3p

**Target branch:** `stage-2-immune-detection`

**Research objective:** Design and implement a security observation and detection layer for the existing N-body multi-agent simulation, with the goal of identifying anomalous or compromised Physical Body Agents before they corrupt the authoritative simulation state.

## 1. Repository inspection and baseline verification

Before modifying anything:

1. Read `README.md` and `AGENTS.md`.
2. Inspect `main.py`, `src/`, `tests/`, and `init_states.json`.
3. Identify the existing implementations of:
   - `CoordinatorAgent`
   - `PhysicalBodyAgent`
   - `CommonMessageBoard`
   - `ObserverAgent`
4. Understand the current Velocity Verlet integration algorithm and synchronization barriers.
5. Run the existing tests:

   `python -m unittest discover -s tests -v`

6. Record the baseline test results.
7. Confirm that Stage 1 currently has passive observation but no active security detection.

Do not assume the previously generated Stage 2 ZIP matches this repository. Use the actual checked-out repository as the source of truth.

## 2. Git branch management

Check the current Git status and active branch.

- Do not overwrite, reset, or discard uncommitted work.
- If the working tree contains unrelated changes, report them and request guidance before modifying anything.
- Create `stage-2-immune-detection` from the latest locally available Stage 1 `main` branch.
- Do not change or commit directly to `main`.
- Do not force-push.
- Do not push code or create a pull request without explicit approval.

## 3. Preserve the existing architecture

Maintain the following architectural components:

**Coordinator Agent**
- Controls simulation execution.
- Maintains synchronization barriers.
- Manages authoritative state commits.
- Invokes security validation before committing proposed updates.

**Physical Body Agents**
- Each represents one gravitational body.
- Calculate acceleration and propose position/velocity updates.
- Must compute from synchronized simulation snapshots.
- Must not write directly to committed state.

**Common Message Board**
- Maintains committed state and staged proposals.
- Associates proposals with body IDs and simulation steps.
- Rejects duplicate, unknown, stale, or incomplete proposals.
- Prevents unauthorized changes through application-level access controls where feasible.

**Observer Agent**
- Continue recording physical diagnostics.
- Preserve existing telemetry functionality.

**Security Observer — New**
- Independently validates proposed simulation updates.
- Detects anomalous behavior.
- Produces structured security findings.
- Recommends acceptance or rejection.
- Does not directly mutate authoritative simulation state.

## 4. Implement independent physics verification

Create a reusable physics verification component.

Requirements:

1. Independently calculate expected gravitational accelerations using the committed system snapshot.
2. Independently calculate expected next-step positions and velocities using Velocity Verlet.
3. Compare each agent's proposed position and velocity with independently calculated expectations.
4. Detect deviations beyond configurable absolute and relative tolerances.
5. Reject NaN, infinity, invalid masses, invalid body IDs, and malformed proposals.
6. Validate snapshot versions and step numbers.
7. Ensure that all calculations are based on consistent timestep snapshots.

Do not simply trust the acceleration or proposed values supplied by Physical Body Agents.

Avoid calling the exact same Physical Body Agent method as the verifier's implementation. Maintain a separately testable reference implementation to reduce common-mode failures.

Account for floating-point rounding and numerical error to avoid excessive false positives.

## 5. Implement anomaly detection

Introduce configurable detection policies covering:

**A. Position anomalies**
- Unexpected displacement.
- Proposed position inconsistent with expected physics.
- Non-finite position values.

**B. Velocity anomalies**
- Unexpected velocity changes.
- Proposed velocity inconsistent with expected physics.
- Non-finite velocity values.

**C. Physical invariant anomalies**
- Total energy drift.
- Linear momentum drift.
- Angular momentum drift.

**D. Protocol anomalies**
- Duplicate proposals.
- Stale simulation steps.
- Unknown agent IDs.
- Incomplete proposal sets.
- Invalid snapshot versions.

Implement energy, momentum, and angular momentum thresholds with careful numerical handling.

Use initial-state or last-accepted-state baselines as appropriate. Avoid treating normal numerical drift as definitive evidence of compromise.

Use a structured detection result containing:

- simulation ID
- step number
- agent ID, if attributable
- anomaly category
- observed value
- expected value
- threshold
- severity
- recommended action
- explanatory message

Do not attribute global invariant violations to a particular agent unless there is supporting agent-specific evidence.

## 6. Implement a pre-commit security gate

Modify the coordinator workflow to support:

1. Collect all body-agent proposals.
2. Stage proposals on the Common Message Board.
3. Invoke the Security Observer.
4. Validate the complete proposed state.
5. Commit only if all blocking checks pass.
6. Otherwise reject the complete step and retain the last valid committed state.

Important guarantees:

- Validation must occur before the authoritative state changes.
- Rejected proposals must not partially update the simulation.
- The system must fail closed when the Security Observer cannot complete mandatory checks.
- Rejection must produce a structured audit record.
- State transitions must be atomic from the perspective of the simulation.
- Quarantine must not be described as operating-system or network isolation.

Introduce a clear policy for how the coordinator handles rejected steps. For Stage 2, stop the simulation safely and preserve the previous state.

## 7. Implement controlled fault injection

Create an opt-in fault injection module for research experiments.

Support faults such as:

- Position offset.
- Velocity offset.
- Acceleration manipulation.
- NaN or infinity injection.
- Missing body-agent proposal.
- Duplicate proposal.
- Stale-step proposal.
- Unknown-body proposal.

Each experiment should specify:

- Target agent ID.
- Target simulation step.
- Fault category.
- Fault magnitude, where relevant.
- Random seed, when applicable.

Fault injection must be disabled by default.

All faults must operate within the local simulation testbed. Do not implement real-world exploitation, unauthorized access, or external attack capabilities.

The purpose is to evaluate detection reliability and error propagation under controlled conditions.

## 8. Security audit logging

Implement structured audit records, preferably JSON Lines.

Record:

- Simulation identifier.
- Simulation step.
- Timestamp.
- Agent identifier.
- Event type.
- Detection category.
- Severity.
- Measured deviation.
- Detection threshold.
- Decision: accept, reject, or flag.
- Coordinator action.

Separate ordinary simulation telemetry from security audit events.

Make results exportable for later statistical analysis.

Do not log secrets, authentication credentials, or unnecessary sensitive data.

## 9. Add command-line experiment support

Preserve existing Stage 1 CLI behavior.

Add a documented way to execute:

**Normal secure simulation**

`python main.py --secure --steps 1000 --dt 0.001`

**Controlled fault experiment**

`python main.py --secure --steps 1000 --attack-step 50 --attack-agent body-2 --attack-kind position_offset --attack-magnitude 0.1`

**Audit export**

`python main.py --secure --steps 1000 --audit output/security_events.jsonl`

These commands illustrate the preferred interface. Adapt them to the existing application structure if necessary, but document the final commands and keep the original CLI working.

## 10. Automated testing

Write unit and integration tests for the security architecture.

At minimum, cover:

1. Clean simulation passes.
2. Stage 1 results remain numerically consistent.
3. Position corruption is detected.
4. Velocity corruption is detected.
5. Non-finite values are rejected.
6. Unknown agent IDs are rejected.
7. Duplicate proposals are rejected.
8. Stale-step proposals are rejected.
9. Incomplete proposals prevent commit.
10. Energy conservation checks operate correctly.
11. Linear momentum checks operate correctly.
12. Angular momentum checks operate correctly.
13. Rejected steps preserve the last committed state.
14. Security findings are recorded correctly.
15. Fault injection is disabled by default.
16. Security verification failures produce safe rejection.

Run:

`python -m unittest discover -s tests -v`

Report the exact number of tests executed, passed, failed, and skipped.

Do not claim successful testing unless commands actually execute successfully.

## 11. Research metrics

Introduce a minimal experimental measurement framework.

Track:

- True positives.
- False positives.
- True negatives.
- False negatives.
- Detection rate.
- False positive rate.
- Security validation latency.
- Total simulation execution time.
- Security overhead compared with Stage 1.
- Number of accepted and rejected steps.

Clearly define ground truth from fault-injection metadata.

Distinguish injected faults from actual security compromises.

Use a baseline without security validation to compare runtime overhead under identical initial conditions.

Do not claim statistically meaningful detection performance from a single successful example.

## 12. Documentation

Update `README.md` with:

- Stage 2 system architecture.
- Explanation of the security validation process.
- How to run a clean simulation.
- How to run controlled fault experiments.
- How to interpret detection results.
- Test commands.
- Known limitations.
- Research metrics.
- Stage 3 roadmap.

Update `AGENTS.md` with security-related development contracts and testing expectations.

Preserve all existing Stage 1 documentation that remains accurate.

## 13. Engineering constraints

- Python 3.10+.
- Prefer standard-library dependencies.
- Preserve the existing N-body numerical model.
- Preserve Velocity Verlet timestep synchronization.
- Maintain backward compatibility where practical.
- Use typed, documented Python interfaces.
- Avoid unnecessary frameworks.
- Avoid introducing LangGraph or cloud dependencies in this stage.
- Keep the Security Observer logically separate from the Coordinator and Physical Body Agents.
- Do not claim cryptographic authentication or independent process isolation.
- Do not claim that anomaly detection guarantees identification of every malicious agent.
- Keep experiment configuration reproducible.

## 14. Acceptance criteria

Stage 2 is complete only when:

- Original Stage 1 functionality remains operational.
- A clean secure simulation runs successfully.
- An injected body-agent error is detected before commit.
- A rejected step leaves the authoritative state unchanged.
- Structured security audit records are generated.
- Controlled fault injection works.
- Existing and new automated tests pass.
- README.md and AGENTS.md accurately describe the implementation.
- Research metrics can be collected.

## 15. Final deliverables

Provide:

1. Summary of repository changes.
2. Architecture description.
3. Files added and modified.
4. Security detection algorithms.
5. CLI execution examples.
6. Automated test results.
7. Example clean simulation output.
8. Example attacked simulation output.
9. Known security and numerical limitations.
10. Recommended Stage 3 improvements.

## Execution instructions

First inspect the actual repository and report a concise implementation plan.

Then implement the approved scope incrementally.

Run baseline tests before changes and regression tests afterward.

Do not report planned features as implemented.

Do not silently alter Stage 1 behavior.

Do not push, merge, or create a pull request without my explicit authorization.