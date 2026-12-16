"""Fastest multi-source Dijkstra over up to 32 directed road maps.

Design (measured, see BENCH.md): one C-speed parse of every integer,
roads packed into single ints (weight << 13 | target) in per-node lists,
the C heap from _heapq with packed keys (distance << 13 | node), and a
plain stack that drains zero-length roads without touching the heap.
A settled node's distance is stored negated (~d), so stale heap entries
and relaxations into settled nodes fail the same comparison.
"""
import os
from _heapq import heappush, heappop

INF = 1 << 62

indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
name = os.listdir(indir)[0]
with open(os.path.join(indir, name), "rb") as f:
    ints = list(map(int, f.read().split()))

pos = 1
out = []
push = heappush
pop = heappop
for _ in range(ints[0]):
    n, m, s = ints[pos], ints[pos + 1], ints[pos + 2]
    pos += 3
    hubs = ints[pos:pos + s]
    pos += s
    end = pos + 3 * m
    adj = [[] for _ in range(n)]
    it = iter(ints[pos:end])
    for u, v, w in zip(it, it, it):
        adj[u].append((w << 13) | v)
    pos = end

    dist = [INF] * n
    heap = []
    stack = []
    for h in hubs:
        if dist[h] == INF:
            dist[h] = 0
            stack.append(h)
    reach = 0
    total = 0
    while stack or heap:
        if stack:
            u = stack.pop()
            d = dist[u]
        else:
            key = pop(heap)
            u = key & 8191
            d = key >> 13
            if dist[u] != d:
                continue
        dist[u] = ~d
        reach += 1
        total += d
        if reach == n:
            break
        for e in adj[u]:
            v = e & 8191
            nd = d + (e >> 13)
            if nd < dist[v]:
                dist[v] = nd
                if nd == d:
                    stack.append(v)
                else:
                    push(heap, (nd << 13) | v)
    out.append(f"{reach} {total}")

result = "\n".join(out) + "\n"
outname = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
with open(os.path.join(outdir, outname), "w") as f:
    f.write(result)
