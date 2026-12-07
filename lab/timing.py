"""A stopwatch that tells waiting apart from computing.

It reads two clocks:

- the clock on the wall (time.perf_counter): how long you sat there;
- CPU time (time.process_time): how long the processor actually worked
  for this script.

If the wall clock says 20 seconds and the CPU says 0.2, your script spent
almost all its time waiting. If both say 9, it was computing.

CPU time only counts this process. Work done in other processes (step 4b)
doesn't show up here, so don't diagnose those runs with it.
"""
import sys
import time


class measure:
    """Use it with `with`:

        with measure("Fetching", diagnose=True):
            ...
    """

    def __init__(self, label, diagnose=False):
        self.label = label
        self.diagnose = diagnose
        self.seconds = 0.0
        self.cpu_seconds = 0.0

    def __enter__(self):
        self._wall = time.perf_counter()
        self._cpu = time.process_time()
        return self

    def __exit__(self, *exc):
        self.seconds = time.perf_counter() - self._wall
        self.cpu_seconds = time.process_time() - self._cpu
        line = f"{self.label}: {self.seconds:.1f} s on the clock"
        if self.diagnose:
            line += f", {self.cpu_seconds:.1f} s of CPU work -> {verdict(self.seconds, self.cpu_seconds)}"
        print(line)
        return False


def verdict(wall, cpu):
    share = cpu / wall if wall else 0
    if share < 0.3:
        return "mostly WAITING"
    if share > 0.7:
        return "mostly COMPUTING"
    return "a mix of waiting and computing"


def gil_enabled():
    """True on standard Python. False only on the special free-threaded builds."""
    check = getattr(sys, "_is_gil_enabled", None)
    return True if check is None else check()
