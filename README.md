# ![Why Is My Script So Slow?](images/header.png)

> [!NOTE]
> **Short on time?** My portfolio has a [five-minute preview of this lesson](https://bribuzinszki.github.io/why-is-my-script-so-slow.html) that runs in your browser, with nothing to download or install.

You built a script with your AI assistant. It works. It's also slow, so you ask the assistant to "make it faster".

Your assistant either goes ahead and does "make it faster", or it gives you some options for making it faster, and they're full of words like *threads*, *pools* and *workers*. Now it wants you to decide which approach to take.

But you have no idea how to decide on the approach, or how to check whether the architecture that was built was the right choice. Is your script now actually faster? Did anything break in the process?

This hands-on lesson of about 45 minutes helps you evaluate your situation and make that decision. You'll find out *why* a script is slow before you speed it up, choose between threads and processes, break the fast version on purpose in three common ways, and learn what to check before you accept the parallel code your assistant writes.

Everything runs on your own computer. No internet after the download, no installs, no accounts, no cost. Just Python 3.9 or newer.

## Who it's for

People who build with AI assistants but might not be fluent in reading or writing code. You can run a Python script from a terminal. You've never had to think about threads or processes, until a script took so long that you started to.

## What you'll be able to do

1. Tell whether a slow script is **waiting** or **computing**, by comparing clock time with CPU time.
2. Pick **threads for waiting** and **processes for computing**, explain why threads don't speed up computing on standard Python, and see **where adding threads stops helping**.
3. Spot three ways parallel code goes wrong: **asking a site too much at once**, **workers overwriting each other's saves**, and **processes that crash without the guard**.
4. Compare two versions **fairly**: several runs, the median, and a check that the results are still right.
5. Ask your AI assistant for a faster version **and review what it gives you**.

## Get started

**1. Download the lesson.** At the top of this page on GitHub, click the green **Code** button, then **Download ZIP**. Unzip the file if your computer didn't already. (If you use git, you can clone the repository instead.)

**2. Open a terminal inside the lesson folder.** Pick whichever fits you:

- **VS Code or Cursor:** **File → Open Folder**, choose the lesson folder, then **Terminal → New Terminal**.
- **Mac:** open the Terminal app, type `cd ` (with a space after it), drag the lesson folder into the Terminal window, and press Enter.
- **Windows:** open the lesson folder in File Explorer, click the address bar at the top, type `powershell`, and press Enter.

**3. Check your Python.** Run this command in your terminal: type it, or copy and paste it, then press Enter. (To copy it on GitHub, hover over the box below and click the copy icon on its right.)

```bash
python3 --version
```

![Animation: in a terminal, python3 --version is typed after the prompt and the Enter key is pressed. The terminal answers with Python 3.12.4, then shows a new prompt.](images/run-a-command.svg)

Your terminal may look a little different, but it works the same way. Every command in this lesson runs like this one.

On Windows, type `python` or `py` instead of `python3`, here and in every command below.

You need 3.9 or newer. If you see an error or an older number, install Python from [python.org](https://www.python.org/downloads/) first.

Keep this terminal open: you'll run every step from it.

Each step script starts a small fake job-board server in the background, so nothing goes out to the internet. The boards, companies and postings are all made up, and they come out the same on every computer.

Side note:
The fake server runs on your computer at port 8471. It is set in `lab/server.py`. If for some reason that port on your computer is already taken, you will see the following message:
"Another program is already using port 8471". If that happens, choose any other number between 1024 and 65535. For example 9123:

```bash
LAB_PORT=9123 python3 step1_slow.py
```

On Windows (PowerShell):

```powershell
$env:LAB_PORT=9123; python step1_slow.py
```

---

## Step 0: The slow script

You are an Enablement Expert and job hunting, so you built yourself a job radar: a Python script that reads job boards and scores the postings against what you're looking for. The first version read the boards one at a time. A full run took around three hours for 1,700 sources.

Simplified, the first version worked like this:

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "Source Sans Pro, Helvetica, Arial, sans-serif", "primaryColor": "#ffffff", "primaryTextColor": "#3c3b3b", "primaryBorderColor": "#c9c9c9", "lineColor": "#6e6e6e", "clusterBkg": "#f6f6f6", "clusterBorder": "#c9c9c9", "titleColor": "#6e6e6e", "edgeLabelBackground": "#f6f6f6"}}}%%
flowchart LR
    subgraph radar ["SIMPLIFIED"]
        direction LR
        A["<b>1. A list of sources</b><br/>about 1,700 company career<br/>pages and job sites"] --> B["<b>2. Read each source</b><br/>ask the website, wait for<br/>the answer, read it"]
        B -.->|"then the next source,<br/>about 1,700 times"| B
        B --> C["<b>3. Check every posting</b><br/>duplicates, already seen,<br/>kind of role, age, location"]
        C --> D["<b>4. Save the matches</b><br/>short cards on your radar page"]
    end
    classDef step fill:#ffffff,stroke:#c9c9c9,stroke-width:1px,color:#3c3b3b
    classDef loop fill:#ffffff,stroke:#277166,stroke-width:2px,color:#3c3b3b
    class A,C,D step
    class B loop
    linkStyle 1 stroke:#277166,stroke-width:2px
