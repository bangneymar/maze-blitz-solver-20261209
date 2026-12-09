# 64-Maze Blitz Solver

[![64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/bangneymar/maze-blitz-solver-20261209/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/bangneymar/maze-blitz-solver-20261209/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast, exact Python 3.13 solver for [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) on [make.fun](https://make.fun). It reads a batch of up to 64 grid mazes and writes the minimum number of 4-directional steps from `S` to `E` for each one, or `-1` when the exit cannot be reached.

## How it works

`main.py` is a breadth-first search over a flat grid padded with a one-cell wall border, level by level, with plain lists as frontiers. The border removes every bounds check from the neighbour loop, visited cells are marked by writing a wall into the grid itself so each neighbour needs a single test, and the search stops the moment the exit is generated — the first time it can be reached, so the distance is minimal. Standard library only, no network.

## Interface

In grading the program reads the batch from `/input/<id>.in` (the only file in `/input`) and writes one answer line per maze to `/output/<id>.out`. For local checks it also accepts a file path argument (answers to stdout) or reads from stdin:

```sh
python3 main.py sample.txt
cat sample.txt | python3 main.py
```

## Verified

Passes all three public examples in the kit (brief sample, edge mazes, 40-maze practice test) plus stress batches of open, serpentine, perfect, dense-wall, room, pocket and strip mazes up to the 250,000-cell test limit, each well inside the 0.75-second cap.

## License

MIT. See [LICENSE](LICENSE).
