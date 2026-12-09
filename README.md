# maze-blitz-solver

[![64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/jehan771/maze-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/jehan771/maze-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

## About

Fast exact shortest-path solver for the
[64-Maze Blitz](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
bounty on make.fun: given a batch of up to 64 grid mazes, write the minimum
number of 4-directional steps from `S` to `E` per maze (`-1` if unreachable),
all under 0.75 seconds per test.

## How it works

Two exact BFS engines, chosen per maze by a cheap online signal:

- **Bit-parallel BFS.** The whole grid is one Python integer — one bit per
  cell, rows joined by a zero separator bit — so a full BFS layer is a
  handful of big-int shifts and ANDs. Very fast while the frontier is wide.
- **Flat BFS.** A plain layer-by-layer search over a padded bytearray grid,
  with visited cells stamped as `#` in the grid itself, so a neighbour test
  is a single byte compare. Wins on corridor-like mazes, where a one-cell
  frontier would still pay a full big-int layer per step.

Every 16 layers the solver checks how many new cells the bitset reached; if
two windows in a row add fewer than `max(32, cells // 170)` cells, the maze
is corridor-like and restarts with the flat BFS. The switch only changes
speed, never the answer: both engines are exact BFS.

## Run

```sh
python3 main.py            # grading mode: reads /input/<id>.in, writes /output/<id>.out
python3 main.py in.txt out.txt   # local testing with explicit paths
python3 main.py < sample.txt     # free-sample check (stdin/stdout)
```

Standard library only, no network, deterministic output.

## Local benchmarks (DEV/LOCAL BENCHMARK, not final)

Median CPU time, in-process, on this machine (Python 3.12; the grader runs
3.13 and is roughly 4x slower than a fast laptop, so treat these as relative
numbers):

| case | cells | v1 flat BFS | final (hybrid) |
| --- | --- | --- | --- |
| 64 open 120x120 mazes | 921,600 | 201 ms | 28 ms |
| 40 mixed mazes (practice-like) | 236,407 | 31 ms | 17 ms |
| 39 serpentine/spiral corridors | 210,985 | 35 ms | 32 ms |
| 26 pocket mazes (mostly unreachable) | 198,575 | 20 ms | 3 ms |
| 37 dense random walls | 218,807 | 12 ms | 6 ms |
| kit practice test (40 mazes, 212k cells) | 215,446 | 46 ms | 12 ms |

Correctness: 1,660 randomly generated mazes of every kind (open, random
walls, serpentine, spiral, perfect, braided, rooms, pockets, thin corridors,
2x2 up to 120x120) plus hand-built edge cases — all agree with an independent
plain-BFS reference. All three kit examples reproduce the reference outputs
byte for byte, and repeated runs are byte-identical.

## License

MIT — see [LICENSE](LICENSE).
