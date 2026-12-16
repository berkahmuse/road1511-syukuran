# road1511-syukuran — 32 Road Networks: Fastest Python Shortest Paths

[![make.fun](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/berkahmuse/road1511-syukuran/rank.svg)](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/berkahmuse/road1511-syukuran/reward.svg)](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Competition: [make.fun bounty](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Multi-source Dijkstra over up to 32 directed maps (N ≤ 5000, M ≤ 25000,
S ≤ 10 hubs, weights 0..1,000,000), answering `<reachable> <sum of
distances>` per map. Pure Python 3.13 standard library, deterministic.

## Design

- One C-speed parse: `list(map(int, data.split()))` for the whole file.
- Roads packed into single ints `(weight << 13) | target` in per-node
  lists — no tuple allocation, one shift+mask per relaxation.
- The C heap (`_heapq.heappush/heappop`, avoiding the Python `heapq`
  module compile cost) with packed keys `(distance << 13) | node`.
- Zero-length roads drain through a plain stack, never touching the heap.
- A settled node's distance is stored negated (`~d`), so stale heap
  entries and relaxations into settled nodes fail the same comparison;
  the run stops as soon as every node is settled.

Variant selection was measured, not guessed — CSR flat arrays, packed
adjacency, counter-built CSR and index-loop builds were benchmarked
interleaved on fixed 80k-road and max-map tests; see [BENCH.md](BENCH.md).

## Correctness

- All 3 public examples byte-identical to the reference outputs.
- 816 random small maps (zero weights, self-loops, parallel roads,
  unreachable parts) plus edge cases match an independent Bellman-Ford.

Bounty: https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5
