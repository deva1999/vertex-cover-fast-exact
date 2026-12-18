"""Exact minimum vertex cover for batches of small undirected graphs.

Reads one batch file from the input directory (MAKEFUN_INPUT_DIR, else
/input): the first integer is T, then each graph gives "N M" followed by
M edge lines.  Writes one integer per graph -- the size of a minimum
vertex cover -- to the matching file in the output directory
(MAKEFUN_OUTPUT_DIR, else /output).  With no input directory present it
falls back to standard input / standard output for local checking.

Method: a minimum vertex cover is the complement of a maximum
independent set, so the solver computes alpha(G) exactly and answers
N - alpha(G).  Adjacency is held as Python-int bitmasks (N <= 40, so a
whole neighbourhood is one machine-word-sized int).  Duplicate edge
lines are harmless because setting a bit twice changes nothing.

Two exact searches share the work, chosen per connected component by
density, because each is fast exactly where the other is slow:

  * Sparse components: branch and bound over the candidate mask.
    A vertex with at most one neighbour left can always be taken into
    the independent set, so it is taken at once (kernelization);
    otherwise branch on a vertex of maximum degree -- either it is out
    of the set, or it is in and all of its neighbours are out.  Leaves
    and near-leaves make this collapse on trees and sparse graphs.

  * Dense or regular components: the same alpha is a maximum clique
    in the complement graph, searched Tomita-style: candidates are
    greedily coloured (a colour class is a clique of G, so the number
    of colours bounds how many more vertices any independent set can
    still take), expanded in reverse colour order, and pruned as soon
    as size + colour cannot beat the best set found.  A greedy
    independent set seeds that best value.  On dense graphs the
    complement is sparse, colouring is tight, and the tree is tiny;
    on regular graphs with no leaves to kernelize, the colour bound
    prunes what plain branching cannot.

Disconnected graphs are split first: alpha adds over components, and
two halves are far cheaper than one whole.
"""

import os


def _alpha_sparse(adj, full):
    """Maximum independent set by kernelized branching on a mask."""
    bit_count = int.bit_count

    def search(p):
        taken = 0
        while p:
            # One scan: take a vertex of degree <= 1 if there is one,
            # otherwise remember a vertex of maximum degree to branch on.
            best_v = -1
            best_d = -1
            q = p
            low_v = -1
            while q:
                lsb = q & -q
                v = lsb.bit_length() - 1
                d = bit_count(adj[v] & p)
                if d <= 1:
                    low_v = v
                    break
                if d > best_d:
                    best_d = d
                    best_v = v
                q ^= lsb
            if low_v >= 0:
                taken += 1
                p &= ~(adj[low_v] | (1 << low_v))
                continue
            bit = 1 << best_v
            without = search(p ^ bit)
            with_v = 1 + search(p & ~adj[best_v] & ~bit)
            return taken + (without if without >= with_v else with_v)
        return taken

    return search(full)


def _alpha_dense(adj, n, full):
    """Maximum independent set as a maximum clique in the complement."""
    hadj = [full & ~adj[v] & ~(1 << v) for v in range(n)]
    bit_count = int.bit_count

    # Seed the bound with a greedy independent set: repeatedly take a
    # vertex of minimum degree among those still available.
    best = 0
    p = full
    while p:
        bv = -1
        bd = 99
        q = p
        while q:
            lsb = q & -q
            v = lsb.bit_length() - 1
            d = bit_count(adj[v] & p)
            if d < bd:
                bd = d
                bv = v
            q ^= lsb
        best += 1
        p &= hadj[bv]

    def expand(size, p):
        nonlocal best
        # Greedy colouring of the complement: same colour = clique of
        # G, so bounds[i] caps what order[:i+1] can still contribute.
        order = []
        bounds = []
        uncolored = p
        color = 0
        while uncolored:
            color += 1
            avail = uncolored
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                order.append(v)
                bounds.append(color)
                uncolored ^= lsb
                avail &= uncolored & ~hadj[v]
        for i in range(len(order) - 1, -1, -1):
            if size + bounds[i] <= best:
                return
            v = order[i]
            new_p = p & hadj[v]
            if new_p:
                expand(size + 1, new_p)
            elif size + 1 > best:
                best = size + 1
            p &= ~(1 << v)

    expand(0, full)
    return best


def _alpha_component(adj, verts):
    """alpha of one connected component, given its vertex list."""
    n = len(verts)
    if n == 1:
        return 1
    pos = {v: i for i, v in enumerate(verts)}
    sub = [0] * n
    for i, v in enumerate(verts):
        m = adj[v]
        nm = 0
        while m:
            lsb = m & -m
            j = pos.get(lsb.bit_length() - 1)
            if j is not None:
                nm |= 1 << j
            m ^= lsb
        sub[i] = nm
    return _solve_sub(sub, n)


def _solve_sub(sub, n):
    deg_sum = 0
    min_deg = n
    for nm in sub:
        d = nm.bit_count()
        deg_sum += d
        if d < min_deg:
            min_deg = d
    full = (1 << n) - 1
    # Dense, or regular enough that no leaf kernelization exists:
    # the colour bound wins.  Sparse with low-degree vertices: the
    # kernelized branching wins.
    if deg_sum >= 5 * n or (deg_sum >= 4 * n and min_deg >= 3):
        return _alpha_dense(sub, n, full)
    return _alpha_sparse(sub, full)


def alpha(adj, n):
    """Size of a maximum independent set; adj[v] is a neighbour bitmask."""
    if n == 0:
        return 0
    remaining = (1 << n) - 1
    total = 0
    while remaining:
        # Flood one connected component with bitmask expansion.
        seed = remaining & -remaining
        comp = seed
        frontier = seed
        while frontier:
            nxt = 0
            q = frontier
            while q:
                lsb = q & -q
                nxt |= adj[lsb.bit_length() - 1]
                q ^= lsb
            frontier = nxt & remaining & ~comp
            comp |= frontier
        remaining &= ~comp
        if comp == (1 << n) - 1:
            return total + _solve_sub(adj, n)
        verts = []
        q = comp
        while q:
            lsb = q & -q
            verts.append(lsb.bit_length() - 1)
            q ^= lsb
        total += _alpha_component(adj, verts)
    return total


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        n = nums[i]
        m = nums[i + 1]
        i += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[i]
            v = nums[i + 1]
            i += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        out.append(str(n - alpha(adj, n)))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        text = solve(data)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
            fh.write(text)
    else:
        import sys

        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
