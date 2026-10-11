
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, sqrt
from typing import Dict, Mapping
import numpy as np

@dataclass(frozen=True)
class BodyState:
    id: str
    mass: float
    position: np.ndarray
    velocity: np.ndarray

    def __post_init__(self) -> None:
        if not self.id or not isfinite(self.mass) or self.mass <= 0:
            raise ValueError("Each body needs an ID and positive, finite mass")
        if len(self.position) != 3 or len(self.velocity) != 3 or not all(
            isfinite(x) for x in (*self.position, *self.velocity)
        ):
            raise ValueError("Position/velocity must be finite 3-vectors")


@dataclass(frozen=True)
class Snapshot:
    step: int
    time: float
    bodies: tuple[BodyState, ...]

    def by_id(self) -> Dict[str, BodyState]:
        return {b.id: b for b in self.bodies}