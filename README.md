# Set Cover Blitz in pure Python
[![make.fun](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/aree0704/setcover-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/aree0704/setcover-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

## Method

Run `python3.13 -P -s main.py`. The entry reads the sole `<id>.in` in
`/input` and writes one decimal minimum per instance to `/output/<id>.out`.
Set `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` to override the directories.
The entry needs only `main.py`. It splits the input once, looks up integers
from 0 to 64, disables cyclic collection for the batch and closes the
output before exiting.

Call a subset a row. Put the rarest points at the high end of a mask.
The ranking score is the sum of row length plus two over incident rows.
For equal lengths the population of the group mask gives the same order.
The bit length of the uncovered mask selects the pivot in constant time
at these input sizes.

Let n be the number of points, S the sum of row lengths and R the
difference between longest and shortest rows. Try increasing row budgets
from the first one whose largest rows have enough total capacity.

* For R at least 3, S at least 9n and first budget at least 3, track
  every row's current gain in a separate field of one integer. Branch
  on a pivot or on the shorter list of rows with at least average
  required gain.
* For R at least 3, S below 9n, n at least 25 and longest length at
  least 6, give every point weight one, then make two passes in rarest
  first order. Increase a weight if every incident row stays within
  the original longest length plus two. Recompute capacities by weight.
* All remaining instances use unit weights. Both grouped paths share
  one initialization and search. Point weights occupy consecutive bits.
  A row gets one private group for each weight unit above a floor.
  The floor is the last row capacity in the first budget minus one,
  or minus two for R at least 3, clamped at zero.

During setup the group marks sit above the point bits. A single OR per
incidence builds both parts of a row. Search keeps uncovered points and
live groups separately so both populations are cheap. At a pivot, build
a list of distinct projected choices on demand. Skip quadratic dominance
checks at high positions on regular systems and on very wide rows.

On larger systems (n at least 30 and S at least 4n), expand the first two
choices together for budgets of five or more. Rank starts by four times
remaining weight minus live group count, ascending. On uniform and nearly
uniform systems keep traversal order when budget times maximum weight
minus total weight is below 6 and 9 respectively. Save the lightest
two-row remainder for each failed start. Give up to 16 of those
remainders three rows on the next trial, then try the best saved start
first in the full search. Unexpanded trials save one remainder.

## Why the answer is exact

**Budgets.** A missing point gives −1. A universal row gives 1.
Otherwise one incident row per point suffices. All weights are positive
and covering a point covers its entire block. No d rows cover more
weight than the sum of the d largest row weights. This proves the
initial lower bound and all subsequent capacity cuts. The first
successful budget is optimal.

**Choices and replay.** Every completion contains a row through the
pivot. Higher bits have already been covered. Rows with equal projections
remove exactly the same remaining points. A superset can replace a
subset without increasing cost. Omitting this reduction merely keeps
more choices. A chain built by intersecting the masks of points sharing
no row with each successive pivot needs one distinct row per point.
For two rows the solver tries a pivot row and checks whether one row
contains its remainder. Each saved prefix was reached by real choices
and leaves exactly two budget slots. Replaying it with three slots
costs at most the new budget. A failed replay never removes any start.
All ordering and routing decisions preserve a complete search.

**Groups.** For row weight w and floor F, partition its units into
max(0,w−F) private groups when w exceeds F. With two groups, assign
one unit of each heavier point to each group, alternate singletons
and assign any third unit to either group. Larger partitions use
round-robin assignment. A group dies when any of its points is covered.
Each dead group accounts for a distinct lost unit in its owner, even
if one point kills several groups. Thus residual gain is at most F
plus that row's live groups. Summing over at most d distinct rows
gives the bound dF plus all live groups. When no group survives the
solver can use F alone. The masks at equal projections agree on live
groups since any differences touch only already covered points.

**Packed gains.** Each field has a guard bit above a payload large
enough for the longest row. Summing incidence vectors counts uncovered
points in each row. Subtracting the incidences of just the newly covered
points cannot borrow across fields. Adding guard minus k in every field
sets its guard exactly for gains at least k, without overflow.
For each level k below or equal to the gain ceiling, the top d gains
contribute min(d, number at least k) units at that level. Subtracting
missing units from d times the ceiling therefore computes their sum
with zero padding. If the sum exceeds the requirement by s and the
d-th gain is t, a row below t−s cannot enter a feasible completion.
Gains only decrease as the search descends.

Every completion contains a pivot row and some row gaining at least
the remaining size divided by d, rounded up. Either list suffices.
Excluding already tried siblings assigns each solution to its first
chosen candidate. With two slots, try every eligible half-sized or
larger gain and check containment of the tail. The last containment
test may use any original row. It still certifies a cover in budget.

**Experimental bounds.** In `lab/stages.py` and `lab/bounds.py`,
equality in the group bound forces every live owner. Omitting one
loses at least one unit of capacity. Taking an owner removes its points
and all touched groups, consumes one slot and permits the same argument
again. With slack one, either include a chosen owner or omit it. Omission
is possible only for an owner with one live group. Removing that group
makes the bound tight for solutions omitting the owner. Allowing an
extra row choice in the final containment search is safe because every
success still covers the remainder within budget.

Two owners sharing a **still uncovered** point lose at least one unit
between them, whether either is omitted or both are taken. Summing
this loss over owner-disjoint pairs is valid by bounding the union
of each pair separately. Two such pairs exclude a slack-one completion.
In `lab/saturated.py`, when d slots must each gain the maximum width,
only full-width rows disjoint from covered points can participate.
For rows with one group each, those are exactly the live owners.
Intersecting them with the pivot incidence is exhaustive. These
experimental shortcuts are excluded from the final entry on timing.

## Local CPU

Net milliseconds per batch on the supplied Python 3.13.18, December 26,
2026. Values are means with approximate 95% half-widths. Savings use
paired observations. The reference here is the frozen fourth revision.

| Data | Pairs per file | Fourth | Entry | Saved |
| --- | ---: | ---: | ---: | ---: |
| Practice | 320 | 29.086 ± 0.339 | 25.872 ± 0.295 | 3.214 ± 0.355 |
| Large | 320 | 25.574 ± 0.127 | 24.053 ± 0.169 | 1.522 ± 0.152 |
| Mixed, 12 files | 320 | 31.690 ± 2.240 | 29.714 ± 2.273 | 1.976 ± 1.059 |
| Reserve, 240 files | 56 | 30.810 ± 0.552 | 28.033 ± 0.511 | 2.777 ± 0.252 |
| Hard, 6 files | 40 | 43.384 ± 4.791 | 39.288 ± 4.031 | 4.096 ± 2.033 |
| Generated with 12 edge cases | 128 | 35.955 ± 0.302 | 28.598 ± 0.225 | 7.357 ± 0.235 |
| Public edge example | 128 | 11.576 ± 0.217 | 12.559 ± 0.166 | −0.983 ± 0.267 |

The benchmark pins fresh processes to one CPU, alternates versions
and subtracts the user plus system CPU of an adjacent empty program.
For multiple files the interval uses file means. For a single file
it uses repeated runs. The slowest entry run in these comparisons
took 89.03 ms wall time. The 22 and 21 ms targets remain open.
Local batches approximate the makers and sizing. Hidden files,
official times, ranking and worst-case runtime are unknown. See
[NOTES.md](NOTES.md) for the experiments and limitations.

## Reproduce

Set `PY` to the interpreter executable and `KIT` to the kit directory.
Run sequentially from the repository root. In a fresh workspace copy
only the examples. The public runner uses `MAKEFUN_OUTPUT_DIR` or `out/`.

```sh
mkdir -p tests/examples .work
cp "$KIT"/examples/input/*.in "$KIT"/examples/reference/*.out tests/examples/
"$PY" -P -s tests/run_public.py
"$PY" -P -s tests/reference.py
"$PY" -P -s tests/verify.py main.py lab/*.py
"$PY" -P -s tests/generate.py tune 10817 12
"$PY" -P -s tests/generate.py holdout 624103 12
"$PY" -P -s tests/generate.py unseen 850209 12
"$PY" -P -s tests/generate.py hard 911000 6 hard
"$PY" -P -s tests/generate.py edge 17713 1 edges
"$PY" -P -s tests/generate.py training 240100 72
"$PY" -P -s tests/generate.py blind 914300 180
"$PY" -P -s tests/generate.py reserve 1704030 240
"$PY" -P -s tests/files.py --all public verify tune hard edge holdout unseen training blind reserve
"$PY" -P -s tests/permute.py reserve main.py lab/*.py
"$PY" -P -s tests/coverage.py verify hard training reserve
"$PY" -P -s tests/bench.py lab/fourth.py main.py -r 320
"$PY" -P -s tests/bench.py lab/fourth.py main.py -d reserve -r 56 --mixed-only
"$PY" -P -s tests/bench.py lab/fourth.py main.py -d hard -r 40 --mixed-only
"$PY" -P -s tests/bench.py lab/fourth.py main.py -d edge -r 128 --mixed-only
"$PY" -P -s tests/ablate.py 128 0 main.py
```

All eight retained programs passed 65,812 exhaustive families through
four points, 100,000 random small cases, 3,150 independently checked
generated cases and 12 edge cases. The small oracle uses dynamic
programming over unions. Each version matched all 589 files byte for
byte (33,776 answers including the 3,150 generated cases). Each also
passed 13,712 relabeled and shuffled cases and another 13,712 padded
to 64 rows by adding redundant subsets. These checks overlap.

## Licence

MIT. See [LICENSE](LICENSE).
