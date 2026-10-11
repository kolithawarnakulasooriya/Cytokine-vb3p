from math import isfinite, sqrt
import numpy as np
from src.agents.data_classes import Snapshot, BodyState
from src.constants import G

class ObserverAgent:
    """Passive Stage-1 physics telemetry (not a security detector)."""

    def __init__(self, gravitational_constant: float = G, softening: float = 0.0):
        self.G = gravitational_constant
        self.softening = softening
        self.history: list[dict[str, float | int]] = []

    def observe(self, snapshot: Snapshot) -> dict[str, float | int]:
        kinetic = np.sum([0.5 * b.mass * np.abs(b.velocity)**2 for b in snapshot.bodies])
        
        p = np.array([0., 0., 0.])
        for body in snapshot.bodies:
            p = np.add(p, np.multiply(body.velocity, body.mass))
        event: dict[str, float | int] = {
            "step": snapshot.step,
            "time": snapshot.time,
            "energy": kinetic,
            "momentum_x": p[0], "momentum_y": p[1], "momentum_z": p[2],
        }
        self.history.append(event)
        return event