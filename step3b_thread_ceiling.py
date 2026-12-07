"""Step 3b (optional): where more threads stop helping.

Threads overlap the WAITING. They don't overlap the Python work: reading
and parsing each answer needs Python's lock (the GIL), so that part takes
turns, one thread at a time.

This script fakes 40 boards without the server, so nothing limits it:
each one waits 0.5 s (like a website answering), then parses for a while
(like reading a big page). It runs twice:

- with no parsing: more threads keep helping, down to about 0.5 s;
- with 0.05 s of parsing per board (2 s in total): no number of threads
  gets below those 2 s, because the parsing takes turns.

The lesson for your own script: after adding threads, run the stopwatch
again. If CPU time is now close to the clock time, more threads won't
help. Parse with processes (step 4b), or do less work.

    python step3b_thread_ceiling.py
"""
import time
from concurrent.futures import ThreadPoolExecutor

BOARDS = 40
WAIT = 0.5


def parse(seconds):
    """Keep the processor busy for this thread's share of the work."""
    end = time.thread_time() + seconds
    while time.thread_time() < end:
        pass


def board(parsing):
    time.sleep(WAIT)  # waiting: the thread lets go of the lock
    parse(parsing)    # computing: the threads take turns


def run(parsing, workers):
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(board, [parsing] * BOARDS))
    return time.perf_counter() - start


def main():
    for parsing in (0.0, 0.05):
        total = parsing * BOARDS
        print(f"\nEach board waits {WAIT} s, then parses for {parsing} s ({total:.1f} s of parsing in total):")
        for workers in (1, 8, 40):
            print(f"  {workers:>2} threads: {run(parsing, workers):5.2f} s")
    print("\nWith parsing, 40 threads can't beat the 2 s of parsing: that part takes turns.")


if __name__ == "__main__":
    main()
