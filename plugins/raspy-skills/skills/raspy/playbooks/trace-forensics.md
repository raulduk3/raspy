### Trace forensics

**You own the diagnosis from the artifact. Load it, shape it, find the cause, and map the cause to source.**

The capture is a fixed dataset. Read it. Do not run it again. For a live process, use the playbook `runtime-forensics`. Use generic tools: a trace parser for a cpuprofile or `.json.gz`, a text editor for a spindump, heap tools for a heapsnapshot.

1. Identify the format and load the artifact. Parse a large artifact in a subagent (the principle **Guard the Context Window**).
2. Put the artifact into sqlite before you read it: one row for each sample, frame or node.
3. Find the cause. Query for the frames with the most time and follow the call tree. For a leak, follow the retainer chain to a GC root. For a spindump, find the thread that is on-CPU or blocked, and its wait reason.
4. Map the hot frame to file, symbol and line with the symbols of the artifact. A frame with no source location is not a diagnosis. Resolve the symbols, or say that the artifact has none.
5. Diff a paired capture (before and after) when you have one. With none, call the finding the strongest hypothesis, not a confirmed cause.
6. Give a cited diagnosis. Make no fix unless the owner asks. Then use the playbook `bug-fix` or `perf-issue`.
7. Write one line: `throughput checkpoint: n/a, read-only forensics`.

**Reply:** the artifact and its format, the reduced finding, the source location, the artifact paths, and the result of a paired capture.
