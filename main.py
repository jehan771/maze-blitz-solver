"""64-Maze Blitz: fastest exact shortest-path solver for a batch of grid mazes.

Reads one batch from /input/<id>.in (the only file in /input) and writes one
answer line per maze to /output/<id>.out. When /input holds no case file the
program reads stdin and writes stdout instead, so the listing's free-sample
check works too. A pair of paths may also be given on the command line
(main.py <in> <out>) for local testing; the grader runs it with no arguments.

Algorithm (per maze, chosen adaptively)
----------------------------------------
* Bit-parallel BFS over the whole grid as one Python integer. Each row of the
  grid becomes a run of bits, rows joined by a single zero separator bit, so a
  whole BFS layer is a handful of big-int shifts and ANDs:
      new = ((f >> 1) | (f << 1) | (f >> W) | (f << W)) & open & ~seen
  with W = C + 1. The separator bits are zero in `open`, so no shift can wrap
  around a row edge. This is very fast while the frontier is wide: one layer
  costs about the same whatever the frontier holds.
* Corridor-like mazes defeat that: a one-cell-wide frontier still pays a full
  big-int layer per step, while a plain cell BFS pays only per visited cell.
  So every 16 layers the solver looks at how many new cells the bitset
  reached; if two windows in a row add fewer than max(32, cells // 170) cells,
  the maze is corridor-like and the solver restarts it with the flat BFS.
* Flat BFS over a padded bytearray grid. Visited cells are stamped as '#'
  inside the grid itself, so testing a neighbour is a single byte compare.
  Both searches are exact BFS and agree on every maze; the switch only
  changes speed, never the answer.

Complexity: O(cells) time and memory per maze; at most 250,000 cells a test.
Standard library only; no network; deterministic output.
"""

import os
import sys

# Byte translation for building the open-cell bitmask: '#' and the row
# separator '0' become bit 0, every other input byte ('.', 'S', 'E') bit 1.
_T01S = bytes([48 if b in (35, 48) else 49 for b in range(256)])


def _flat(rows, r, c):
    """Plain BFS on a flat grid padded with '#' on all sides.

    Visited cells are overwritten with '#' in the grid itself, so a neighbour
    test is one byte comparison. Returns the fewest steps S -> E, or -1.
    """
    w = c + 2
    flat = bytearray(b"#" * w)
    for row in rows:
        flat += b"#"
        flat += row
        flat += b"#"
    flat += b"#" * w
    s = flat.find(b"S")
    e = flat.find(b"E")
    flat[s] = 35  # S counts as visited from the start
    front = [s]
    d = 0
    while front:
        d += 1
        nxt = []
        ap = nxt.append
        for p in front:
            q = p - 1
            if flat[q] != 35:
                if q == e:
                    return d
                flat[q] = 35
                ap(q)
            q = p + 1
            if flat[q] != 35:
                if q == e:
                    return d
                flat[q] = 35
                ap(q)
            q = p - w
            if flat[q] != 35:
                if q == e:
                    return d
                flat[q] = 35
                ap(q)
            q = p + w
            if flat[q] != 35:
                if q == e:
                    return d
                flat[q] = 35
                ap(q)
        front = nxt
    return -1


def _bitset(rows, r, c):
    """Bit-parallel BFS; returns the distance, -1 if unreachable, or None
    when the maze looks corridor-like and the flat BFS should take over.

    The grid is one integer: bit (n - 1 - k) is cell k of the rows joined by
    one zero separator bit each (k = row * (C + 1) + col). A step right is a
    shift by one bit down, left one bit up, down a shift by C + 1 bits down,
    up the same up. Separator bits are zero in `open`, so shifts can never
    leak across a row edge or past the grid; `open` masks the rest.
    """
    data = b"0".join(rows)
    open_mask = int(data.translate(_T01S), 2)
    n = len(data)
    front = 1 << (n - 1 - data.find(b"S"))
    target = 1 << (n - 1 - data.find(b"E"))
    seen = front
    step = c + 1
    # A 16-layer window must add at least this many cells or the frontier is
    # narrow; two such windows in a row mean a corridor maze.
    thresh = n // 170
    if thresh < 32:
        thresh = 32
    d = 0
    prev_seen = 1
    low = 0
    while front:
        d += 1
        new = ((front >> 1) | (front << 1) | (front >> step)
               | (front << step)) & open_mask & ~seen
        if new & target:
            return d
        seen |= new
        front = new
        if (d & 15) == 0:
            sc = seen.bit_count()
            if sc - prev_seen < thresh:
                low += 1
                if low >= 2:
                    return None
            else:
                low = 0
            prev_seen = sc
    return -1


def _solve_maze(rows, r, c):
    ans = _bitset(rows, r, c)
    if ans is None:
        ans = _flat(rows, r, c)
    return ans


def solve(data):
    """Solve a whole batch; returns the answer bytes (one line per maze)."""
    lines = data.split(b"\n")
    t = int(lines[0])
    idx = 1
    out = []
    for _ in range(t):
        r, c = map(int, lines[idx].split())
        idx += 1
        rows = lines[idx:idx + r]
        idx += r
        out.append(str(_solve_maze(rows, r, c)))
    return ("\n".join(out) + "\n").encode()


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        in_path = out_path = None
        try:
            names = sorted(n for n in os.listdir("/input")
                           if n.endswith(".in"))
        except OSError:
            names = []
        if names:
            in_path = "/input/" + names[0]
            out_path = "/output/" + names[0][:-3] + ".out"
    if in_path is None:
        # No case file: the free-sample check (stdin in, stdout out).
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
        return
    with open(in_path, "rb") as f:
        data = f.read()
    result = solve(data)
    d = os.path.dirname(out_path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(result)


if __name__ == "__main__":
    main(sys.argv)
