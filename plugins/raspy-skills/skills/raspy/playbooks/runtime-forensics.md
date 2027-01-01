### Runtime forensics

**You own the diagnosis. Instrument the live process. Do not make a theory from source.** The result is a cited diagnosis, not a fix.

1. Capture a real artifact on the real surface: a CPU profile for a process that spins, a heap snapshot for a leak, a CDP trace for a visual fault. Use the skill `run` or the tools of the client.
2. Reduce it to the cause: the hot function, the retainer chain from the leaked object to a GC root, or the loop that runs with no input. Parse a large artifact in a subagent (the principle **Guard the Context Window**).
3. Prove the mechanism. Inject instrumentation into the live process (CDP eval), or patch the live code with no reload.
4. Map the finding to source: file, symbol, and the line that allocates or schedules.
5. Write one line: `throughput checkpoint: n/a, read-only forensics`.

**Reply:** the signal, the reduced finding, the proof of the mechanism, the source location, the artifact paths. Make no fix unless the owner asks. Then use the playbook `bug-fix` or `perf-issue`.
