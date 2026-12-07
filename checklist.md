# Before you accept the fast version

Your AI assistant will happily make a script "faster". This checklist is for the minute after it does: read the new code with these questions before you run it on anything that matters.

## A prompt that gets you a better answer

Copy this, then paste your script and the numbers your stopwatch printed underneath.

```text
My Python script is too slow. Before you change anything:

1. Tell me which part is slow, and whether it's slow because it's WAITING
   (network, disk, other programs) or COMPUTING (the processor is busy).
   Explain how you can tell from the numbers below.
2. Then suggest the smallest change that helps, using concurrent.futures:
   threads for waiting, processes for computing.

Rules for the new code:
- A fixed, small number of workers, and say why you picked that number.
- If each request also needs heavy Python work (parsing), tell me where
  more threads stop helping, and what to do about that part.
- If a website answers 429 Too Many Requests, wait as long as its
  Retry-After header says, retry a few times, then report the failure.
- Workers must not write to the same file, list or dict. Collect the
  results and save once at the end, or explain the lock you use.
- Don't rely on results arriving in order.
- Anything that starts processes goes inside if __name__ == "__main__":
- Tell me how to check the results are the same as before, and how to
  measure the speed-up fairly.

My script:
[paste it here]

What my stopwatch printed:
[paste the clock time and CPU time here]
```

## The checklist

**1. Did it find the slow part before changing things?**
Wall clock much higher than CPU time means waiting. Both about the same means computing. If the answer doesn't mention either, ask.

**2. Did it pick the right tool?**
- Waiting: threads (`ThreadPoolExecutor`) or `asyncio`.
- Computing: processes (`ProcessPoolExecutor`).
- Threads for computing on standard Python: no gain (`step4a_score_threads.py`).

**3. How many workers, and why?**
Look for `max_workers=`. For websites, a handful is polite; 50 or 100 gets you blocked (step 5a). For processes, the default (one per core) is usually right. More threads only help while the stopwatch still says *waiting*: the Python work in each thread (reading, parsing) takes turns, so it sets a floor no number of threads can beat (`step3b_thread_ceiling.py`).

**4. What happens when a site says "slow down"?**
Look for handling of 429 and `Retry-After`, a limit on retries, and a clear message when a page still fails. Silently skipping a page is the worst option: the script looks fine and the results are incomplete.

**5. Do workers share anything they write to?**
A file, a list, a dict, a database row. If several workers write it, look for either "collect, then save once" or a `threading.Lock` around the read and the write together (step 5b).

**6. Does anything assume order?**
`as_completed` hands results back in the order they finish. If the output needs an order, sort it.

**7. What happens when one task fails?**
`future.result()` re-raises the worker's error. Is it caught, reported, and does the rest carry on?

**8. Is there a guard?**
Anything that starts processes must sit under `if __name__ == "__main__":` (step 5c). It works on Linux without one in older Python, then breaks on a Mac or Windows.

**9. Is it still right?**
Run your own check (here: `python check.py`). Same number of results, no duplicates, same scores as the slow version.

**10. Is it actually faster?**
Several runs, same computer, nothing heavy in the background, compare the median (`python bench.py`). One fast run proves nothing.

**11. Was there a simpler fix?**
Sometimes the best speed-up is doing less work: caching a page you already fetched, skipping postings you've already scored, checking each unique word once. Parallel code is one answer, not the only one.
