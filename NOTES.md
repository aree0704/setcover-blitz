# Revision 3 measurements

## Provenance

The baseline is the previous entry preserved in `lab/second.py`. The
two-level list, live-group tie break, replay of the closest failed start,
wide-pivot exception and small failed-state dictionary came from the
user's description of the sister program in revision 3. The user also
reported three public titles, “weights as bit blocks”, “dual-weighted bit
blocks” and “weighted bit-block bound, slack-limited”, and proposed the
deficit and slack argument. I used those descriptions and the contest
rules. I did not read any other entry. Trying a saved prefix with a
three-row completion, recording it before capacity pruning and testing
several prefixes were developed here.

## A. Reproduce the four changes

Adjacent stages of `lab/stages.py` against the preceding stage, starting
at `lab/second.py`. Entries are changes in net process CPU, in ms per
file. Negative is faster. There were 64 alternating pairs per public
file and 16 pairs per file for the 12 mixed files. The first comparison
also includes compiling the other paths in the staged source.

| Added step | Practice | Large | Mixed | Practice / large / mixed calls |
| --- | ---: | ---: | ---: | ---: |
| Previous entry | — | — | — | 23045 / 23147 / 378653 |
| Expand two choices, sort dense uneven starts by rest size then most live groups | +0.974 ± 0.233 | −0.271 ± 0.150 | +3.605 ± 1.496 | 23543 / 21933 / 410253 |
| Replay closest failed start in unsorted searches | −0.522 ± 0.186 | −0.127 ± 0.221 | −0.726 ± 0.733 | 22074 / 21412 / 385892 |
| Skip dominance for p ≥ 24 and width ≥ 13 | −0.035 ± 0.336 | −0.113 ± 0.432 | +0.034 ± 0.213 | 22074 / 21413 / 386352 |
| Small solver with failed remainders | −0.001 ± 0.456 | −0.032 ± 0.185 | +0.077 ± 0.264 | 22243 / 21432 / 387202 |
| Final combined entry | — | — | — | 20012 / 21178 / 332622 |

The original sorting rule put many expensive starts first on some
mixed files. Keep the larger eligible list and the wide-pivot shortcut,
use the previous dense sort by size then second-choice index, and allow
replay on sorted lists too. On 72 development files the full initial
set of changes cost 0.391 ± 0.674 ms per batch in memory. The guided
version saved 0.584 ± 0.384. In a separate process test the small solver
added 0.129 ± 0.118 ms to practice and 0.246 ± 0.305 to mixed. A failed
remainder at d also fails at every smaller budget, so its cache was safe.
The final program omits that solver.

## B. Price the bounds separately

P uses unit weights and no groups. G is the previous group solver.
W uses two rounds of weights up to 90 bits with row cap K. P and W
both include the ordered cutoff. Slack is the mean of (OPT − 1) times
maximum row weight minus total weight. P and G share the same raw root
slack before group retirements. These are retrospective measurements.
The selector never has access to OPT.

The data comprise 735 nontrivial instances from the practice, large and
12 mixed files. Classification takes the first matching row in this
table. Small means n < 25. Fixed means identical incidence count for
every point. The diagnostic split at 10n differs from the 9n threshold
for dense sorting. Search and pair calls were counted in a separate
monitoring pass. Times in ns per call include setup and exclude parsing
and process startup. The in-memory driver reconstructs row elements in
ascending order, which can affect group partitioning. Each comparison
used 48 alternating rounds. G times come from the G/W run.

| Kind | Cases | Slack P/G | Slack W | P calls / ns | G calls / ns | W calls / ns |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Small | 48 | 3.98 | 1.12 | 335 / 6472 | 271 / 9338 | 324 / 7793 |
| Fixed frequency | 134 | 29.46 | 9.92 | 170671 / 446 | 78311 / 791 | 104821 / 566 |
| Equal, K < 7 | 114 | 0.82 | 0.82 | 289120 / 578 | 78003 / 1053 | 289120 / 587 |
| Equal, K ≥ 7 | 63 | 2.17 | 2.17 | 84376 / 1120 | 42288 / 1408 | 84376 / 1161 |
| Spread 1–2 | 138 | 1.17 | 0.89 | 210398 / 649 | 57403 / 1309 | 204409 / 681 |
| Spread ≥ 3, incidence < 10n | 137 | 25.64 | 14.47 | 219941 / 543 | 123591 / 751 | 183672 / 597 |
| Spread ≥ 3, incidence ≥ 10n | 101 | 21.73 | 13.97 | 67239 / 1458 | 44978 / 1719 | 59240 / 1419 |

The test behind the ordered cutoff is simple. With d rows left, let
slack be dW minus remaining weight. A row of weight W − e overlapping
covered points of weight o consumes e + o. The projected gain at pivot p
is at most p minus the population of its complement below p. Sorting that
population upward orders the gain upper bounds downward. Once the bound
falls below remaining weight minus capacity of the best d − 1 rows,
every later candidate fails too. This is safe even when some points
below the pivot have already been covered.

