---
name: benchmark-checklist
description: "Examine a performance measurement before you report it or act on it: the limiter, the tuning, the limits, the errors, the repeats, the relevance, and if the work occurred. Use before you report a speedup, a regression, a throughput or a latency."
---

# Benchmark checklist

Use this when you make a performance number: a before and after of a change, a regression claim, a harness of the playbook `hillclimb`, or a choice of a library or a setting. Answer each question with evidence from a run, not with a guess from the code. The principle **Explain the Number** gives the short form.

For a fast estimate that the owner asked for, one run is enough. Still answer questions 4 and 7, and say that it is one run. A choice between options is never a fast estimate.

## Before the first run

- Write the claim that you expect to make, in the words of the report ("the export is 30 % faster at p50 on the data set of 60k rows"). The questions test that sentence.
- Read the measurement script. Record what it times, what it counts and what it ignores.
- Read the load average (`uptime`) and the core count (`nproc`). If the machine is busy, find what runs. If you cannot stop it, alternate the two sides so that both get the same noise, and say so in the report.

## The questions

1. **Why not double?** Name the limiter. Profile in a run that you do not report, because a profiler makes the work slower. Use the CPU of each process (`top`, `pidstat`), a runtime profiler (`node --cpu-prof`, `py-spy`, `perf`), I/O wait and syscall counts (`strace -c`). Then find the hot spot in the source. Examine the load generator too: if it is full first, you measured the load generator. If a change did not move the number, the limiter explains why.
2. **Was it tuned?** Run each side as production runs it: release builds, production flags and environment, batch and transaction settings, connection pools, caches as warm or cold as in production, the same versions and data. If one side runs on defaults, you compared settings, not implementations. A limiter that is a setting (a commit for each row, a debug build, a missing index) means that the side is not tuned. Tune it and measure again before you name a winner. If you cannot tune it, name no winner from that run.
3. **Did it go past a limit?** Do the arithmetic with `raspy-calc` where the plugin `calc` is installed; else write it in full. Compare bytes in each second with the disk and network bandwidth, operations in each second times the cost of one operation with the cores, and the time saved with the time of the changed piece. The removal of a piece that takes 10 % of the run makes the run at most about 11 % faster. A result past a limit measured something other than the work: a cache, an empty operation or a bug.
4. **Did it fail?** Count the failures and the responses that are not a success. Check that the outputs are correct, not only present. A refusal is often fast; a timeout and a retry are slow. If the script does not count errors, add the count.
5. **Does it repeat?** Run each side at least 5 times and alternate (A, B, A, B), so that warm caches, lazy starts and drift help neither side. Report the median and the range. A gap smaller than the spread between runs is no measurable difference. For a close result, use a rank-sum test or the statistics of the harness.
6. **Does it matter?** Beside a result for a small piece, measure the full path that a user waits on, with realistic data sizes and concurrency. Give the small result as a share of the whole. A helper that takes 1 % of a request makes the request at most 1 % faster.
7. **Did it occur?** Confirm that the work ran inside the timed region: the request got to the server, the rows were written, the bytes were read, and the code used the result. Lazy code (a generator that nothing reads, a promise that nothing awaits, a result that the runtime discards) and timeouts give numbers for work that did not occur.

## Report

- Give the verdict first: faster, slower, no measurable difference or inconclusive.
- Give the number with its unit, the run count, the range and the limiter. Example: "p50 41 ms to 33 ms, median of 7 runs for each side, range 32 to 35 ms after, limited by JSON parsing on one core." Where the plugin `calc` is installed, cite the receipt of the skill `calc` for each computed number; else show the arithmetic.
- The verdict is inconclusive when you claim a difference but cannot name the limiter, when one side ran with no tuning, or when you could not answer questions 4 and 7. Name the gap.
- Keep the description of a change to one primary number. Put the runs, the range and the limiter evidence in a linked file.

## Where it applies in the playbooks of the skill `raspy`

- The playbook `perf-issue`: examine the baseline before the plan, and each number after it.
- The playbook `hillclimb`: examine the harness before you freeze it. The frozen harness then prints the error count and the work count, so each keep-or-revert answers questions 4 and 7.
