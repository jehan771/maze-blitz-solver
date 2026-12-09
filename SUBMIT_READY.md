# SUBMIT_READY — maze-blitz-solver

- **Bounty:** `u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142`
  ("64-Maze Blitz: Fastest Python Solver Wins"), pot $2, paid 3, deadline
  15 Des 2026 08:00 WIB. Metric-based: fastest total CPU time wins.
- **Entry dir:** `~/workspace/makefun/new-bounty-watch/sweep-20261209-1122/entries/maze-blitz-solver/`
- **Suggested repo:** `jehan771/maze-blitz-solver` (GitHub owner **jehan771**;
  README badges already use jehan771, never tomselliott)
- **Status: SIAP SUBMIT** (parent: push + bundle + submit). Builder did NOT
  submit and did NOT push GitHub.

## Files (3 files, 10,600 bytes — well under the 1 MiB repo cap)

- `main.py` (6,242 bytes, 186 lines) — the solver, written fresh in 3
  messages in this session from the algorithm description; no kit starter
  was copied (this kit ships no starter entrypoint).
- `README.md` — 3 make.fun badges as links (competition / rank / reward,
  owner jehan771) + About + algorithm + local benchmarks.
- `LICENSE` — MIT, SPDX-License-Identifier: MIT.

## Algorithm (final, frozen as V6)

Per maze, adaptive hybrid of two exact BFS engines:

1. **Bit-parallel BFS.** Whole grid as one Python integer (one bit per
   cell, rows joined by a single zero separator bit). One BFS layer is
   `new = ((f>>1)|(f<<1)|(f>>W)|(f<<W)) & open & ~seen`, W = C+1.
   Separator bits are zero in `open`, so no shift can wrap across a row
   edge. Very fast while the frontier is wide (~5 us/layer on 120x120).
2. **Flat BFS.** Layer-by-layer over a padded bytearray grid; visited cells
   are stamped as `#` inside the grid itself, so a neighbour test is one
   byte compare (~0.15–0.3 us/cell). Wins on corridor-like mazes.
3. **Switch rule.** Every 16 layers, count newly reached cells
   (`seen.bit_count()`); if two consecutive windows add fewer than
   `max(32, cells // 170)` cells, the maze is corridor-like and restarts
   with the flat BFS. The switch changes speed only, never the answer.

I/O contract (verified): reads the single `/input/<id>.in`, writes
`/output/<id>.out`. Falls back to stdin/stdout only when no `/input` case
file exists (the listing's free-sample check). Also accepts explicit
`main.py <in> <out>` paths for local testing. Stdlib only, no network,
deterministic output.

## Benchmarks — v1 vs final (LOCAL BENCHMARK, not final; median CPU, in-process)

v1 = plain flat BFS with a separate `seen` array (reference-style).
Final = V6 hybrid above. Machine: this VM, Python 3.12 (grader runs 3.13
and is ~4x slower than a fast laptop — treat numbers as relative).

| case | cells | v1 | final | speedup |
| --- | --- | --- | --- | --- |
| 64 open 120x120 mazes | 921,600 | 201.6 ms | 28.2 ms | 7.1x |
| 40 mixed mazes (practice-like) | 236,407 | 30.5 ms | 17.3 ms | 1.8x |
| 39 serpentine/spiral corridors | 210,985 | 34.9 ms | 32.8 ms | 1.1x |
| 26 pocket mazes (mostly unreachable) | 198,575 | 20.3 ms | 2.8 ms | 7.3x |
| 37 dense random walls (p=0.42) | 218,807 | 11.7 ms | 6.4 ms | 1.8x |
| 64 small mazes (2–40) | ~40k | 3.7 ms | 1.4 ms | 2.6x |
| kit practice test (40 mazes, 212k cells) | 215,446 | 45.6 ms | 12.5 ms | 3.7x |

Intermediate step (for the record): flat BFS with in-grid visited marking
(v1d) alone reached 116.8 / 27.9 / 27.3 / 12.0 / 7.7 / 28.5 ms on the same
cases; the hybrid adds the bitset win on open/dense mazes. Switch tuning
stopped after v6/v7/v8 all landed within 0.2% of each other (noise floor of
this shared-CPU VM) — 2 consecutive no-improvement iterations.

End-to-end subprocess (wall, incl. ~28 ms Python startup on this VM):
ex1-brief 27.8 ms, ex2-edges 27.9 ms, p1-practice 41.0 ms best / 41.9 ms
median. Reference program took 0.19–0.22 s wall on the practice test on the
grader; our solve is ~12.5 ms CPU locally. Board context (dev scores
visible, computation method unknown — do NOT treat as rank): best visible
18,800 us, then 32,900 us, 43,800 us.

## Correctness

- **1,660 random mazes, 0 mismatches** vs an independent plain-BFS
  reference (tuple-based deque BFS, written separately): 1,360 mazes across
  11 generator kinds x 13 sizes (2x2 … 120x120, incl. 2x120 / 120x2) +
  300 mixed random mazes.
- **7 hand-built edge cases pass:** S adjacent E (=1), diagonal-only
  adjacency (=-1), E before S in reading order, both boxed in (=-1),
  1x120 corridor (=119), vertical corridor (=3).
- **All 3 kit examples byte-identical** to reference outputs
  (ex1-brief, ex2-edges, p1-practice).
- **Determinism:** 3 runs on p1-practice, byte-identical, sha256
  `71477384978be29eb770da4c461efc3e088be4ad4b8cfcf779242c3f66feb0ae`.
- **Grader-style I/O verified** via bind-mount (`/input` + `/output`):
  output byte-identical to reference. Free-sample check
  (`python3 main.py < sample.txt | python3 check_sample.py`) prints
  "Sample passed."

## Kit check (`makefun check --kit . --repo <entry> --worktree`, 9 Des ~11:37 WIB)

- **6 passed:** competition_open, snapshot, license_osi, entrypoint
  (main.py → python3.13), entry_size, entry_source.
- **1 failed (expected placeholder, parent bundles):** transcripts_present —
  no transcripts uploaded yet. All other transcript checks skipped for the
  same reason.
- **5 at-submission checks** (need parent's push/submit): repo_public,
  repo_owner, repo_created_after_open, commit_in_repo, duplicate_snapshot.
- **grade-local could NOT run locally:** this machine has Python 3.12 only
  (no `python3.13` on PATH) and no Docker, and the process driver requires
  python3.13. The server dev grade will run on submit; the entry was
  verified instead with Python 3.12 through the exact grader file contract
  (see above). Code uses only stdlib features present in 3.13
  (`int.bit_count()` needs 3.10+).

## Run-record notes for parent (submit)

- Prompt verbatim = the sweep task instruction for this builder (watch
  sweep-20261209-1122, group C, maze-blitz).
- Prompt-origin: handed-off (from parent orchestrator / sweep coordinator).
- `--mcp none`
- `--harness Muse --harness-version 1.3 --provider ipnext
  --model ipnext/avocado-5.17-v2 --effort default`
- `--keypair ~/workspace/makefun/makefun-keypair.json` (escrow open).
- Build started after the competition opened (open 2026-12-09T04:14:14Z;
  build ~04:26 UTC). No repo created yet — parent creates
  `jehan771/maze-blitz-solver` after the open (satisfies
  repo_created_after_open) and pushes these 3 files.
- Bench/support files (NOT part of the entry) live in
  `~/workspace/makefun/new-bounty-watch/sweep-20261209-1122/work/maze-blitz/bench/`
  (generators, reference solver, variants v1–v8, benchmark + trace scripts).
