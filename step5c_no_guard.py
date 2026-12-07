"""Step 5c: break it by leaving out the guard.

This script starts worker processes at the top level of the file, with no
`if __name__ == "__main__":` around it.

On Mac and Windows, a new process starts by running your file again from
the top. Here, "the top" starts more processes, which Python refuses, so
the workers crash and you get a wall of red text ending in
BrokenProcessPool. Read the first message in the red text: Python itself
tells you what's missing.

On Linux, Python 3.14 and later also re-run your file when they start a
process; older versions copied the running program instead, so the
mistake stayed hidden until the script ran on another computer. To make
it break the same way everywhere, this script asks for the Mac and
Windows way of starting processes ("spawn") explicitly.

Notice the line "This line runs in every process" printing more than
once: that's each worker re-running the file.

To keep it quick, it scores postings built right here, without the server.

    python step5c_no_guard.py
"""
import multiprocessing
import os
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool

from lab.data import make_postings
from lab.scoring import score_posting

print(f"This line runs in every process (process id {os.getpid()})")

postings = make_postings()[:200]
try:
    with ProcessPoolExecutor(max_workers=2, mp_context=multiprocessing.get_context("spawn")) as pool:
        scores = list(pool.map(score_posting, postings, chunksize=50))
    print(f"Scored {len(scores)} postings.")
except BrokenProcessPool:
    print("\nBrokenProcessPool: the worker processes crashed while starting.")
    print("The fix: put the code that starts processes inside")
    print('    if __name__ == "__main__":')
    print("as step 4b does.")
