"""Scoring postings: pure computing, no waiting.

The check is deliberately heavy. It compares every word of a posting with
every keyword and accepts close spellings ("trainings", "onboard"), so a
thousand postings keep the processor busy for several seconds.
"""
import re
from difflib import SequenceMatcher

KEYWORDS = (
    "onboarding", "enablement", "learning", "education", "customer",
    "training", "curriculum", "academy", "adoption", "instructional",
)
SIMILAR_ENOUGH = 0.8


def _words(posting):
    return re.findall(r"[a-z]+", f"{posting['title']} {posting['description']}".lower())


def score_posting(posting):
    """Return which keywords a posting matches, allowing close spellings."""
    matched = set()
    for word in _words(posting):
        for keyword in KEYWORDS:
            if SequenceMatcher(None, word, keyword).ratio() >= SIMILAR_ENOUGH:
                matched.add(keyword)
    return {"id": posting["id"], "score": len(matched), "matched": sorted(matched)}


def print_top(postings, scores, n=3):
    by_id = {p["id"]: p for p in postings}
    best = sorted(scores, key=lambda s: (-s["score"], s["id"]))[:n]
    print(f"Top {n} matches:")
    for s in best:
        p = by_id[s["id"]]
        print(f"  {s['score']:>2}  {p['title']} at {p['company']} ({s['id']})")
