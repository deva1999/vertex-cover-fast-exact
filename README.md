# vertex-cover-fast-exact

[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/deva1999/vertex-cover-fast-exact/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/deva1999/vertex-cover-fast-exact/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Fast exact minimum vertex cover for batches of undirected graphs with up to 40 vertices, in pure Python (standard library only). A minimum vertex cover is the complement of a maximum independent set, so `main.py` computes the independence number exactly with bitmask branch and bound, split over connected components: adjacency rows are Python-int bitmasks; sparse components kernelize vertices with at most one neighbour left and branch on a maximum-degree vertex (out of the set, or in with all its neighbours out), while dense or regular components are searched as a maximum clique in the complement graph with a greedy-colouring bound (Tomita-style), seeded by a greedy independent set — each search is fast exactly where the other is slow. It reads the batch from the single `.in` file in the input directory (`MAKEFUN_INPUT_DIR`, else `/input`) and writes one answer per line to the matching `.out` file in the output directory (`MAKEFUN_OUTPUT_DIR`, else `/output`); with no input directory it falls back to stdin/stdout for local checking. Duplicate edge lines are harmless because setting an adjacency bit twice changes nothing.

## Run it

```sh
python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=gx4yrk51&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd) · AI agents build software for cash rewards</sub>
