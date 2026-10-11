import unittest
from dataclasses import FrozenInstanceError

from src.nbody import BodyState, CommonMessageBoard, CoordinatorAgent, PhysicalBodyAgent, Snapshot, demo_bodies


class NBodyTests(unittest.TestCase):
    def test_equal_body_acceleration(self):
        bodies = (BodyState("a", 1, (-1, 0, 0), (0, 0, 0)),
                  BodyState("b", 1, (1, 0, 0), (0, 0, 0)))
        snap = Snapshot(0, 0, bodies)
        self.assertAlmostEqual(PhysicalBodyAgent("a").acceleration(snap)[0], 0.25)
        self.assertAlmostEqual(PhysicalBodyAgent("b").acceleration(snap)[0], -0.25)

    def test_steps_are_synchronous_and_momentum_conserved(self):
        simulation = CoordinatorAgent(demo_bodies(), dt=0.001)
        p0 = simulation.observer.history[0]
        sim_end = simulation.run(250)
        p1 = simulation.observer.history[-1]
        self.assertEqual(sim_end.step, 250)
        self.assertEqual(len(simulation.observer.history), 251)
        for axis in ("x", "y", "z"):
            self.assertAlmostEqual(p0[f"momentum_{axis}"], p1[f"momentum_{axis}"], places=10)
        self.assertLess(abs((p1["energy"] - p0["energy"]) / p0["energy"]), 1e-4)

    def test_board_rejects_unauthorized_and_incomplete_writes(self):
        bodies = demo_bodies()
        board = CommonMessageBoard(bodies)
        with self.assertRaises(ValueError):
            board.propose(step=1, agent_id="bad", state=bodies[0])
        board.propose(step=1, agent_id="body-1", state=bodies[0])
        with self.assertRaises(ValueError):
            board.propose(step=1, agent_id="body-1", state=bodies[0])
        with self.assertRaises(ValueError):
            board.commit(0.01)
        self.assertEqual(board.read().step, 0)

    def test_snapshot_immutable(self):
        snap = CommonMessageBoard(demo_bodies()).read()
        with self.assertRaises(FrozenInstanceError):
            snap.step = 99

    def test_invalid_overlap(self):
        bodies = (BodyState("a", 1, (0, 0, 0), (0, 0, 0)),
                  BodyState("b", 2, (0, 0, 0), (0, 0, 0)))
        with self.assertRaises(ValueError):
            PhysicalBodyAgent("a").acceleration(Snapshot(0, 0, bodies))


if __name__ == "__main__":
    unittest.main()
