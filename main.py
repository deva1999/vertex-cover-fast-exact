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
whole neighbourhood is one machine-word-sized int) and the search is a
branch and bound over the candidate mask:

  * a vertex with at most one neighbour left can always be taken into
    the independent set, so it is taken at once (kernelization);
  * otherwise branch on a vertex of maximum degree: either it is out
    of the set, or it is in and all of its neighbours are out.

Branching on the highest-degree vertex keeps both sides small: the
"out" side loses a hub, the "in" side loses the hub and every neighbour
it has.  Duplicate edge lines are harmless because setting a bit twice
changes nothing.
"""

import os


def alpha(adj, n):
    """Size of a maximum independent set; adj[v] is a neighbour bitmask."""
    bit_count = int.bit_count

    def search(p):
        # p: mask of vertices still available for the independent set.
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

    return search((1 << n) - 1)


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
