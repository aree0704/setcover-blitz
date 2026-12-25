# Set Cover Blitz in pure Python
[![make.fun](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/aree0704/setcover-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/aree0704/setcover-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

## Method

Run `python3.13 -P -s main.py`. The entry reads the sole `<id>.in` in
`/input` and writes one number per instance to `/output/<id>.out`.
Set `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` to use existing local
directories. The contest program consists of `main.py` alone.

The reader splits the file once and maps decimal byte strings to integers.
Each point gets a score equal to the sum of row length plus two over its
incident rows. Assign the smallest score the highest bit. The bit length of
the remaining set then identifies the next pivot. Build a dictionary per
pivot mapping removal masks to the groups that survive the choice.

Let L be the smallest number of longest rows whose lengths sum to at least
the universe size. Try row budgets from L upward. Search depth first, using
bounds on remaining capacity and incompatible points. Cache undominated
choices when a pivot is first expanded. The last two rows use a shorter
loop with a direct containment check against the raw dictionary.

For average incidence at least nine, break equal-size ties in favor of
covering high bits. If the budget is at least five and the budget times
the maximum row length exceeds the universe size by at least five, these
dense cases expand two levels together. Try pairs leaving fewer points
first, then prefer an earlier second choice. These rules affect order only.
The output is closed before immediate process exit. Cyclic garbage
collection stays off for this single bounded batch.

## Why it is exact

**Existence and capacity.** A point in no row makes a cover impossible.
Otherwise one witness per point gives a cover of size at most the number
of points. A full row gives answer one. Any d distinct rows cover at most
the sum of the d largest lengths, which proves the initial and recursive
capacity bounds. For budgets above L, the universe size itself is a safe
cap. Increasing budgets therefore find the minimum at the first success.

**Branching and projection.** Every completion must include a row through
the pivot. Choose it first. All higher bits have already been covered, so
two rows with the same projection remove the same remaining points. They
also have the same effect on live groups because any omitted points have
already retired all groups they touch. A contained projection can always
be replaced by a containing projection. Sorting complements by increasing
size allows this test against previously retained choices. Projecting once
is safe for every later state with that pivot. Each step clears the pivot.
Expanding two levels visits the same choices, subject to the same valid
capacity bounds. A zero remainder is accepted immediately.

**Incompatible points.** The mask for p contains just lower points sharing
no row with p. Starting with p and intersecting the candidate set with
each chosen point's mask builds a pairwise incompatible set. Each member
requires a different row. For a pair, finding a third member is enough
to reject. For the final row, incompatibility with the top point rules out
a finish. Otherwise the algorithm checks actual containment. These tests
need no maximum packing.

**Live groups.** The floor B is one less than the L-th largest length.
For dense cases with a size spread of at least three, lower it once more
if positive. Partition a row of size B + e, e positive, into e disjoint
nonempty groups. Use separate bits for each row's groups. Any covered point
retires all groups containing it. Within a row, each retired group accounts
for at least one distinct lost point. Its gain is therefore at most B plus
its number of live groups. The union of d remaining rows adds at most dB
plus the total live group count. When all groups retire, dB stays valid for
every descendant. Using the original maximum length for the last row while
some groups survive only weakens the bound.

**Experimental controls.** A greedy ceiling has a witness, as does an
exchange that explicitly covers the remainder. At zero slack all rows
must be full length and disjoint on remaining points. With one spare unit
a row can lose at most one point. A pair's union on the pivot prefix bounds
its gain. Rebuilding removes only covered points and dominated choices.
If s bonuses are essential among g live groups, at least one owner of any
g − s + 1 groups must be chosen. The two-level experiment also counts
untouched full rows, each of which can contribute at most one point above
the second-highest capacity level. These are separate lab trials.

## Measured CPU

Local Linux, Python 3.13.18, one pinned CPU, 16 alternating pairs per file
in each of two runs. The control is the previous entry in `lab/first.py`.
Each number is user plus system milliseconds per batch after subtracting a
fresh empty program. Savings are paired differences. Intervals are
approximate 95% intervals across file means for generated sets and across
repetitions for a single public file.

| Run and data | First | Revised | Saved |
| --- | ---: | ---: | ---: |
| A practice | 55.39 ± 1.36 | 33.71 ± 2.47 | 21.68 ± 1.43 |
| A large | 52.11 ± 4.35 | 31.44 ± 2.21 | 20.67 ± 2.23 |
| A mixed, 12 files | 58.12 ± 6.28 | 37.55 ± 3.70 | 20.57 ± 3.55 |
| A fresh holdout, 12 files | 57.55 ± 3.95 | 37.31 ± 2.94 | 20.24 ± 3.46 |
| B practice | 55.58 ± 2.09 | 33.04 ± 1.01 | 22.54 ± 1.52 |
| B large | 49.65 ± 1.40 | 31.65 ± 2.13 | 18.00 ± 2.41 |
| B mixed, 12 files | 55.46 ± 6.15 | 35.64 ± 3.49 | 19.82 ± 3.40 |
| B fresh holdout, 12 files | 57.05 ± 4.17 | 36.55 ± 2.60 | 20.51 ± 3.01 |

The 28 ms practice goal remains open. The largest revised wall time in
these comparisons was 126.71 ms. Six heavier files averaged 48.47 ± 5.54
ms of net CPU. The synthetic generator approximates the hidden workload.
No hidden test, grader speed or ranking has been verified. Search remains
exponential in the worst case. See [NOTES.md](NOTES.md) for experiments.

## Reproduce

Set `KIT` to the kit directory and `PY` to the Python 3.13 executable.
Use a fresh `.work` for new seeds. Run the scripts sequentially from this
directory. They share a scratch input directory. The public runner defaults
to `out/` and honors `MAKEFUN_OUTPUT_DIR`.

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
"$PY" -P -s tests/files.py --all public tune holdout hard edge unseen verify
uptime
"$PY" -P -s tests/bench.py lab/first.py main.py -r 16
uptime
"$PY" -P -s tests/bench.py lab/first.py main.py -r 16 -d unseen --mixed-only
```

All 13 programs passed 65,812 exhaustive families on 1 to 4 points,
100,000 small random instances, 3,150 cases across seven makers and the
12 public edge cases. A union dynamic program checks small cases. An
independent solver retaining the input numbering checks larger cases.
File-level comparisons passed on 97 batches containing 5,747 instances
per program, including the same 3,150 generated cases.

## Licence

MIT. See [LICENSE](LICENSE).