```

You might agree that a three-hour run time was anything but ideal. Let's try to "make it faster".

The first step towards the fix is knowing *what kind of slow* your script is. You might think the radar was busy for those three hours. It wasn't: it was mostly idle, waiting for websites to answer, which is a different problem from a script that's busy computing.

This lesson helps you speed up your script by going through the steps with a fake job-board server on your own computer. It's a scaled-down version of the radar: 40 made-up boards instead of 1,700, with 1,000 made-up postings between them, the same on every run. You'll see every step in minutes instead of hours and can directly compare and see the effects of your fixes.

## Step 1: Measure the slow script

Before you change anything, find out how slow the script is. Run it and note the times it prints: you'll compare every later step against them.

```bash
python3 step1_slow.py
```

It reads 40 job boards one at a time, scores all 1,000 postings one at a time, and saves them to `results.json`. A stopwatch prints two clocks for each part. On my M4 Mac:

```text
Fetching: 20.2 s on the clock, 0.1 s of CPU work -> mostly WAITING
  clock  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄   20.2 s
  CPU    ▄                                   0.1 s
Scoring: 7.4 s on the clock, 7.4 s of CPU work -> mostly COMPUTING
  clock  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄    7.4 s
  CPU    ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄    7.4 s
```

Your numbers will differ. The *pattern* won't.

## Step 2: Waiting or computing?

Now look at what step 1 printed. Each part was timed with two clocks, and the gap between them tells you whether the script was waiting or computing:

- **The clock on the wall:** how long you sat there.
- **CPU time:** how long the processor actually worked for your script.

Fetching took 20 seconds, and the processor worked for 0.1 of them. The rest was waiting for each board to answer. Scoring took 7.4 seconds, and the processor worked for all 7.4.

The two bars under each line show the same numbers at a glance. A long clock bar over a tiny CPU bar means waiting. Two bars of about the same length mean computing.

| | The script is... | What helps |
|---|---|---|
| **Waiting** (websites, calls to an AI model, files, databases, other programs) | idle, until an answer comes | doing the waiting **side by side**: threads |
| **Computing** (parsing, scoring, resizing images, maths) | busy the whole time | more processor cores at once: **processes** |

## Try it outside of the Lab

The stopwatch that printed the two lines in step 1 is in [`lab/timing.py`](lab/timing.py), and it isn't tied to this lab. You can use it on your own scripts too, even if you don't know which part is the slow one. Copy `timing.py` into the same folder as your script, then ask your assistant:

> Use `measure` from timing.py to time each main part of my script separately, with `diagnose=True`. Give each part a short name. Don't change anything else.

Run your script again. Each part now prints a line like the ones in step 1, so you can see which part takes the time, and whether it's waiting or computing. It's the fastest way to stop guessing.

What your assistant adds should look like this, once for each part:

```python
from timing import measure

with measure("Loading the data", diagnose=True):
    load_data()  # everything indented under "with" gets timed
