from math import isfinite, sqrt
import numpy as np
from src.agents.data_classes import Snapshot, BodyState
from src.constants import G

from src.communication.message_board import CommonMessageBoard
from src.agents.physics_body_agent import PhysicalBodyAgent
from src.agents.observer_agent import ObserverAgent

class CoordinatorAgent:
    def __init__(self, bodies: tuple[BodyState, ...], dt: float = 0.001,
                 gravitational_constant: float = G, softening: float = 0.0):
        if not isfinite(dt) or dt <= 0:
            raise ValueError("dt must be positive and finite")
        self.board = CommonMessageBoard(bodies)
        self.agents = {b.id: PhysicalBodyAgent(b.id, gravitational_constant, b.mass, softening) for b in bodies}
        self.observer = ObserverAgent(gravitational_constant, softening)
        self.dt = dt
        self.observer.observe(self.board.read())

    def step(self) -> Snapshot:
        old = self.board.read()
        # Stage A: all agents read old step k, producing synchronized drift positions.
        drifted = []
        for b in old.bodies:
            a0 = self.agents[b.id].acceleration(old)
            new_position = np.add(np.add(b.position, np.multiply(b.velocity, self.dt)), np.multiply(a0, 0.5 * self.dt**2))
            drifted.append(BodyState(b.id, b.mass, new_position, b.velocity))
        drift = Snapshot(old.step + 1, old.time + self.dt, tuple(drifted))
        # Stage B: all agents compute their new velocities using the full drift state.
        for b in old.bodies:
            proposal = self.agents[b.id].propose_next(old, drift, self.dt)
            self.board.propose(step=old.step + 1, agent_id=b.id, state=proposal)
        committed = self.board.commit(self.dt)
        self.observer.observe(committed)
        return committed

    def run(self, steps: int) -> Snapshot:
        if steps < 0:
            raise ValueError("steps must be nonnegative")
        for _ in range(steps):
            self.step()
        return self.board.read()
