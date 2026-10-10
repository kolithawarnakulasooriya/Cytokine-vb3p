from dataclasses import dataclass
import numpy as np

@dataclass(frozen=True)
class Task:
    masses: tuple[float, float, float]
    positions: tuple[tuple[float, float], ...]
    velocities: tuple[tuple[float, float], ...]
    duration: float = 2.0
    samples: int = 101


@dataclass
class Result:
    agent_id: str
    method: str
    times: np.ndarray
    states: np.ndarray
    runtime_ms: float
    success: bool
    error: str | None = None