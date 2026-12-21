---
name: benchmark-checklist
description: Vet a performance measurement (limiter, tuning, limits, errors, repeatability, relevance, and whether the work happened) before you report or act on it; use whenever you run a benchmark or report a speedup, regression, launch time or test-suite timing you measured.
disable-model-invocation: true
---

# Benchmark checklist

Use this when you produce a performance number: a PR's before and after, a regression claim, a hillclimb harness, a launch time, a test-suite timing, or a library or configuration choice. Answer each question with evidence from a run, not with a guess about the code.

If the user asked for a quick ballpark, one run is enough. Still check questions 4 and 7, and say that it is one run. Skip the rest unless that run looks wrong. A choice between options is never a ballpark.

## Before you run anything

- Write down the claim that you expect to make, in the words you would ship. Example: "export is 30% faster at p50 on the 60k-row dataset". The questions test that sentence.
- Read the measurement script. Note what it times, what it counts and what it ignores.
- Check the load average (`uptime`) and the core count (`sysctl -n hw.ncpu` on macOS, `nproc` on Linux). If the machine is busy, find out what is running. If you cannot stop it, interleave the two sides so that both see the same noise, and say so in the report.

## The questions

1. **Why not double?** Name the limiter. Profile in a run that you do not report, because profilers and tracers slow the work down. Use CPU per process (`top`, `pidstat`), a runtime profiler (`node --cpu-prof`, `py-spy`, `perf`, Instruments or `xctrace` on Apple platforms, the Android Studio profiler or Perfetto on Android), I/O wait, and syscall counts (`strace -c` on Linux). Then map the hot spot to source. Watch the load generator too. If it saturates first, you measured the load generator. If a change did not move the number, the limiter explains why. Find the limiter before you call the change useless.
2. **Was it tuned?** Run every side the way production runs it: release builds, production flags and environment, batching and transaction settings, connection pools, caches as warm or as cold as production sees them, and the same versions and data. If one side runs on defaults, you compared configurations, not implementations. A limiter that is a setting (a commit per row, a debug build, a missing index) means that side is untuned. Tune it and measure again before you pick a winner. If you cannot tune it, do not pick a winner from that run. When the user chooses what to adopt, narrowing the claim to "the code as it ships today" does not fix this, because they adopt the option, not today's settings.
3. **Did it break limits?** Do the arithmetic. Compare bytes per second with disk and network bandwidth. Compare operations per second times cost per operation with your cores. Compare the time saved with the time that the changed piece took. Removing a piece that takes 10% of the run can make the run at most about 11% faster. A result past a limit measured something other than the work, such as a cache, a no-op or a bug.
4. **Did it error?** Count failures and non-success responses. Check that the outputs are correct, not only present. Rejections are often fast. Timeouts and retries are slow. If the script does not count errors, add the count.
5. **Does it reproduce?** Run each side at least 5 times, alternating (A, B, A, B, and so on), so that warmup, lazy initialization, caches and drift favor neither side. Report the median and the range. A gap smaller than the run-to-run variation is no measurable difference. When the call is close, use a rank-sum test or the harness's own statistics.
6. **Does it matter?** Next to any micro result, measure the end-to-end path that a user waits on, with realistic data sizes and concurrency. Report the micro result as a share of the whole. A helper that takes 1% of a request can make the request at most 1% faster, however fast the helper gets.
7. **Did it even happen?** Confirm that the work ran inside the timed region: the request reached the server, the rows were written, the bytes were read, and the code used the result. Lazy code (generators that nobody iterates, promises that nobody awaits, results that the compiler or JIT can discard) and timeouts produce numbers for work that never happened.

## Report

- Lead with the verdict: faster, slower, no measurable difference, or inconclusive.
- Give the number with its unit, the run count, the range and the limiter. Example: "p50 41 ms → 33 ms, median of 7 runs per side, range 32 to 35 ms after, bound by JSON parsing on one core."
- Call the verdict inconclusive in each of these cases, and name the gap:
  - You claim a difference but cannot name the limiter.
  - A side ran untuned.
  - You could not check questions 4 and 7.
- Keep a PR body to one primary number. Put the runs, the range and the limiter evidence in a linked artifact or notes file, in the project's evidence location (its `ALEGRESTACK.md`).

## Other performance material

- Before the **perf-issue** playbook (`$ALEGRESTACK/playbooks/perf-issue.md`) plans from its baseline, vet that baseline with this checklist. Vet every number after that too.
- Before the **hillclimb** playbook (`$ALEGRESTACK/playbooks/hillclimb.md`) freezes its harness, vet the harness with this checklist. The frozen harness then prints error and work counts, so each keep-or-revert decision checks questions 4 and 7 for free.
- The principle behind this checklist is `$ALEGRESTACK/principles/explain-the-number.md`.

Adapted from PStack (Lauren Tan, MIT): skills/benchmark-checklist. See LICENSES/pstack.txt.
