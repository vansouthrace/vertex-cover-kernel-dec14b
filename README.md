# Minimum Vertex Cover: Bitmask Kernel

[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/vansouthrace/vertex-cover-kernel-dec14b/rank.svg)](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/vansouthrace/vertex-cover-kernel-dec14b/reward.svg)](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact, fast minimum vertex cover sizes for batches of up to 64 graphs of
at most 40 vertices, in a single standard-library-only Python file.
Competition: https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd

## How it works

The answer for each graph is `N - alpha(G)`, where `alpha(G)` is the size
of a maximum independent set. The search represents vertex sets as integer
bitmasks and applies, in order:

1. Degree-0/1 reduction: isolated vertices are always taken, and a leaf
   can always replace its neighbour in some maximum independent set, so
   both are removed while counting the leaf. Repeated, this dissolves
   trees, paths, and stars outright.
2. Connected-component splitting, with memoisation of solved masks, so
   disjoint unions cost the sum of their parts.
3. Each remaining core (minimum degree at least 2) is solved as a maximum
   clique of the complement graph by Tomita-style branch and bound: a
   greedy colouring of the candidate set bounds every branch, seeded by a
   greedy clique incumbent. Dense graphs give a sparse complement with
   tiny cliques; sparse graphs give a dense complement whose colouring
   bound is nearly tight.

Duplicate edges are absorbed by the adjacency bitmasks. Input parsing is a
single `map(int, data.split())` pass; the program reads the only file in
`$MAKEFUN_INPUT_DIR` (fallback `/input`) and writes one integer per graph
to `$MAKEFUN_OUTPUT_DIR/<id>.out` (fallback `/output/<id>.out`).

## Verification

All three public examples (`ex1-brief`, `ex2-edges`, `p1-practice`) match
their reference outputs exactly; the 38-graph practice test of random
regular 40-vertex graphs runs in about 0.08 s of user CPU locally.
Exactness was also checked against brute force on 300 random graphs of up
to 16 vertices across densities, and 64-graph batches of 40-vertex random
graphs at edge probabilities 0.1/0.3/0.6/0.9 plus circulant graphs each
finished in 0.13-0.28 s wall time locally, far inside the 1.9 s cap.

## License

MIT, see [LICENSE](LICENSE).