```

Inside `measure`, two functions from Python's built-in `time` module read the two clocks:

- `time.perf_counter()` reads the clock on the wall.
- `time.process_time()` reads the CPU time.

`measure` reads both when a part starts and again when it ends, then prints the differences. You never call these two yourself: `measure` does it for you.

This isn't the only way to measure a script, just the one we picked for this lesson. It works the same on Mac, Windows and Linux, times each part separately, and prints the two numbers you've just learned to read.

## Step 3: Threads for waiting

Fetching is waiting, so the fix is threads. A **thread** is one line of work inside your running script. The slow script has just one: it asks for a board, waits for the answer, and only then asks for the next. With several threads, one can wait for its board while the others send their requests.

This step uses 8 threads:

```bash
python3 step3_threads.py
```

```text
Fetching: 2.9 s on the clock, 0.1 s of CPU work -> mostly WAITING
  clock  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄    2.9 s
  CPU    ▄                                   0.1 s
```

With 8 threads, they overlap, and 20 seconds become 3. At this point, it is important to emphasize that threads overlap the *waiting*, not the Python work. Sending a request and reading the answer needs Python's lock, the GIL. This lock is like a permission that a thread has to acquire for computing and only one thread can hold it at a time. So the Python work takes turns, one thread after another. A thread that's waiting for its board doesn't need the lock, so all of them can wait at once.

Side by side doesn't mean all at the same moment, though. Here are 4 threads, each fetching two boards:

![A schematic timeline of 4 threads, each fetching two boards. The teal waits for boards overlap across all four threads. The blue Python work, sending a request and reading the answer, never overlaps: the lane at the bottom shows only one thread holding Python's lock at any moment. Threads whose turn hasn't come yet wait for the lock, shown striped. While all four wait for their boards, the lock sits free.](images/threads-and-the-lock.png)

Open [`step3_threads.py`](step3_threads.py) and compare it with step 1. In the code, you set the number of threads with `max_workers` (near the top: `WORKERS = 8`). That's because threads that take their tasks from a list like this are called **workers**: each one takes the next board, fetches it, and comes back for another. The group of workers is a **pool**, so `ThreadPoolExecutor(max_workers=8)` is a pool of 8 threads. Those are the threads, workers and pools your assistant talked about at the start of this page.

The fixed version does four things your assistant often leaves out: **a modest number of workers**, **waiting as long as the site asks** (its `Retry-After` header) before trying again, **one place that saves** the results, and **sorting**, because results come back in the order they finish.

> **>_ Where more threads stop helping**
>
> Because the Python work takes turns, however many threads you add, a script can't get faster than its total Python work.
>
> In a test on my laptop, 40 boards that each wait half a second took 0.5 s with 40 threads. With 0.05 s of parsing per board, 2 s in total, 40 threads took 2.4 s. In the lab's fetching, that floor is only 0.1 s, so the limit real sites put on how much you may ask at once stops you first. A script that parses big pages can hit the floor sooner. That's why the stopwatch comes back after every change: once CPU time is close to the clock time, more threads won't help.
>
> To run that test yourself: `python3 step3b_thread_ceiling.py`

Scoring is still 7.4 seconds. Threads didn't touch this number, and we will see further down why.

## Step 4: Computing needs processes

Scoring is computing: every word of every posting gets compared with ten keywords, allowing close spellings. Threads worked so well for fetching that it's tempting to try them here too, so this script scores the same postings twice, one at a time and then with 8 threads:

```bash
python3 step4a_score_threads.py
```

```text
One at a time: 7.5 s on the clock, 7.5 s of CPU work -> mostly COMPUTING
  clock  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄    7.5 s
  CPU    ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄    7.5 s
8 threads: 7.5 s on the clock, 7.5 s of CPU work -> mostly COMPUTING
  clock  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄    7.5 s
  CPU    ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄    7.5 s
