"""Compare scripts fairly.

One run proves little: your laptop might have been busy, or a file was
cached the second time. So this runs each script several times, as a fresh
program each time, and reports the middle result (the median), which
ignores one lucky or unlucky run.

    python bench.py                                  # step 1 vs 3 vs 4b, 3 runs each (about 2 minutes)
    python bench.py step3_threads.py step4b_score_processes.py --runs 5

Fair comparisons: same computer, same data, nothing heavy running in the
background, and check that the results are still right (check.py).
"""
import argparse
import statistics
import subprocess
import sys
import time

DEFAULT_SCRIPTS = ["step1_slow.py", "step3_threads.py", "step4b_score_processes.py"]


def time_script(script):
    start = time.perf_counter()
    done = subprocess.run([sys.executable, script], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    seconds = time.perf_counter() - start
    if done.returncode != 0:
        sys.exit(f"{script} failed:\n{done.stderr}")
    return seconds


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scripts", nargs="*", default=DEFAULT_SCRIPTS)
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()

    medians = {}
    for script in args.scripts:
        runs = []
        for n in range(args.runs):
            print(f"{script}: run {n + 1} of {args.runs}...", end="\r", flush=True)
            runs.append(time_script(script))
        medians[script] = statistics.median(runs)
        spread = ", ".join(f"{r:.1f}" for r in runs)
        print(f"{script}: median {medians[script]:.1f} s   (runs: {spread})")

    baseline = args.scripts[0]
    print(f"\nCompared with {baseline}:")
    for script, median in medians.items():
        print(f"  {script:<32} {medians[baseline] / median:4.1f}x as fast")


if __name__ == "__main__":
    main()