Equal lengths leave no room for a first increment at cap K. The group
bound can still tighten at every level. Even with a large reduction in
slack, a higher node count can cancel the lower cost per node. On fixed
frequency cases W used 59.35 ms against G's 61.92 over 134 instances,
despite 34% more calls. On sparse variable rows W used 109.67 ms against
92.76. This rules out turning weights on for every instance.

## C. Choose the switch and reuse short remainders

The following figures are ms per development file across 72 independently
seeded batches. In-memory paired screens exclude compilation and parsing.
Fixed-only figures sum just that class within each file. These runs have
different controls and their effects cannot be added.

| Experiment | CPU change | Decision |
| --- | ---: | --- |
| Two rounds vs G, fixed only | −0.407 ± 0.186 | Useful |
| Same with no ordered cutoff | −0.328 ± 0.182 | Small difference, omit extra loop in the combined source |
| Stop on first increase of the integer root bound | +1.192 ± 0.205 | Continue through the second round |
| Two rounds at cap K, 60 bits | −0.401 ± 0.212 | Similar at this cap |
| Two rounds at cap K + 1, 90 bits | −0.538 ± 0.191 | Keep |
| Hybrid switch vs disabled in same source, fixed only | −0.537 ± 0.179 | Keep |
| Hybrid switch at 60 bits, fixed only | −0.122 ± 0.132 | Too little room |
| Hybrid switch across fixed and variable classes | −0.578 ± 0.181 | Keep |
| Try one saved remainder with three rows | −0.839 ± 0.156 | Extend to multiple starts |
| Up to 16 after capacity checks vs previous entry | −2.676 ± 0.499 | Record earlier |
| Up to 16 before capacity checks vs previous entry | −3.217 ± 0.573 | Keep |
| Same, four probes | −2.883 ± 0.545 | Smaller saving |
| Same, 64 probes | −3.122 ± 0.556 | No clear gain |

A start need only be one point beyond the previous two-row bound to
succeed with three. Record the minimum before rejecting such starts.
Separating the three-row loops from general recursion saved another
0.356 ± 0.236 ms on practice, 0.365 ± 0.096 on large and 0.513 ± 0.141
on mixed in process comparisons with otherwise equivalent code.

The selector first skips expensive pricing for low slack, dense data,
too many rows or little length spread. It then compares total weight
with (L − 1)(K + 1). A candidate below this threshold still has positive
slack even at the depth ruled out by ordinary lengths. The cutoff is a
heuristic for selecting between two exact methods. The entry shares the
same search body for weighted instances and branches whose groups have
all died. Each child there needs one population count.

Isolated compilation with 500 alternating pairs took 1.334 ± 0.007 ms
for the previous entry and 1.681 ± 0.009 for the final entry. The paired
cost was 0.346 ± 0.010 ms. The separate weights experiment cost only
0.001 ± 0.008 ms extra to compile, and the hybrid experiment cost
0.342 ± 0.009 ms extra. Whole-process results already include compilation.

## Other experiments

| File in lab | Question | Observation |
| --- | --- | --- |
| second.py | Previous entry | Baseline for all end-to-end comparisons |
| stages.py | Which sister ideas transfer directly? | See A |
| guided.py | Replay on sorted lists too? | Fewer mixed calls, 358677 |
| order.py | Which ranking? | The live tie saved 0.364 ± 0.244 ms in one 72-file screen but hurt large. Retain the second-choice rank |
| weights.py | Isolating the weighted bound | See B |
| prices.py | Spend more on choosing the increment order? | Five orders all lost to the simple two-pass K + 1 method on fixed cases |
| hybrid.py | Select by incidence and estimated slack | See C |
| zero.py | Zero-price points with a separate paid mask | Added 3.98 to 5.29 ms across fixed and variable classes, 991335 mixed calls at default settings |
| full.py | At zero slack only try full untouched rows | Added 0.63 ± 0.24 ms on practice and 1.45 ± 0.20 on large, 392726 mixed calls |
| witness.py | Try an extra row on a short remainder | 359217 mixed calls |
| multi.py | One saved remainder per start | 341588 mixed calls |
| extended.py | Save even before pair-capacity checks | 333634 mixed calls |

Counts in this section are for the default settings on the 12 mixed
files. They include recursive search and pair entries. The two-level
list changes how many decisions happen outside counted functions.
Counters measure effort imperfectly. Whole-process pairs decide the result.

## Held-out behavior

The [README](README.md) reports the four main comparisons. The starting
one-minute loads were 1.66 for practice, large and mixed in one run and
2.10 for the new holdout. Each run used one logical CPU. The previous
entry is the local paired control, so its times can differ from those
reported with the original brief.

The holdout used 180 new seeds starting at 914300 after freezing the
entry. The median saving was 3.055 ms, with individual file means ranging
from a loss of 2.172 to a saving of 10.306 ms. Of the nine files with
slower means, six had individual intervals entirely below zero savings.
These descriptive intervals have no correction for multiple comparisons.
The no-regression goal remains open.