Speed-up from threads: 1.0x
```

Eight threads, and no gain, but this is no surprise. You might remember the GIL, the lock that a thread has to acquire for computing. A waiting thread lets go of that permission to hand it over to another thread while it is idle. A computing thread never waits, so the threads take turns.

> If CPU time comes out slightly higher than the clock time, that's the cost of the threads taking turns: switching between them is extra work.

If threads can't speed things up for you anymore, processes might. Processes are separate copies of Python, and each holds its own lock, so they really do work side by side. The code looks almost the same as in step 3. Only the workers change: `ProcessPoolExecutor()` is a pool whose workers are processes, by default one per processor core:

```bash
python3 step4b_score_processes.py
```

```text
Fetching: 2.9 s on the clock, 0.1 s of CPU work -> mostly WAITING
  clock  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄    2.9 s
  CPU    ▄                                   0.1 s
Scoring: 1.4 s on the clock
```

Here are 4 threads and 4 processes scoring the same postings, on the same clock:

![A schematic comparison on one time axis. Top: 4 threads score postings while sharing one lock. Scoring never waits, so the lock is never free: the threads take turns, each spending most of its time striped, waiting for the lock. Bottom: 4 processes, each with its own lock. After a short start-up to copy the postings over, all four compute at the same time and finish in about a quarter of the time.](images/processes-4-locks.png)

In [`step4b_score_processes.py`](step4b_score_processes.py), look for three things:

- `ProcessPoolExecutor()` starts one worker per core by default;
- `chunksize=50` sends postings in batches, because handing work to another process has a small cost each time;
- `if __name__ == "__main__":` guards everything (step 5c shows why).

Processes aren't free: each one takes a moment to start and needs its own memory, and the data has to be copied over to it. For a job that only takes a second or two, they can make things actually slower. Make sure to measure.

> **A footnote for the curious:** Python 3.13 and newer can be installed as a special *free-threaded* build without the GIL, where threads can compute side by side. Standard Python, the one most people have, still has the GIL. If you're on a free-threaded build, `step4a_score_threads.py` adds a note saying so at the end of its output.

## Step 5: Break it on purpose

Fast code that's wrong is worse than slow code that's right. These three mistakes show up in AI-written code all the time, because each one works fine in a quick test.

### 5a: Too many workers

More threads aren't always better: real sites limit how much you may ask at once. The lab's fake server serves 10 requests at a time and answers the rest with *429 Too Many Requests*, like a real site would. This script uses 50 threads, with no retries:

```bash
python3 step5a_too_many_workers.py
```

```text
Fetching: 0.7 s on the clock
Got 10 boards. 30 said 429 Too Many Requests:
  b10, b12, b13, b14, b15, b16, b17, b18, ...
```

Here are the same 40 boards with 1, 8 and 50 threads, on the same clock:

![The same 40 job boards fetched three ways, on one time axis. 1 thread: 20.2 seconds, all 40 boards. 8 threads: 2.9 seconds, all 40 boards. 50 threads: 0.7 seconds, but the server refused 30 requests with 429 Too Many Requests, so only 10 of the 40 boards arrived.](images/threads-1-8-50.png)

8 threads fetch all 40 boards in about 3 seconds. With 50, the run is even quicker and three quarters of the data is missing. A script that skips the refused boards without saying so looks fine and gives you wrong results. Some real sites will also block you for a while.

**Fix:** a modest number of workers, plus waiting and retrying as the site asks (its `Retry-After` header). That's what `step3_threads.py` does, with 8 workers and `fetch_politely`.

### 5b: Two workers, one file

```bash
python3 step5b_shared_file.py
python3 check.py
```

Every worker saves as it goes: it reads `results.json`, adds its board and writes the file back. When two workers read at the same moment, each one adds its board to its own copy, and whichever writes last wins. No error, no warning: boards just go missing. Run it twice, and different boards go missing each time. That's what makes this bug so hard to catch.

(To make the gap visible on every run, the lab adds a pause of 10 milliseconds between reading and writing. On a real disk the gap is smaller, so the bug shows up less often, which is worse.)

**Fix:** workers hand their results back, and one place saves once (step 3). A `threading.Lock` around the read *and* the write also works, but then the workers queue for the file.

Run `python3 step3_threads.py` afterwards to get a complete `results.json` back.

### 5c: No guard

```bash
python3 step5c_no_guard.py
```

On Mac and Windows, a new process starts by running your file again from the top. If the top of the file starts processes, every worker tries to start its own, Python refuses, and you get a wall of red ending in `BrokenProcessPool`. You'll see the line *"This line runs in every process"* print once per process. That's the re-run happening.

On Linux, Python 3.14 and newer also re-run your file when they start a process. Older versions didn't, so this mistake used to stay hidden until the script ran on someone else's computer.

**Fix:** put the code that starts processes under `if __name__ == "__main__":`, as `step4b_score_processes.py` does.

## Step 6: Ask your assistant, then review

Take a slow script of your own, or `step1_slow.py`, and ask your AI assistant to speed it up. [`checklist.md`](checklist.md) has a prompt that gets you a better first answer, and 11 questions to read the new code with. Most of them are the mistakes from step 5.

Then check two things yourself:

```bash
python3 check.py     # is it still right?
python3 bench.py     # is it really faster?
```

`bench.py` runs each script three times, as a fresh program each time, and compares the medians (about 2 minutes). One run proves little: your laptop might have been busy, or something was cached. On my M4 Mac:

```text
step1_slow.py: median 27.9 s   (runs: 27.9, 27.9, 27.9)
step3_threads.py: median 10.8 s   (runs: 10.7, 10.8, 10.8)
step4b_score_processes.py: median 4.4 s   (runs: 4.4, 4.4, 4.4)

