"""64-Maze Blitz solver: shortest 4-directional path per maze, or -1.

Reads the batch from /input/<id>.in (the only file in /input) and writes
one answer line per maze to /output/<id>.out. The directories come from
MAKEFUN_INPUT_DIR and MAKEFUN_OUTPUT_DIR when those are set, so the same
program runs under the grader's process driver, where the mounts are
host directories rather than paths at the filesystem root. With a file
path argument it reads that file and prints the answers; with neither
it reads stdin and prints the answers (handy for the listing's sample
check).

Method: breadth-first search over a flat grid padded with a one-cell wall
border, level by level, with plain lists as frontiers. The border means
neighbour lookups never need a bounds check. Visited cells are marked by
writing a wall into the grid itself, so each neighbour needs a single
test. The search stops the moment the exit cell is generated, which is
the first time it can be reached, so the distance is minimal.
"""

import os
import sys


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
