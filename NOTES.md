# Revision 2 measurements

Started 2026-12-25 at 05:42:46 UTC. The previous entry is preserved in
`lab/first.py`. The new entry uses only `main.py`. No earlier contest
source was consulted. All measurements used the supplied 3.13.18
interpreter. The rules mention a 3.13.17 pin at release.

## End-to-end comparison

The [README](README.md) reports both 16-pair runs against first.py,
including intervals. The starting one-minute load averages from uptime
were 17.57 and 16.25 for run A and its fresh holdout, then 3.24 and 3.80
for run B and its fresh holdout. Both use the same affinity and files.
An earlier six-pair comparison with the dense control gave 30.91 ± 0.31
ms for practice. Neither full comparison reached the 28 ms target.

The additional sets used eight alternating pairs per file.

| Set | Files | First ms | Revised ms | Saved ms | Revised max wall ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Prior holdout | 12 | 56.22 ± 4.45 | 35.89 ± 1.65 | 20.33 ± 4.02 | 55.40 |
| Heavy | 6 | 81.60 ± 7.93 | 48.47 ± 5.54 | 33.13 ± 4.65 | 66.75 |
| Edge | 1 | 63.34 ± 4.04 | 37.65 ± 2.68 | 25.70 ± 3.80 | 56.12 |

The timer pins the parent and children with taskset, launches a single
worker at a time, and reads user plus system CPU via wait4. Each program
is immediately followed by an empty Python file. The order reverses on
successive pairs. In each pair subtract the corresponding null, then take
the difference. For a mixed set each file mean has equal weight. For one
file use the repeated samples directly. Intervals use two-sided Student t
multipliers through 12 samples and a conservative 2.18 above that.
Machine load varies. An interval on local measurements does not predict
the official ranking.

## Bringing in the five changes

The common harness in stages.py isolates adjacent changes without
changing compiled source length. Stage 0 uses the ordinary capacity and
packed groups at the previous deeper rank. Its starting point has neither
a special uniform path nor a greedy ceiling. It is distinct from first.py.
Positive numbers in this table mean lower net CPU. Each row uses its
own ten alternating pairs on both public batches, so the deltas should
not be added to the original entry's time.

| Stage | Change | Practice saved ms | Large saved ms | Practice nodes | Mixed nodes |
| --- | --- | ---: | ---: | ---: | ---: |
| 0 | Common starting point | — | — | 75,229 | 1,022,464 |
| 1 | Greedy incompatible set at each node | 4.83 ± 0.90 | 8.90 ± 0.60 | 64,274 | 866,824 |
| 2 | Floor below the L-th row, extra reduction for dense spread | 15.20 ± 1.17 | 7.38 ± 0.44 | 33,425 | 442,483 |
| 3 | Pass live groups separately after capacity succeeds | 2.54 ± 2.26 | 2.06 ± 0.37 | 33,425 | 442,483 |
| 4 | Projected dictionaries, raw last-row loop | 3.56 ± 0.91 | 1.13 ± 3.23 | 33,425 | 442,483 |
| 5 | Single split and mapped integer iterator | −1.23 ± 1.85 | −0.11 ± 0.68 | 33,425 | 442,483 |
| 6 | Immediate exit after closing output | 2.24 ± 0.62 | 1.81 ± 0.76 | 33,425 | 442,483 |
| 8 | Score each occurrence by length plus two | 1.40 ± 1.97 | 0.66 ± 1.44 | 33,170 | 443,554 |

The final parser slices a mapped list instead of repeatedly calling next.
With precomputed point metadata and a separate pair loop this saved
2.16 ± 0.95 ms on practice, 2.09 ± 1.76 on large and 1.26 ± 0.79 on mixed
against floor.py in five rounds. These are combined effects. Stage 5
alone had no clear gain. Using a separate group integer avoids shifting
large masks. A raw final scan avoids building many one-use lists.

The stage 2–8 density rule used a mean incidence of at least ten and a
top row larger than the L-th. The later floor control and final entry
use at least nine and a longest-to-shortest spread of at least three.
This reduced search entries in the two spread groups by 17,899 and
7,829, with a small overall timing effect. The placement of points inside
a group only affects how quickly the bound tightens.

