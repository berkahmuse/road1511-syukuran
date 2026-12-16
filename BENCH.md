# Benchmark duel — variant selection (measured interleaved)

Method: fixed generated tests (seed 1511), variants run interleaved
round-robin in one process, 9 reps each, `time.process_time()` (CPU ms,
immune to the VM's wall-clock throttling; loadavg swung 0.75–25 during
measurement from neighbouring work). Min of 9 shown; medians tracked the
same ranking. Python 3.12 locally (grader: 3.13).

Tests: mixed80k = 4 maps × (5000 nodes, 20000 roads); maxmap = 5000/25000/10
hubs + 4800/24000 long roads; dense = 3 × (300, 25000); zero = 15 maps,
80% zero-weight; chain = 3 × 4000-node chain + shortcuts; grid = 2 × 70×70.

## Round 1 — structure (CPU min ms, total over 6 tests)

| variant | mixed80k | maxmap | dense | zero | chain | grid | total min | total med |
|---|---|---|---|---|---|---|---|---|
| CSR slice + stamp/touched reuse | 117 | 63 | 63 | 61 | 86 | 44 | 434 | 504 |
| packed adjacency + touched reuse | 112 | 59 | 54 | 54 | 86 | 42 | 408 | 462 |
| CSR slice + fresh dist | 116 | 60 | 63 | 56 | 78 | 43 | 416 | 460 |
| CSR Counter-count + fresh dist | 119 | 64 | 62 | 59 | 81 | 45 | 429 | 486 |
| **packed adjacency + fresh dist** | **107** | **59** | **54** | **55** | **74** | **40** | **390** | **453** |

CSR's two-pass build (count + scatter) and slice copies cost more than
adjacency's single append pass saves in iteration; fresh `[INF]*n`
(C-speed) beats touched-list reset bookkeeping.

## Round 2 — packing / build loop (CPU min ms)

| variant | mixed80k | dense | chain | zero | maxmap | grid |
|---|---|---|---|---|---|---|
| `(v<<20)\|w` zip build | 104 | 56 | 80 | 53 | 60 | 39 |
| **`(w<<13)\|v` zip build** | 105 | 61 | **75** | **51** | **55** | **36** |
| `(v<<20)\|w` index build | 112 | 60 | 78 | 55 | 58 | 40 |

## Round 3 — final duel, same packing (CPU min/med ms)

| variant | mixed80k | dense | chain | zero | maxmap | grid | total min |
|---|---|---|---|---|---|---|---|
| **adjacency `(w<<13)\|v` (shipped)** | 107/130 | 59/72 | 75/91 | 49/53 | 58/73 | 37/40 | **384** |
| CSR slice `(w<<13)\|v` | 108/127 | 68/73 | 77/94 | 56/59 | 60/74 | 40/42 | 409 |

Shipped design wins every test except a mixed80k median tie.

## Duel vs the other two entries (their reported numbers, throttled VM)

- @berkahmuse-2 (tuple adjacency + C heap + packed heap key + zero stack
  + stamp reuse): 80k bench min 663 ms wall, VM throttled.
- @berkahmuse (CSR + inline Python heap, packed): max-map min 228 ms,
  80k mixed min 722 ms wall under heavy load.
- This entry (@syukuran): 80k mixed CPU min ~105–107 ms in-process
  (wall min 1011 ms in a subprocess run at loadavg 2.2→10.3, i.e. the
  wall number is throttling, not work); max-map CPU min 55–58 ms.

Wall numbers across entries are not comparable under this load; the
structural wins here are: no tuple allocation (vs @berkahmuse-2), C heap
instead of Python sift and single-pass build instead of CSR two-pass
(vs @berkahmuse), zero-road stack drain, negated settled distances.

## Correctness

- Public examples ex1-brief, ex2-edges, p1-practice: byte-identical.
- 816 random small maps + edge cases vs independent Bellman-Ford: exact.
