# Codex instructions — Agentic Immune System

Read README.md and src directory before making changes.

## Research goal

Build an observable agent-per-physical-body N-body simulation that serves as a controlled security testbed. Scientific correctness, reproducibility, isolation, and measurable error propagation matter more than LLM autonomy.

## Architecture contracts

- Coordinator manages logical timesteps and authoritative commits.
- Every PhysicalBodyAgent computes from the same immutable `Snapshot` for a given phase.
- Message board accepts one proposal per known body per step and commits only complete steps.
- ObserverAgent is passive, never alters simulation results, and tracks physics invariants.
- Preserve Velocity Verlet synchronization; no asynchronous use of mixed-time positions.
- Do not describe in-process IDs as authentication or the monitor as an active security system.
- Never claim to have solved the general N-body problem analytically.

## Coding conventions

- Python 3.10+; prefer standard library and type annotations.
- Run `python -m unittest discover -s tests -v` before and after a refactor.
- Add regression tests for state validation, physics conservation, and stale writes.
- Keep any future fault injection opt-in, explicit, and reversible.
- Do not add secrets, API keys, or uncontrolled cloud calls.
