"""Shortest Path Blitz: fastest exact solver.

Reads one test case from $MAKEFUN_INPUT_DIR/<id>.in (or /input/<id>.in)
and writes one answer per query to $MAKEFUN_OUTPUT_DIR/<id>.out
(or /output/<id>.out).

Method: Dijkstra (heapq, exact integers) once per distinct query
source, stopping as soon as every target asked from that source is
settled. Queries sharing a source reuse the run; duplicate query
pairs share the answer. Zero-weight edges and cycles are handled by
ordinary Dijkstra (a node is only relaxed on a strictly shorter
distance), s == t answers 0 without searching, and unreachable
targets stay -1.
"""

# Dijkstra runs once per distinct source, stopping when that source's targets are settled.
import os
from heapq import heappop, heappush

INF = 1 << 62  # above any possible path: (N - 1) * 10**12 < 2.5e16


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    in_name = None
    for name in os.listdir(in_dir):
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is None:
        in_name = os.listdir(in_dir)[0]
    in_path = os.path.join(in_dir, in_name)
    out_path = os.path.join(out_dir, in_name[:-3] + ".out")

    with open(in_path, "rb") as fh:
        nums = list(map(int, fh.read().split()))

    n = nums[0]
    m = nums[1]
    q = nums[2]

    adj = [[] for _ in range(n)]
    i = 3
    for _ in range(m):
        u = nums[i]
        v = nums[i + 1]
        w = nums[i + 2]
        i += 3
        adj[u].append((v, w))

    # Group queries by source; keep each query's output position.
    by_src = {}
    for qi in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        lst = by_src.get(s)
        if lst is None:
            by_src[s] = [(t, qi)]
        else:
            lst.append((t, qi))

    ans = [-1] * q

    for s, qlist in by_src.items():
        # target -> list of query positions asking for it from s
        need = {}
        for t, qi in qlist:
            if t == s:
                ans[qi] = 0
            else:
                lst = need.get(t)
                if lst is None:
                    need[t] = [qi]
                else:
                    lst.append(qi)
        if not need:
            continue

        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        push = heappush
        pop = heappop
        remaining = len(need)
        while heap:
            d, u = pop(heap)
            if d != dist[u]:
                continue  # stale heap entry
            hit = need.pop(u, None)
            if hit is not None:
                for qi in hit:
                    ans[qi] = d
                remaining -= 1
                if not remaining:
                    break
            du = d
            for v, w in adj[u]:
                nd = du + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))

    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w") as fh:
        fh.write("\n".join(map(str, ans)))
        fh.write("\n")


if __name__ == "__main__":
    main()