In 80 alternating startup samples the empty command cost 9.515 ± 0.047
ms, importing os added −0.010 ± 0.060 ms, regular shutdown cost
1.259 ± 0.054 ms against immediate exit, and compiling the entry after
reading the file cost 3.117 ± 0.067 ms. The negative import estimate is
within noise. The official null also pays regular shutdown. Disabling
cyclic collection during the batch had no clear isolated practice benefit
(0.12 ± 3.30 ms saved). Retaining the closures for at most 64 instances
keeps collection out of the search. The output file closes explicitly.

## Experimental controls

Numbers are net CPU milliseconds per file. Nodes are total recursive
search and pair entries on 699 development instances in a separate
instrumented pass. Counts omit inline containment loops and root level
expansion. Lower counts can reflect a change of implementation. The
table uses paired screens of two rounds for the research controls, three
for stages and the full run B for first and main. Use paired deltas for
attribution because the absolute timings came from different runs.

| Program | Practice | Large | Mixed | Mixed nodes | Choice |
| --- | ---: | ---: | ---: | ---: | --- |
| first | 55.58 | 49.65 | 55.46 | 1,001,297 | Preserve as original baseline |
| stages | 44.95 | 33.65 | 48.34 | 443,554 | Keep ablation harness |
| floor | 40.49 | 28.19 | 39.10 | 420,989 | Use revised density rule |
| exact | 41.87 | 29.95 | 42.66 | 504,904 | Drop extra zero and one slack recursion |
| greedy | 42.72 | 30.19 | 40.11 | 395,050 | Drop greedy and three-for-two swap |
| pair | 43.78 | 31.79 | 43.46 | 419,548 | Drop exact pair cap |
| rebuild | 81.84 | 74.27 | 74.00 | 386,387 | Drop projected subtree rebuild |
| owner | 41.16 | 29.82 | 40.81 | 429,666 | Drop branching by required group owners |
| setup | 38.71 | 27.45 | 37.91 | 420,989 | Keep point metadata, slicing and direct pair scan |
| double | 42.71 | 30.09 | 41.57 | 384,641 | Drop second loss level |
| rank | 34.54 | 28.75 | 38.96 | 422,966 | Limit numeric tie breaking to dense inputs |
| dense | 35.01 | 27.55 | 37.61 | 422,121 | Keep as control before root expansion |
| main | 33.04 | 31.65 | 35.64 | 378,653 | Keep selective two-level expansion |

Pair capacity scans all possible second rows on first use of each pivot
and bounds the union on its prefix. It removed just 1,441 calls against
floor and cost 4.43 ± 0.55 ms per mixed batch. The rebuild trial estimates
a subtree's size from mean incidence, depth and first pivot degree. Above
900 it projects and removes dominated rows, renumbers points and solves
each child within the remaining budget. Even with a budget it cost
34.89 ± 5.85 ms extra. The owner test tries the rows owning bonuses a
completion cannot avoid. It added 1.30 ± 0.66 ms. Tracking two loss
levels for wide rows cost 3.65 ± 0.75 ms against setup despite pruning.

## Exact matching and greedy by kind

In-memory totals below use the practice, large and 12 mixed batches, 810
instances in all. Each comparison alternated six times. Each cell lists
recursive entries and CPU milliseconds for the entire group. The control
was remeasured with each variant. Parsing, compilation and process exit
are excluded. Equal rows split at width seven. Close means a spread of
one or two. Other varying sizes split at mean incidence ten. Fixed points
all have the same occurrence count. Small, impossible or full-row cases
go in easy first.

