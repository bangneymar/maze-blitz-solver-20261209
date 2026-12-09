"""64-Maze Blitz solver: shortest 4-directional path per maze, or -1.

Reads the batch from /input/<id>.in (the only file in /input) and writes
one answer line per maze to /output/<id>.out. The directories come from
MAKEFUN_INPUT_DIR and MAKEFUN_OUTPUT_DIR when those are set, so the same
program runs under the grader's process driver, where the mounts are
host directories rather than paths at the filesystem root. With a file
path argument it reads that file and prints the answers; with neither
it reads stdin and prints the answers (handy for the listing's sample
check).

Method: two breadth-first searches, picked per maze. The workhorse is a
plain BFS over a flat grid padded with a one-cell wall border, level by
level, with plain lists as frontiers; the border means neighbour lookups
never need a bounds check, and visited cells are marked by writing a
wall into the grid itself, so each neighbour needs a single test. The
search stops the moment the exit cell is generated, which is the first
time it can be reached, so the distance is minimal.

After 20 levels the plain search looks at its frontier: if it is wide
(20 cells or more) the maze is open, so the search restarts as a
bit-parallel BFS with the whole grid packed into one Python integer --
one shift per direction per level, all in C -- which is far faster on
wide-open grids. If that bit search runs past 500 levels the maze is a
long corridor after all, so it falls back to the plain BFS from scratch.
Narrow mazes never pay the bit setup cost at all.
"""

import os
import sys

_TAB = bytes(49 if c in (46, 83, 69) else 48 for c in range(256))
PROBE_LEVEL = 20
PROBE_MIN = 20
LEVEL_CAP = 500


def solve_bitset(rows, r, c, sr, sc, er, ec):
    """Bit-parallel BFS: the whole grid is one Python integer.

    Bit (N - i*c - 1 - j) is cell (i, j). Right/left neighbours are a
    one-bit shift (masked so rows cannot wrap); down/up neighbours are
    a shift by c bits. Returns the distance, or None past LEVEL_CAP.
    """
    ncells = r * c
    open_mask = int(b"".join(row.translate(_TAB) for row in rows), 2)
    not_last = int((b"1" * (c - 1) + b"0") * r, 2)
    not_first = int((b"0" + b"1" * (c - 1)) * r, 2)
    start = 1 << (ncells - sr * c - 1 - sc)
    goal = 1 << (ncells - er * c - 1 - ec)
    seen = start
    front = start
    dist = 0
    while front:
        dist += 1
        if dist > LEVEL_CAP:
            return None
        nb = ((front >> 1) & not_first) | ((front << 1) & not_last) | (front >> c) | (front << c)
        new = nb & open_mask & ~seen
        if new & goal:
            return dist
        seen |= new
        front = new
    return -1


def solve_plain(grid, w, start, goal):
    """Plain BFS over the padded flat grid; returns distance or -1."""
    grid[start] = 35
    front = [start]
    dist = 0
    ans = -1
    while front:
        nxt = []
        add = nxt.append
        for u in front:
            v = u - 1
            if grid[v] != 35:
                if v == goal:
                    ans = dist + 1
                    break
                grid[v] = 35
                add(v)
            v = u + 1
            if grid[v] != 35:
                if v == goal:
                    ans = dist + 1
                    break
                grid[v] = 35
                add(v)
            v = u - w
            if grid[v] != 35:
                if v == goal:
                    ans = dist + 1
                    break
                grid[v] = 35
                add(v)
            v = u + w
            if grid[v] != 35:
                if v == goal:
                    ans = dist + 1
                    break
                grid[v] = 35
                add(v)
        if ans >= 0:
            break
        front = nxt
        dist += 1
    return ans


def solve_batch(data):
    toks = data.split()
    n = int(toks[0])
    pos = 1
    out = []
    for _ in range(n):
        r = int(toks[pos])
        c = int(toks[pos + 1])
        pos += 2
        rows = toks[pos:pos + r]
        pos += r
        w = c + 2
        grid = bytearray(b"#" * w + b"#" + b"##".join(rows) + b"#" + b"#" * w)
        start = grid.find(b"S")
        goal = grid.find(b"E")
        sr, sc = divmod(start, w)
        sr -= 1
        sc -= 1
        er, ec = divmod(goal, w)
        er -= 1
        ec -= 1
        # Plain BFS with a probe: after PROBE_LEVEL levels, if the
        # frontier is wide the maze is open, so restart it as a
        # bit-parallel search. Narrow mazes stay plain throughout.
        grid[start] = 35
        front = [start]
        dist = 0
        ans = -1
        switched = False
        while front:
            nxt = []
            add = nxt.append
            for u in front:
                v = u - 1
                if grid[v] != 35:
                    if v == goal:
                        ans = dist + 1
                        break
                    grid[v] = 35
                    add(v)
                v = u + 1
                if grid[v] != 35:
                    if v == goal:
                        ans = dist + 1
                        break
                    grid[v] = 35
                    add(v)
                v = u - w
                if grid[v] != 35:
                    if v == goal:
                        ans = dist + 1
                        break
                    grid[v] = 35
                    add(v)
                v = u + w
                if grid[v] != 35:
                    if v == goal:
                        ans = dist + 1
                        break
                    grid[v] = 35
                    add(v)
            if ans >= 0:
                break
            front = nxt
            dist += 1
            if dist == PROBE_LEVEL and len(front) >= PROBE_MIN:
                b = solve_bitset(rows, r, c, sr, sc, er, ec)
                if b is not None:
                    ans = b
                switched = True
                break
        if switched and ans < 0:
            # Bit search hit its level cap: fresh plain run instead.
            grid2 = bytearray(b"#" * w + b"#" + b"##".join(rows) + b"#" + b"#" * w)
            ans = solve_plain(grid2, w, start, goal)
        out.append(str(ans))
    return "\n".join(out) + "\n"


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1], "rb") as f:
            data = f.read()
        sys.stdout.write(solve_batch(data))
        return
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = []
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(in_dir + "/" + name, "rb") as f:
            data = f.read()
        stem = name[:-3] if name.endswith(".in") else name
        os.makedirs(out_dir, exist_ok=True)
        with open(out_dir + "/" + stem + ".out", "wb") as f:
            f.write(solve_batch(data).encode())
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve_batch(data))


if __name__ == "__main__":
    main()
