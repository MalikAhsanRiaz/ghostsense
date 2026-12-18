"""GhostSense Lab: through-wall human presence detection from WiFi signals.

Lab-only simulation of WiFi channel-state-information (CSI) style sensing:
a person's body disturbs WiFi signals passing through a room, so the signal
fluctuates much more when someone is present — even through a wall, with no
camera. GhostSense shows both the attack (detecting people) and the defense
(signal randomization that makes presence undetectable).

No real radio hardware is used; signals are simulated so students can study
the privacy risk safely.
"""
import math
import random
import statistics

SAMPLES = 200          # signal samples per observation window
BASE = -50.0           # baseline signal strength (dBm-like)
THRESHOLD = 1.2        # variance above this => "person present"


def observe(person_present: bool, defense: bool, rng: random.Random):
    """Return one simulated WiFi signal window."""
    signal = []
    phase = rng.uniform(0, 6.28)
    for t in range(SAMPLES):
        value = BASE + rng.gauss(0, 0.35)                 # background noise
        if person_present:
            # Body movement creates multipath fluctuations.
            value += 2.6 * math.sin(phase + t / 9.0) + rng.gauss(0, 0.8)
        if defense:
            # Privacy defense: the access point randomizes its signal,
            # adding artificial fluctuations whether or not anyone is there.
            value += 2.6 * math.sin(rng.uniform(0, 6.28) + t / 9.0) + rng.gauss(0, 0.8)
        signal.append(value)
    return signal


def detect(signal) -> bool:
    """Simple variance detector: fluctuating signal => someone is there."""
    return statistics.pvariance(signal) > THRESHOLD


def accuracy(defense: bool, trials: int = 200, seed: int = 7) -> float:
    rng = random.Random(seed)
    correct = 0
    for _ in range(trials):
        present = rng.random() < 0.5
        if detect(observe(present, defense, rng)) == present:
            correct += 1
    return correct * 100 / trials


if __name__ == "__main__":
    rng = random.Random(1)
    for present in (False, True):
        sig = observe(present, defense=False, rng=rng)
        print(f"{'Person present' if present else 'Empty room    '}: "
              f"signal variance = {statistics.pvariance(sig):5.2f} "
              f"-> detector says {'PERSON' if detect(sig) else 'empty'}")
    print()
    print(f"Detector accuracy, defense OFF: {accuracy(False):.0f}%  "
          "(through-wall presence detection works)")
    print(f"Detector accuracy, defense ON : {accuracy(True):.0f}%  "
          "(signal randomization breaks the detector)")