Compared with step1_slow.py:
  step1_slow.py                     1.0x as fast
  step3_threads.py                  2.6x as fast
  step4b_score_processes.py         6.3x as fast
```

### What the lab kept simple

The lab kept a few things simple, so you could see each idea clearly. Your own script won't:

| In the lab | With your own script |
|---|---|
| 40 boards, so a run takes seconds. | A full run can take hours. Measure on a small sample instead, say 50 sources out of 1,700: ask your assistant for a setting that limits how many sources one run reads. |
| Every board answers after 0.3 to 0.7 seconds, on every run. | Real sites are faster on some days than others, so your numbers wobble more. Run each version several times and compare the medians. |
| The server tells you its limit: 10 requests at once, then *429* with *Retry-After*. | Many sites don't publish a limit. Some answer 429, some get slower, some block you without saying so. Look for limits in the site's terms or API documentation, start with a few workers, and count what comes back. |
| `check.py` knows the right answer: 40 boards, 1,000 postings. | Nothing knows it for you. Run the slow version once on your sample and keep a copy of what it saved. The fast version must find the same: same number of results, same items. Your assistant can write you a small check that compares the two. |

`bench.py` works on your own scripts too. Copy it into the same folder as your scripts and name both versions:

```bash
python3 bench.py my_radar.py my_radar_fast.py
```

It runs each version three times, and every run asks the real websites again, so use your small sample here too.

## What to take away

- **Measure first.** Clock time against CPU time tells you whether you're waiting or computing.
- **Waiting → threads. Computing → processes.**
- **Keep it polite and safe:** few workers, respect "slow down", one place writes, sort if order matters, guard your processes.
- **Check it's still right, then check it's faster.** In that order.
- **The cheapest speed-up is often less work:** skip what you've already done, before you do the rest in parallel.

## What's in the repo

| File | What it is |
|---|---|
| `step1_slow.py` | the slow version: one at a time |
| `step3_threads.py` | threads for fetching |
| `step3b_thread_ceiling.py` | optional: where more threads stop helping |
| `step4a_score_threads.py` | threads for scoring: no gain |
| `step4b_score_processes.py` | the fast version: threads for waiting, processes for computing |
| `step5a_too_many_workers.py` | break it: blocked by the site |
| `step5b_shared_file.py` | break it: lost saves |
| `step5c_no_guard.py` | break it: no `__main__` guard |
| `check.py` | are all 40 boards and 1,000 postings there? |
| `bench.py` | fair comparison: several runs, median |
| `checklist.md` | prompt and review checklist for AI-written parallel code |
| `lab/` | the fake server, client, scoring, stopwatch and saving |
| `tests/` | `python3 -m unittest` |

Only Python's standard library is used. Tested on Python 3.9 and 3.15 on macOS.

## Licence

Code: [MIT](LICENSE). Lesson text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
