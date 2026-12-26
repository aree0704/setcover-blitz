# Set Cover Blitz in pure Python
[![make.fun](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/aree0704/setcover-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/aree0704/setcover-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

## Method

Run `python3.13 -P -s main.py`. The entry reads the sole `<id>.in`
under `/input` and writes the minimum number of subsets for each instance
to `/output/<id>.out`. The directory overrides are `MAKEFUN_INPUT_DIR`
and `MAKEFUN_OUTPUT_DIR`. Only `main.py` is needed. It splits the file
once, looks up integers from 0 through 64, disables cyclic collection
for this bounded batch and closes the output before immediate exit.

Call each subset a row. Let n be the number of points, S the sum of
row lengths and R the difference between longest and shortest rows.
Score each point by the sum of length plus two over its incident rows.
A low score puts a point at the high end of a bit mask. The highest
remaining point serves as pivot. On equal lengths, counting incident
group marks gives exactly the same ordering.

All instances use the same search. Start with unit weights. If n is
at least 25, the longest row has at least six points and R is at least
three, visit the points twice in increasing score order, using reverse
point order on ties. Increase a point's weight by one whenever every
incident row stays within the original maximum length plus two. Each
point occupies one to three adjacent bits, removed as a block.

Sort the row weights from largest to smallest. The first budget L
is the number of leading weights needed to reach total point weight.
Choose a floor F equal to the L-th weight minus one, or minus two for
R at least three, clamped at zero. A row of weight s above F owns
s−F private groups of weight units. A group's bit stays live until
one of its points is covered. During construction these bits sit
above the point bits. One OR per incidence builds both parts of the
row. Lists at different pivots share the same pair of masks for a row.

Try budgets L, L+1 and so on. Build projected pivot choices on first
use. From position 16, rows of different lengths use the raw list if
R is at most two or the weighted maximum is at least 13. Uniform rows
retain their sorted order. Below the cutoff remove dominated projections.
Always use raw lists for the last pair.

When n is at least 30, S at least 4n and the budget at least five,
expand the first two choices together. Order the surviving starts by
four times remaining weight minus the live group count, smallest first.
Keep traversal order if the budget times maximum row weight minus total
point weight is below six on equal lengths or below nine for R of one
or two. A failed start can supply a promising remainder for the next
budget, including when an owner was forced immediately before failure.

## Why it is exact

**Budgets and pivots.** A universal row gives 1, and a missing point
gives −1. Otherwise one row per point suffices. All weights are positive.
No d rows can cover more weight than the sum of the d largest row
weights. This proves both the initial lower bound and the capacity
tests deeper in the tree. Every completion contains a row through
the pivot. All higher bits have already been covered, so projecting
to the pivot and lower positions preserves the effect of a choice.
An equal projection has the same effect on live groups too, since
groups touching already covered points are dead. A projected superset
can replace a subset. Keeping unreduced lists also preserves completeness.

**Group capacity.** Deal the units of a row cyclically among its groups.
For two groups the solver alternates singletons and assigns a heavier
point to both. A third unit can be assigned to either group. Every
dead group accounts for a distinct lost unit of its owner. This remains
true when one point kills multiple groups. A row therefore gains at
most F plus its live group count. Summing over at most d distinct rows
bounds their gain by dF plus the total number of live groups. With no
groups left, dF alone suffices.

**Forced choices.** At equality every live owner is compulsory. Omitting
one loses its contribution to the upper bound, leaving too little
capacity. The entry applies this when the maximum row weight is F+1.
Here each owner has exactly one group and all point weights are one.
The owner table follows the same row order as the group bits. Taking
the highest live owner removes its points and all groups they touch
and spends one slot. The new slack cannot increase, since the row
gains at most F+1 and kills at least its own group. Each remaining
step is either forced at equality or rejected by the bound. At two
slots the exact pair routine takes over.

**Incompatibility and pairs.** Intersecting the masks of lower points
that share no row with each previously chosen point constructs a
pairwise incompatible set. Each point in that set needs a separate
row. With two slots, try each pivot row and test whether a row through
the next pivot contains the remainder. A zero remainder succeeds.
These tests also work on blocks because every incidence covers
the entire block.

**Replay.** The lightest remainder seen with two slots left belongs
to a real prefix, even if the next capacity test fails. At budget
d+1 that prefix has three slots. Up to 16 such states are tried,
or one on unexpanded trials. A success certifies a cover in budget.
A failure discards no choice from the full trial. The saved two-row
start remains eligible when the budget increases because both capacity
bounds are monotone in the number of slots. Moving it to the front
only changes order. The first successful budget is the optimum.

**Other tested variants.** The small solver caches a failed budget
for a remainder. Any smaller budget also fails on that remainder.
For a second capacity level with maximum weight W, a cover of remaining
weight w requires at least w−d(W−1) rows of full gain W when this is
positive. All private groups of such a row must be live. Aligning its
group bits and intersecting them counts these rows. With one group
per maximum row and w=dW, one full-gain row must go through the pivot.

The earlier packed search stores a gain and one spare comparison bit
per row. Subtracting incidences of newly covered points cannot borrow
across fields. Adding the guard minus a threshold sets the guard exactly
for gains meeting that threshold. Summing the smaller of d and the count
at each positive threshold gives the sum of the d largest gains, with
zero padding. If the d-th gain is t and that sum exceeds w by s,
a gain below t−s cannot participate. Every cover needs both a pivot
row and some row gaining at least the rounded-up average w/d. Either
list is exhaustive, and trying each solution under its first eligible
sibling permits removing previously tried siblings. The last test
checks actual containment.

## Local CPU

Net milliseconds per file on the supplied Python 3.13.18, December 26,
2026. The baseline is the entered revision `209cede`, saved verbatim in
`lab/entered.py`. Values show means and approximate 95% half-widths.
Positive savings favor the new entry.

| Data | Pairs per file | Entered | New | Saved |
| --- | ---: | ---: | ---: | ---: |
| Practice | 400 | 26.526 ± 0.733 | 23.046 ± 0.913 | 3.480 ± 1.161 |
| Large | 400 | 25.355 ± 0.369 | 23.878 ± 0.333 | 1.477 ± 0.339 |
| Public edges | 400 | 12.955 ± 0.602 | 11.139 ± 0.431 | 1.815 ± 0.759 |
| Mixed, 12 files | 240 | 29.076 ± 2.180 | 28.416 ± 2.509 | 0.660 ± 1.174 |
| Reserve, 240 files | 40 | 28.250 ± 0.517 | 27.763 ± 0.576 | 0.487 ± 0.215 |
| Hard, 6 files | 48 | 38.857 ± 4.108 | 38.659 ± 5.742 | 0.198 ± 2.879 |
| Generated with 12 edges | 128 | 28.642 ± 0.210 | 28.649 ± 0.290 | −0.008 ± 0.235 |

Each pair alternates order on one CPU. The driver uses user plus system
CPU from `wait4` and subtracts an adjacent empty program. Intervals
use repeated runs for a single file and equally weighted file means
otherwise. Savings use paired differences. All three public target
means were reached. The mixed and hard intervals allow either direction.
The largest observed wall time of this entry in the table was 107.16 ms.
There is no general runtime guarantee for an exponential search.

Removing the packed branch reduced startup cost, while some dense shapes
became slower inside the solver. See [NOTES.md](NOTES.md) for both
measurements. Timing varies with host load. The local maker distributions
and reference work limits approximate the contest. Hidden tests,
official CPU and rank remain unknown.

## Reproduce

Set `PY` to the Python executable and `KIT` to the official kit directory.
Run sequentially from the repository root. Only copy the examples.
The public runner writes into `MAKEFUN_OUTPUT_DIR` or `out/`.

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
"$PY" -P -s tests/coverage.py tests/examples/p1-practice.in tests/examples/p2-large.in verify hard training reserve
"$PY" -P -s tests/paired.py process 400 all lab/entered.py main.py
"$PY" -P -s tests/bench.py lab/entered.py main.py -d tune --mixed-only -r 240
"$PY" -P -s tests/bench.py lab/entered.py main.py -d reserve --mixed-only -r 40
"$PY" -P -s tests/bench.py lab/entered.py main.py -d hard --mixed-only -r 48
"$PY" -P -s tests/bench.py lab/entered.py main.py -d edge --mixed-only -r 128
```

All 11 retained programs agreed on 65,812 exhaustive families through
four points, 100,000 random small cases, 3,150 generated instances across
all seven makers and 12 edge cases. A union dynamic program checks small
cases. An independent search using the original point order checks the
generated answers. Each program matched 589 files byte for byte, including
the generated suite, with 33,776 answers per program. Each passed another
13,712 relabeled and shuffled cases and 13,712 padded with redundant
rows to 64. The suites overlap.

## Licence

MIT. See [LICENSE](LICENSE).
