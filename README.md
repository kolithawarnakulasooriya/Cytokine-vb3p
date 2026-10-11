
# Agentic Immune System: N-body testbed

A **local, synchronous multi-agent simulation**, based on the coordinator → physical-body agents ↔ common message board → observer architecture. No cloud resources or LLM credentials are needed.

## Quick start

Requires Python 3.10+ and **no third-party dependencies**.

```bash
python main.py --steps 1000 --dt 0.001 --csv output/telemetry.csv
python -m unittest discover -s tests -v
```

## Design


![alt text](images/image.png)


- `CoordinatorAgent`: manages simulation step barriers, gathers each physical body's proposal, and commits the new state.
- `PhysicalBodyAgent`: one per body. Computes the body's gravitational acceleration using the shared snapshot; proposes a Velocity Verlet update.
- `CommonMessageBoard`: stores immutable snapshots, enforces per-step proposal IDs, and refuses incomplete commits.
- `ObserverAgent`: passively calculates total energy and linear momentum after each committed step.
- `main.py`: command-line runner and optional CSV telemetry export.

At each timestep **all agents read state k**, calculate drift positions from k, then read **the full drift snapshot** to calculate updated velocities. Only after every proposal is received does the coordinator commit k+1. This avoids mixing different time steps.

## Numerical and security limitations

- Direct all-pairs gravity is **O(N²)** per timestep; this demo sequentially schedules agent objects within one process. This is not yet a distributed system.
- `G=1` and demo masses/positions use dimensionless units; adapt values consistently for physical units.
- The optional softening parameter regularizes close approaches; without softening overlapping positions raise an error.
- An observer records diagnostics but does **not yet detect or quarantine attacks**.
- Proposal IDs are internal sanity checks, **not authentication**. Any Python code in the same process can potentially mutate the board's private fields; genuine adversarial isolation requires separate processes/services and message authentication.
- Tests cover conservation over a short, non-colliding demo; energy and momentum checks alone do not establish correctness or security.

## Development roadmap

1. Stage 1: synchronized local body agents and common board (this version).
2. Stage 2: observer thresholds, independent force checks, logging, and failure policies.
3. Stage 3: controlled fault injection, recovery, and security experiments.
4. Stage 4: independent processes/cloud deployment, transport, identity, authorization, telemetry.
