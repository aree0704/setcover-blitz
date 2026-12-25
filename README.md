# Set Cover Blitz in pure Python
[![make.fun](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/aree0704/setcover-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/aree0704/setcover-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

## Method

Run `python3.13 -P -s main.py`. The entry reads the sole `<id>.in` in
`/input` and writes one decimal minimum per instance to `/output/<id>.out`.
Override these directories with `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR`.
The entry uses just `main.py`. It splits the input once, looks up byte strings
for 0 through 64, disables cyclic collection for this bounded batch and
closes the output before exiting.

Call a subset a row. Score a point by summing row length plus two over
rows containing it. Put the lowest score at the high end of the bit mask.
The bit length of the uncovered mask gives the pivot without a scan.
Store projected complements by pivot, remove dominated choices lazily
and use a direct containment loop for the last pair. For pivots at bit
length 24 or higher with a row capacity of at least 13, sorting suffices.

Let n count points, m count rows, K be the longest length and L the first
number of longest rows whose lengths sum to at least n. Try increasing
budgets from L, raising the starting budget if integer weights justify it.
Most instances use live groups to track wasted capacity. Try weights when
total incidence is at most 6n, 2m ≤ 3n, row lengths span at least three
and LK − n ≥ 3. Starting at one per point, make two passes from low score
to high, adding one whenever all incident rows have room under W = K + 1.
Stop at 90 bits. Use weights if their sum reaches (L − 1)W. Otherwise use
groups. These thresholds choose the cost of the bound.

For group searches at depth at least five, n ≥ 30 and incidence at least
6n, expand the first two choices together. With incidence at least 9n
and slack at least five, order the starts by points left, then by second
choice index and the remaining masks. Within each failed start remember
the smallest remainder reached just before the last pair, even when it
exceeds the pair's capacity. At the next budget, give up to 16 such
remainders three rows each. If needed, search normally, trying the best
previous start first. Without a list, try just one remembered remainder.

## Why it is exact

**Existence and budgets.** A point absent from every row forces −1.
Otherwise one row per point suffices, and a full row gives answer one.
The union of d rows has size at most the sum of the d largest lengths.
This proves the initial bound and the capacity check on descendants.
Above L, n itself is a safe cap. The first successful budget is optimal.

**Masks and branching.** Every completion has a row containing the pivot.
Take that row first. All higher points are covered, so restricting rows
to the pivot and lower points preserves their effect. Equal projections
also kill the same live groups because covered points have already killed
their groups. A containing projection can replace a contained one without
losing any point. Sorting complements by increasing size puts possible
dominators first. Skipping this filter retains all options. Each choice
clears the pivot. A zero remainder is success. Expanding two levels together
enumerates the same branches up to safe capacity checks.

**Incompatibility.** Each point has a mask of lower points sharing no row
with it. Picking the highest remaining candidate and intersecting with
its mask builds a set of pairwise incompatible points. Each requires a
different row. In the pair test, three such points suffice for rejection.
For the last row, any incompatibility with the pivot rules out success.
Otherwise the loop tests actual containment in a row through that pivot.

**Live groups.** Use floor B one below the L-th largest length, subtracting
one more when positive for incidence at least 9n and spread at least three.
For each row of size B + e with e positive, partition its points into e
disjoint nonempty groups, with separate bits for each row. Each retired
group costs its owner at least one distinct covered point. So d rows add
at most dB plus the total number of live groups. After all groups die, dB
alone remains valid. In the last pair K is a safe final-row cap whenever
any group remains.

**Weighted masks.** A point of weight w occupies w adjacent bits. Operations
clear complete blocks, so the highest set bit still identifies a point
and one population count gives remaining weight. Every increment preserves
the cap W on each row. Thus d rows remove at most dW, and a total weight S
requires at least ⌈S/W⌉ rows. The weighted path uses this bound without any
group arithmetic. With unit weights and no live bonuses the same proof
gives the ordinary size bound.

**Reusing a failure.** At a failed budget t, each saved remainder and its
live mask follow an actual prefix of t − 2 choices. Three actual rows that
finish it prove a cover of at most t + 1 rows. No conclusion follows from
a failed probe. The exhaustive trial still runs. A previously listed
start stays eligible as all capacity limits are nondecreasing with budget.
Moving it to the front preserves the list. Neither the choice of a promising
remainder nor the probe limit can discard a solution.

**Experimental bounds.** At zero slack under a uniform length cap, every
selected row must be full length and untouched. For floor K − 1 each
live group identifies such a row. With one row left and exactly K points,
any surviving full row finishes. In the weighted controls the maximum
gain on a pivot prefix bounds actual gain. If that upper bound plus the
best capacity for all later rows falls short, candidates with still smaller
gain also fail. Zero-price points retain a separate coverage bit and must
still be covered. A failed-state cache may reject the same remainder with
any smaller budget.

## Measured CPU

On Linux with Python 3.13.18, `taskset` pinned both programs to the same
logical CPU. Each alternating pair ran the old and new programs once each,
with a fresh empty Python process after each one. We measured whole-process
user plus system CPU via `wait4`, including parsing, compilation and file I/O,
and subtracted the adjacent empty run. Values are ms per file with approximate
95% intervals. Savings use paired differences. Single-file estimates use
repetitions. Multi-file estimates give equal weight to file means. The
interval multiplier is the two-sided Student t value through 12 samples and
a conservative 2.18 above that.

| Data | Files | Pairs per file | Previous, lab/second.py | New, main.py | Saved |
| --- | ---: | ---: | ---: | ---: | ---: |
| Practice | 1 | 80 | 30.559 ± 0.076 | 28.140 ± 0.101 | 2.419 ± 0.133 |
| Large | 1 | 80 | 29.144 ± 0.204 | 27.127 ± 0.414 | 2.017 ± 0.419 |
| Mixed | 12 | 80 | 35.300 ± 3.228 | 33.326 ± 2.901 | 1.975 ± 0.782 |
| Fresh holdout | 180 | 32 | 35.444 ± 0.681 | 32.366 ± 0.675 | 3.078 ± 0.325 |

The practice mean is 4.14 ms above the 24 ms goal. The holdout was generated
after freezing the entry. Of 180 file means, 171 improved and nine regressed.
Separate unadjusted per-file intervals indicated 162 gains, six losses and
12 inconclusive differences. The largest mean loss was 2.172 ± 0.427 ms.
The greatest wall time for the entry in these four comparisons was 118.08 ms.
Search remains exponential. The generator approximates the seven makers
and calibrates work by row trials in an independent solver. Hidden inputs,
official CPU times and ranking are unknown. See [NOTES.md](NOTES.md) for
the ablations and other batches.

## Reproduce

Set `KIT` to the kit directory and `PY` to the Python 3.13 executable.
Run sequentially from this directory with a fresh `.work` for new data.
The public runner creates an isolated input directory for each run and
uses `MAKEFUN_OUTPUT_DIR` or `out/` for the answers.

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
"$PY" -P -s tests/files.py --all public verify tune hard edge holdout unseen training blind
"$PY" -P -s tests/permute.py blind main.py lab/*.py
uptime
"$PY" -P -s tests/bench.py lab/second.py main.py -r 80
uptime
"$PY" -P -s tests/distribution.py lab/second.py main.py 32 blind
```

All 13 programs agreed on 65,812 exhaustive families over one through four
points, 100,000 random cases with five through nine points, 3,150 generated
cases across all seven makers and 12 public edge cases. A dynamic program
over unions checks the small cases. An independent search with the original
point numbering checks larger cases. File tests matched byte for byte on
349 files with 20,064 cases per program, including the same 3,150 cases.
Each solver also passed 10,248 relabeled and shuffled cases, then another
10,248 with the row count padded to 64. Empty rows, duplicates and subsets
of existing rows leave the optimum unchanged.

## Licence

MIT. See [LICENSE](LICENSE).
