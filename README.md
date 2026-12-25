# Set Cover Blitz in pure Python
[![make.fun](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/aree0704/setcover-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/aree0704/setcover-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

## Method

Run `python3.13 -P -s main.py`. The entry reads the sole `<id>.in` in
`/input` and writes one number per instance to `/output/<id>.out`.
Set `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` to use existing local
directories. Only `main.py` runs in the contest.

The reader builds a list of incident rows for each element. Sort elements by
decreasing frequency, breaking ties by the sum of incident row sizes. The
highest bit in the remaining universe then picks a rare element in constant
time. At first use of a pivot, project its rows onto that bit and the bits
below it. Store masks that remove the maximal projections.

Search in increasing order of the number of rows allowed. Start at the first
prefix of the largest row sizes whose sum reaches the universe size. Call
this depth L and the largest row size K.

* If at least L rows have size K, use the spare capacity dK minus the
  remaining element count to guide a search with d rows left. Specialize
  zero and one units of spare capacity. The last two choices use a direct
  subset test or a lookup of a complete row.
* Otherwise use a greedy cover as a ceiling. Try replacing its final two
  rows and one earlier row by a pair. During the proof, track capacity
  bonuses from large rows with extra bits below the element bits. Switch
  to a simpler recursion once all bonuses expire or only two choices remain.

## Why the answer is exact

**Existence and depth.** An element with no row makes a cover impossible.
Otherwise one witness row per element suffices. A whole-universe row gives
the minimum 1. Any d distinct rows cover at most the sum of the d largest
sizes. This bounds both the initial depth and each partial cover. A ceiling
from greedy or a successful replacement always has a witness. When all
smaller depths fail, the ceiling is optimal.

**Branching and projection.** Every completion contains a row through the
pivot. Such a row can be taken first. Bits above the pivot are already
covered, so deleting them cannot change the result. A row contained in
another after projection can be replaced by the larger row without
increasing the cost. The remaining bits are a subset of the same prefix
at every visit, so the cached choices stay valid. Every step clears at
least the pivot.

**Spare capacity.** With d rows left, a first row must add at least the
remaining count minus (d − 1)K elements. With one spare unit this is K − 1,
which also bounds its projected size from below. With none, every row must
have size K and be entirely inside the remaining mask. Its largest bit is
then the pivot if it covers the pivot. For a final remainder of size K
only an identical row can work. Smaller remainders need a containing row.

**Group bound.** Choose a base size B from the ranked sizes. For a row of
size B + e with e positive, split its elements into e disjoint nonempty
groups. Give each group its own bit, even across rows. A group retires
on the first hit to any of its elements. Each retired group costs its row
at least one element of potential gain, so that row adds at most B plus
its live group count. Summing over d distinct rows gives an upper bound
of dB plus all live groups. If there are G groups, the code equivalently
tests whether remaining elements plus retired groups exceed dB + G.
Projection omits only elements that already retired every group they hit.
Once all groups retire, dB stays valid. Dropping the group test near the
leaves only weakens pruning.

## Local CPU measurements

Python 3.13.18 on Linux, one pinned CPU, fresh process per batch and a
do-nothing program after each measurement. Values are user plus system
milliseconds minus the control. Intervals are approximate 95% intervals
across batch means, or across repetitions for a single file.

| Set | Batches | Runs per file | Net ms per batch |
| --- | ---: | ---: | ---: |
| Development mix | 12 | 16 | 53.60 ± 5.49 |
| Unused during tuning | 12 | 16 | 58.09 ± 6.09 |
| Heavier mix | 6 | 8 | 80.11 ± 8.40 |
| Generated edge batch | 1 | 8 | 57.94 ± 0.78 |
| Public practice | 1 | 16 | 50.52 ± 0.39 |
| Public large | 1 | 16 | 45.83 ± 0.31 |

A separate alternating comparison with the basic search measured
61.77 ± 8.50 ms for the entry and 84.41 ± 11.66 ms for the basic search.
The slowest observed entry wall time in these runs was 286.17 ms. The
28 ms target remains open. Synthetic workloads approximate the public
practice batch by independent search effort. Hidden inputs and official
grader performance are unknown. Search is exponential in the worst case.
See [NOTES.md](NOTES.md) for experiments and limitations.

## Reproduce the tests

From the repository root, set `KIT` to the official kit directory and
`PY` to the Python 3.13 executable. Use a fresh `.work` directory for new
seeds. The verification and timing scripts share a scratch input directory,
so run them sequentially.

```sh
mkdir -p tests/examples .work
cp "$KIT"/examples/input/*.in "$KIT"/examples/reference/*.out tests/examples/
"$PY" -P -s tests/run_public.py
"$PY" -P -s tests/reference.py
"$PY" -P -s tests/verify.py
"$PY" -P -s tests/generate.py tune 10817 12
"$PY" -P -s tests/generate.py holdout 624103 12
"$PY" -P -s tests/generate.py hard 911000 6 hard
"$PY" -P -s tests/generate.py edge 17713 1 edges
"$PY" -P -s tests/files.py verify tune holdout hard edge
"$PY" -P -s tests/bench.py main.py
"$PY" -P -s tests/bench.py main.py -d holdout --mixed-only
"$PY" -P -s tests/bench.py main.py -d hard -r 8 --mixed-only
"$PY" -P -s tests/bench.py main.py -d edge -r 8 --mixed-only
"$PY" -P -s tests/bench.py main.py lab/plain.py
"$PY" -P -s tests/startup.py
```

The public runner defaults to `out/`. The independent solver keeps the
original numbering, accumulates unions and tries incident rows without
projection. The small-instance oracle updates a minimum cost per union
for each input row. The differential suite covers all 65,812 families
on 1 to 4 elements including empty families, 100,000 seeded small cases,
3,150 generated instances across seven makers and 12 public edge cases.
All comparisons passed. The file-level suite also passed on 4,919 instances
in 81 batches, including the same 3,150 generated verification instances.

## Licence

MIT. See [LICENSE](LICENSE).
