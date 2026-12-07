"""A stopwatch that tells waiting apart from computing.

It reads two clocks:

- the clock on the wall (time.perf_counter): how long you sat there;
- CPU time (time.process_time): how long the processor actually worked
  for this script.

If the wall clock says 20 seconds and the CPU says 0.2, your script spent
almost all its time waiting. If both say 9, it was computing.

With diagnose=True it also draws both numbers as bars, on the same scale:

    Fetching: 20.2 s on the clock, 0.1 s of CPU work -> mostly WAITING
      clock  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄   20.2 s
      CPU    ▄                                   0.1 s

A long clock bar over a tiny CPU bar means waiting. Two bars of about the
same length mean computing.

CPU time only counts this process. Work done in other processes (step 4b)
doesn't show up here, so don't diagnose those runs with it.
"""
import sys
import time

BAR_WIDTH = 32  # characters for the longer of the two bars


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
            line += "\n" + bars(self.seconds, self.cpu_seconds)
        print(line)
        return False


def bars(wall, cpu, fancy=None):
    """Two lines: the clock and the CPU time as bars on the same scale."""
    if fancy is None:
        fancy = _can_print("▄")
    longest = max(wall, cpu)
    lines = []
    for name, seconds in (("clock", wall), ("CPU", cpu)):
        drawn = bar(seconds, longest, fancy)
        lines.append(f"  {name:<5}  {drawn:<{BAR_WIDTH}}  {seconds:5.1f} s")
    return "\n".join(lines)


def bar(seconds, longest, fancy=True):
    """A bar of up to BAR_WIDTH characters. Anything above zero stays visible.

    ▄ fills only the lower half of a line, so the clock and CPU bars don't
    touch in terminals that draw block characters edge to edge.
    """
    if seconds <= 0 or longest <= 0:
        return ""
    cells = max(1, round(seconds / longest * BAR_WIDTH))
    return ("▄" if fancy else "#") * cells


def _can_print(text):
    """False where the output can't show the block characters, e.g. a redirected window on Windows."""
    encoding = getattr(sys.stdout, "encoding", None) or "ascii"
    try:
        text.encode(encoding)
    except (UnicodeEncodeError, LookupError):
        return False
    return True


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