Observation of the final solver outside timing, in original file order,
gave these counts. A probe success ends the instance at the current
budget. The two probe columns are disjoint. Other columns can overlap.

| Input | Nontrivial | Weighted | Expanded list | Solved from list probe | Solved from single probe |
| --- | ---: | ---: | ---: | ---: | ---: |
| Practice | 56 | 11 | 34 | 16 | 10 |
| Large | 45 | 6 | 33 | 14 | 3 |
| Mixed | 634 | 130 | 405 | 259 | 85 |
| Development | 3713 | 745 | 2367 | 1547 | 580 |
| Fresh holdout | 9404 | 1899 | 5921 | 3884 | 1475 |

The observer also checked all selected prices, the bit budget, every
row's weighted cap and the absence of group tags on weighted instances.
The 5359 probe completions account for about 64% of the 8375 nontrivial
holdout instances that needed more than the starting budget.

## Supplementary whole-process measurements

These were also alternating pairs against the previous entry. Positive
savings mean lower CPU. The two older holdouts were already used in
revision 2. The new holdout alone is independent of development here.

| Set | Pairs/file | Previous ms | New ms | Saved ms | New max wall ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Public brief | 160 | 0.684 ± 0.056 | 1.137 ± 0.039 | −0.453 ± 0.071 | 13.36 |
| Public edges | 160 | 13.829 ± 0.161 | 11.320 ± 0.141 | 2.509 ± 0.173 | 27.31 |
| Generated edge, 64 cases | 80 | 34.869 ± 0.226 | 35.188 ± 0.192 | −0.319 ± 0.175 | 51.12 |
| Six heavy files | 24 | 47.322 ± 5.407 | 45.735 ± 4.755 | 1.587 ± 2.305 | 68.57 |
| Earlier holdout, 12 | 24 | 34.873 ± 1.520 | 32.533 ± 1.762 | 2.339 ± 1.227 | 51.37 |
| Earlier unseen, 12 | 24 | 34.935 ± 2.414 | 30.183 ± 2.355 | 4.753 ± 2.107 | 52.76 |
| Development, 72 | 24 | 34.441 ± 0.996 | 31.476 ± 1.055 | 2.965 ± 0.499 | 63.83 |

Two of six heavy files regressed. The short public example exposes the
cost of extra source on a batch with nearly no search. In 80 fresh
command-line startup controls the empty command took 9.435 ± 0.181 ms,
importing os added 0.025 ± 0.126 ms and ordinary shutdown added
1.267 ± 0.131 ms over immediate exit. A first compile of main.py cost
3.632 ± 0.183 ms above reading its bytes. The isolated 500-pair test in C
measures repeated compilation inside one running interpreter.

For correctness, the main program and all 12 default laboratory programs
passed every suite listed in the README. Ten additional parameter
settings passed the exhaustive, small and generated solver comparisons.
The permutation tests preserve the optimum by relabeling bijectively and
adding only rows dominated by existing rows. File tests launched each
solver from a different working directory than the source directory.

## Reproduction of the screens

Run the README generation and verification commands first. Use `uptime`
before each timing command. The comma options on in-memory screens set
the corresponding experimental globals. The entry uses no such switches.

```sh
uptime
"$PY" -P -s tests/ablate.py 64 16
uptime
"$PY" -P -s tests/strategy.py lab/second.py lab/weights.py,mode=0 48
uptime
"$PY" -P -s tests/strategy.py lab/second.py lab/weights.py,mode=2 48
uptime
"$PY" -P -s tests/survey.py training 14 fixed,spread-,spread+ lab/second.py lab/weights.py,mode=2 lab/weights.py,mode=2,bump=1
uptime
"$PY" -P -s tests/survey.py training 10 fixed,spread-,spread+ lab/hybrid.py,method=0 lab/hybrid.py
uptime
"$PY" -P -s tests/survey.py training 8 all lab/second.py lab/extended.py,tie=-1 lab/multi.py,tie=-1,probes=16
uptime
"$PY" -P -s tests/compile.py lab/second.py main.py lab/weights.py lab/hybrid.py
uptime
"$PY" -P -s tests/distribution.py lab/second.py main.py 24 public hard holdout unseen training
"$PY" -P -s tests/nodes.py main.py lab/*.py
"$PY" -P -s tests/coverage.py tests/examples/p1-practice.in tests/examples/p2-large.in tune training blind
```

## Three next experiments

1. Rank the short remainders by a pair of cheap features, their weight
   and the number of usable choices through the top point. Measure the
   fraction of three-row probes that succeed per microsecond.
2. Reuse the live group count to cap how many rows can still attain K
   when only a few rows have that length. Test this first at the expanded
   starts where one rejection can remove a large subtree.
3. Measure whether building only the first pivot's projection dictionary
   up front and filling the others on demand reduces setup on instances
   solved by the first few starts. Include the compile cost in the result.
