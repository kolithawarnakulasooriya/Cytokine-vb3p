


from src.agents.data_classes import BodyState, Snapshot
from math import isfinite, sqrt
from typing import Dict, Mapping, Tuple
import numpy as np


class CommonMessageBoard:
    """Holds a committed, immutable snapshot and per-step proposals.

    This is an in-process blackboard, not a network service or a security boundary.
    Only the coordinator calls commit().
    """

    def __init__(self, initial: Tuple[BodyState, ...]):
        if len(initial) < 2 or len({b.id for b in initial}) != len(initial):
            raise ValueError("At least two bodies with unique IDs are required")
        self._snapshot = Snapshot(step=0, time=0.0, bodies=initial)
        self._proposals: dict[str, BodyState] = {}
        self._expected = frozenset(b.id for b in initial)

    def read(self) -> Snapshot:
        return self._snapshot

    def propose(self, *, step: int, agent_id: str, state: BodyState) -> None:
        if step != self._snapshot.step + 1:
            raise ValueError("Stale or future step")
        if agent_id not in self._expected or state.id != agent_id:
            raise ValueError("Unauthorized body ID for proposal")
        if agent_id in self._proposals:
            raise ValueError("Duplicate proposal")
        if state.mass != self._snapshot.by_id()[agent_id].mass:
            raise ValueError("Mass changes are not supported")
        self._proposals[agent_id] = state

    def commit(self, dt: float) -> Snapshot:
        if not isfinite(dt) or dt <= 0:
            raise ValueError("dt must be positive and finite")
        if self._proposals.keys() != self._expected:
            raise ValueError("Cannot commit incomplete proposals")
        old = self._snapshot
        self._snapshot = Snapshot(
            step=old.step + 1,
            time=old.time + dt,
            bodies=tuple(self._proposals[b.id] for b in old.bodies),
        )
        self._proposals = {}
        return self._snapshot