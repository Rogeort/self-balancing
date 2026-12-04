"""Generación de telemetría simulada."""
import math
import random
import time

class DemoSource:
    def __init__(self):
        self.start = time.monotonic()
        self.next = self.start
        self.rng = random.Random(23)

    def read(self, size):
        now = time.monotonic()
        time.sleep(max(0, self.next - now))
        now = time.monotonic()
        self.next = max(self.next + .05, now)
        t = now - self.start
        angle = 3.2 * math.sin(2.0*t) + .65 * math.sin(5.1*t) + self.rng.uniform(-.16,.16)
        left = 95 * math.sin(2*t+.8) + 24 * math.sin(5.1*t)
        right = 89 * math.sin(2*t+.91) + 20 * math.sin(5.1*t+.2)
        return f'{angle:.3f},{left:.2f},{right:.2f}\n'.encode('ascii')

    @property
    def in_waiting(self):
        return 0

    def close(self):
        pass
