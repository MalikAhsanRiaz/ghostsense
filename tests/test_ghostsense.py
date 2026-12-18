import os
import random
import statistics
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from ghostsense import accuracy, detect, observe


class TestGhostSense(unittest.TestCase):
    def test_empty_room_is_quiet(self):
        sig = observe(False, defense=False, rng=random.Random(1))
        self.assertFalse(detect(sig))

    def test_person_disturbs_signal(self):
        sig = observe(True, defense=False, rng=random.Random(1))
        self.assertTrue(detect(sig))
        self.assertGreater(statistics.pvariance(sig), 1.2)

    def test_detector_works_without_defense(self):
        self.assertGreaterEqual(accuracy(False), 95)

    def test_defense_breaks_detector(self):
        self.assertLessEqual(accuracy(True), 65)


if __name__ == "__main__":
    unittest.main()
