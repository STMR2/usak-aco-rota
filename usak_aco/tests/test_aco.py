import itertools
import unittest
import numpy as np
from core.aco import aco, route_cost


class TestACO(unittest.TestCase):
    def test_small_directed_matrix(self):
        matrix = np.array([[0, 2, 8, 9], [9, 0, 2, 8], [8, 9, 0, 2], [2, 8, 9, 0]])
        for closed in (False, True):
            route, cost, history = aco(matrix, ants=20, iterations=30, closed=closed)
            options = [[0, *p] + ([0] if closed else []) for p in itertools.permutations(range(1, 4))]
            self.assertEqual(cost, min(route_cost(matrix, r) for r in options))
            self.assertEqual(len(set(route)), 4)
            self.assertEqual(route[0], 0)
            self.assertTrue(all(a >= b for a, b in zip(history, history[1:])))
            self.assertEqual(cost, history[-1])

    def test_15_nodes_and_reproducibility(self):
        rng = np.random.default_rng(4)
        m = rng.integers(1, 100, (15, 15)); np.fill_diagonal(m, 0)
        one = aco(m, start=7, ants=12, iterations=20, seed=19)
        two = aco(m, start=7, ants=12, iterations=20, seed=19)
        self.assertEqual(one, two)
        self.assertEqual(one[0][0], 7)
        self.assertEqual(sorted(one[0]), list(range(15)))
        self.assertEqual(one[1], route_cost(m, one[0]))

    def test_missing_edge(self):
        with self.assertRaises(ValueError):
            aco([[0, 1], [np.nan, 0]])

if __name__ == '__main__':
    unittest.main()