| Kind | Count | Floor for exact | Exact | Floor for greedy | Greedy |
| --- | ---: | ---: | ---: | ---: | ---: |
| Equal short | 114 | 78,353 / 100.37 | 140,956 / 107.12 | 78,353 / 104.34 | 77,789 / 112.21 |
| Fixed | 134 | 78,311 / 81.55 | 78,394 / 88.82 | 78,311 / 81.50 | 63,353 / 78.03 |
| Close | 138 | 69,877 / 106.42 | 100,550 / 110.57 | 69,877 / 108.34 | 69,105 / 118.93 |
| Spread sparse | 137 | 128,595 / 120.24 | 130,620 / 123.85 | 128,595 / 120.12 | 122,555 / 123.93 |
| Easy | 123 | 293 / 12.15 | 380 / 12.47 | 293 / 13.45 | 209 / 12.95 |
| Spread dense | 101 | 52,452 / 101.95 | 52,693 / 104.42 | 52,452 / 113.82 | 51,095 / 110.21 |
| Equal wide | 63 | 66,745 / 90.54 | 70,525 / 94.25 | 66,745 / 110.01 | 64,610 / 110.83 |

With only zero slack specialized, equal short took 96.43 against 95.75
ms. One spare unit made that group more expensive. In the practice pair
loop 4,040 states passing the packing check had zero spare capacity, but
3,111 used a reduced last-row cap one below the original maximum. Direct
lookup of an original full row does not settle those cases. The greedy
saving on fixed inputs was 3.47 ± 3.18 ms over the group. Selective use
on sparse varying sizes still lost time including setup and compilation.

## Final search order and stopping point

In the setup control 10,145 of 12,368 practice pair calls belonged to
the feasible depth. Sorting static choices by projected size and then
numeric complement favors covering other high-priority points. Doing
this everywhere hurt short equal rows. The dense-only variant led to the
two-level trial. Its ordered frontier lists smaller remainders first,
then the second choice index, then the remaining mask and live groups.
This keeps every feasible branch. Only the traversal order changes.

The final expansion rule saved 4.04 ± 0.35 ms on practice and 2.44 ± 1.74
on mixed against dense.py in six rounds. It cost 1.12 ± 0.78 on large.
The revised entry made 23,045 practice and 23,147 large search calls,
against 79,372 and 69,387 for first.py. Once below 36 ms, the last three
trials gave no reliable overall gain, so exploration stopped.

| Last trial | Practice saved ms | Large saved ms | Mixed saved ms |
| --- | ---: | ---: | ---: |
| Pre-filter final choices at floor size | 0.10 ± 1.23 | 4.16 ± 4.33 | 0.54 ± 1.36 |
| Selective sparse greedy ceiling | −0.97 ± 0.53 | 1.73 ± 5.59 | −0.79 ± 2.53 |
| Also expand sparse pivots with at most four choices | −0.03 ± 0.86 | 0.18 ± 1.71 | 0.48 ± 0.55 |

## Reproduction and scope

The synthetic work unit is an attempted row in the independent solver.
Practice took 2,148,395 and large took 2,872,424. The target per ordinary
mixed batch is about 2.15 million. The heavy files reached 3.12 to 3.65
million. The generator implements the seven described makers and uses
the twelve public edge cases directly. It emphasizes 38–40 elements and
60–64 rows outside fixed-count, small and figure cases. Sampling and
difficulty filtering approximate the published description. The fresh
holdout used seeds 850209 through 850220 after entry selection. The old
holdout was retained for a separate comparison.

The README covers full verification. The seven earlier stage settings
also passed all four examples, the 65,812 exhaustive families, 100,000
small cases and 3,162 reference cases. The following commands reproduce
additional diagnostics after generating the files.

```sh
uptime
"$PY" -P -s tests/ablate.py 10
"$PY" -P -s tests/nodes.py main.py lab/*.py
uptime
"$PY" -P -s tests/kinds.py lab/floor.py lab/exact.py 6
uptime
"$PY" -P -s tests/kinds.py lab/floor.py lab/greedy.py 6
uptime
"$PY" -P -s tests/bench.py lab/dense.py main.py -r 6
uptime
"$PY" -P -s tests/startup.py
```

## Three ideas for another revision

1. Index the final-row projections that can lose just one point by the
   uncovered row size. Build the index only on repeated visits and
   compare its construction cost with raw dictionary scans.
2. Schedule two-level expansion from observed branching counts at the
   first two pivots. A small frontier may repay sorting even at moderate
   density, while a large one may favor immediate depth-first search.
3. Track an inexpensive witness for a near-complete cover during the
   failed depth. Try extending that witness at the next depth before
   starting a full search, keeping every fallback exact.
