from math import isfinite, sqrt
import numpy as np
from src.agents.data_classes import Snapshot, BodyState
from src.constants import G

class PhysicalBodyAgent:

    """
    A physics body agent that computes its acceleration based on the gravitational influence of other bodies in a
    given snapshot. It uses the Velocity Verlet integration method to propose its next state.

    @param agent_id: Unique identifier for the body agent.
    @param gravitational_constant: Gravitational constant (G) used in calculations.
    @param softening: Softening parameter to avoid singularities in gravitational calculations.

    @returns: None
    """
    def __init__(self, agent_id: str, gravitational_constant: float = G, mass: float = 1.0, softening: float = 0.0):

        if not isfinite(gravitational_constant) or gravitational_constant <= 0:
            raise ValueError("G must be positive")
        if not isfinite(softening) or softening < 0:
            raise ValueError("Softening must be nonnegative")
        
        self.id = agent_id
        self.G = gravitational_constant
        self.mass = mass
        self.softening = softening

    def acceleration(self, snapshot: Snapshot) -> np.ndarray:

        bodies = snapshot.by_id()
        if self.id not in bodies:
            raise ValueError(f"Unknown body: {self.id}")
        
        me = bodies[self.id]
        total = np.zeros(3)

        for other in snapshot.bodies:
            if other.id == self.id:
                continue
            delta = np.subtract(other.position, me.position)
            radius_sq = np.sum(delta**2) + self.softening**2
            if radius_sq == 0:
                raise ValueError("Bodies overlap without gravitational softening")
            total += self.G * self.mass * other.mass * delta / radius_sq**1.5
        return total

    def propose_next(self, old: Snapshot, drift: Snapshot, dt: float) -> BodyState:
        current = old.by_id()[self.id]
        a0 = self.acceleration(old)
        a1 = self.acceleration(drift)
        velocity = np.add(current.velocity, np.multiply(np.add(a0, a1), dt / 2))
        return BodyState(self.id, current.mass, drift.by_id()[self.id].position, velocity)