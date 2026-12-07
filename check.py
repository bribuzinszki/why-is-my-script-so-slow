"""Check results.json: all 40 boards, all 1,000 postings, no duplicates?

Fast is only good if the results are still right. Run this after any
change that's meant to speed things up.

    python check.py
"""
import sys

from lab.results import check


def main():
    problems = check()
    if problems:
        print("Something's wrong with results.json:")
        for problem in problems:
            print("  " + problem)
        sys.exit(1)
    print("All good: 40 boards, 1,000 postings, no duplicates.")


if __name__ == "__main__":
    main()
