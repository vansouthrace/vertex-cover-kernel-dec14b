"""Minimum vertex cover size, exact and fast, for batches of up to 64
graphs of at most 40 vertices.

Answer = N - (size of a maximum independent set). The independent-set
search works on integer bitmasks with three cheap wins before branching:
degree-0/1 reduction (a leaf's parent can always be swapped out), splitting
into connected components, and memoising solved masks. Each remaining core
is solved as a maximum clique of the complement graph with a greedy
colouring bound (Tomita-style branch and bound), seeded by a greedy clique.
Dense graphs give a sparse complement with tiny cliques; sparse graphs give
a dense complement whose colouring bound is nearly tight.
"""
import os
import sys
from functools import lru_cache

sys.setrecursionlimit(10000)


def mis_size(adj, full):
    """Size of a maximum independent set of the graph given by adj masks."""

    @lru_cache(maxsize=None)
    def solve(mask):
        # Degree <= 1 reduction, repeated until the core has min degree >= 2.
        gained = 0
        while mask:
            m = mask
            reduced = False
            while m:
                bit = m & -m
                m ^= bit
                if not mask & bit:
                    continue  # already removed by an earlier reduction
                v = bit.bit_length() - 1
                nbrs = adj[v] & mask
                if nbrs == 0:
                    mask ^= bit
                    gained += 1
                    reduced = True
                elif nbrs & (nbrs - 1) == 0:
                    # Leaf v with sole neighbour u: some maximum independent
                    # set contains v, so take v and drop both.
                    mask &= ~(bit | nbrs)
                    gained += 1
                    reduced = True
            if not reduced:
                break
        if not mask:
            return gained

        # Split off one connected component if the mask is disconnected.
        seed = mask & -mask
        comp = seed
        frontier = seed
        while frontier:
            nxt = 0
            f = frontier
            while f:
                bit = f & -f
                nxt |= adj[bit.bit_length() - 1]
                f ^= bit
            frontier = nxt & mask & ~comp
            comp |= frontier
        if comp != mask:
            return gained + solve(comp) + solve(mask ^ comp)

        # Core (min degree >= 2, connected): maximum independent set here is
        # a maximum clique of the complement graph. Tomita-style branch and
        # bound: greedy colouring of the candidate set gives an upper bound
        # per vertex, and branches that cannot beat the incumbent die.
        comp = [0] * len(adj)
        m = mask
        while m:
            bit = m & -m
            v = bit.bit_length() - 1
            comp[v] = mask & ~adj[v] & ~bit
            m ^= bit

        # Greedy clique (highest complement-degree first) as incumbent.
        order = []
        m = mask
        while m:
            bit = m & -m
            order.append(bit.bit_length() - 1)
            m ^= bit
        order.sort(key=lambda v: -comp[v].bit_count())
        best = 0
        cand = mask
        for v in order:
            if cand >> v & 1:
                best += 1
                cand &= comp[v]

        def colour_sort(pmask):
            verts = []
            colours = []
            colour = 0
            while pmask:
                colour += 1
                avail = pmask
                while avail:
                    bit = avail & -avail
                    v = bit.bit_length() - 1
                    verts.append(v)
                    colours.append(colour)
                    pmask ^= bit
                    avail ^= bit
                    avail &= ~comp[v]
            return verts, colours

        def expand(size, verts, colours):
            nonlocal best
            for i in range(len(verts) - 1, -1, -1):
                if size + colours[i] <= best:
                    return
                v = verts[i]
                new_mask = 0
                cv = comp[v]
                for u in verts[:i]:
                    if cv >> u & 1:
                        new_mask |= 1 << u
                if new_mask:
                    nv, nc = colour_sort(new_mask)
                    expand(size + 1, nv, nc)
                elif size + 1 > best:
                    best = size + 1

        verts, colours = colour_sort(mask)
        expand(0, verts, colours)
        return gained + best

    return solve(full)


def cover_size(n, adj):
    if n == 0:
        return 0
    return n - mis_size(adj, (1 << n) - 1)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = [f for f in os.listdir(in_dir) if not f.startswith(".")]
    names.sort()
    src = os.path.join(in_dir, names[0])
    with open(src, "rb") as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    answers = []
    for _ in range(t):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[pos]
            v = nums[pos + 1]
            pos += 2
            if u != v:
                adj[u] |= 1 << v
                adj[v] |= 1 << u
        answers.append(str(cover_size(n, adj)))
    os.makedirs(out_dir, exist_ok=True)
    stem = names[0].rsplit(".", 1)[0]
    dst = os.path.join(out_dir, stem + ".out")
    with open(dst, "w") as fh:
        fh.write("\n".join(answers))
        if answers:
            fh.write("\n")


if __name__ == "__main__":
    main()
