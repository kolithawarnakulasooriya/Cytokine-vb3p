"""CLI entry point for the Stage-1 agent-based N-body experiment."""
import argparse
import csv
from pathlib import Path
from src.agents.data_classes import BodyState
import json
from src.agents.coordinator_agent import CoordinatorAgent


def main() -> None:
    parser = argparse.ArgumentParser(description="Run synchronous agent-per-body N-body simulation")
    parser.add_argument("--agents", type=Path, required=True, help="Path to JSON file with initial body states")
    parser.add_argument("--steps", type=int, default=1000)
    parser.add_argument("--dt", type=float, default=0.001)
    parser.add_argument("--csv", type=Path, default=None, help="Save per-step observer telemetry")
    args = parser.parse_args()

    data = json.loads(args.agents.read_text(encoding="utf-8"))
    init_bodies = []
    for body in data:
        print(f"Loading body: {body}")
        if "id" not in body or "mass" not in body or "position" not in body or "velocity" not in body:
            raise ValueError(f"Invalid body state: {body}")
        if len(body["position"]) != 3 or len(body["velocity"]) != 3:
            raise ValueError(f"Position and velocity must be 3D vectors: {body}")
        init_bodies.append(BodyState(**body))

    coordinator = CoordinatorAgent(init_bodies, dt=args.dt)
    result = coordinator.run(args.steps)
    start, end = coordinator.observer.history[0], coordinator.observer.history[-1]

    baseline = max(abs(float(start["energy"])), 1e-30)
    drift = abs(float(end["energy"]) - float(start["energy"])) / baseline
    print(f"Completed step={result.step}, t={result.time:.6f}, bodies={len(result.bodies)}")
    print(f"Initial energy={float(start['energy']):.9f}, final energy={float(end['energy']):.9f}")
    print(f"Relative energy drift={drift:.3e}")
    for body in result.bodies:
        print(f"{body.id}: position={body.position}, velocity={body.velocity}")
    # if args.csv is not None:
    #     args.csv.parent.mkdir(parents=True, exist_ok=True)
    #     with args.csv.open("w", newline="", encoding="utf-8") as f:
    #         writer = csv.DictWriter(f, fieldnames=list(start))
    #         writer.writeheader()
    #         writer.writerows(coordinator.observer.history)
    #     print(f"Telemetry saved to {args.csv}")


if __name__ == "__main__":
    main()
