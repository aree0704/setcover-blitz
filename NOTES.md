# Revision six measurements

## Provenance and protocol

The entered program from this directory is preserved in `lab/entered.py`
(revision `209cede` as identified by the entrant). Parts of the method
came in words from the entrant's own entry in a similar contest. These
include shared masks, the density-dependent price ceiling, saving
near misses through forced picks, the lazy list policy, the start
order and the small search. I implemented and measured those descriptions
here without reading the other entry.

The [README](README.md) gives the final whole-process results and proofs.
Every timed comparison used alternating pairs on a single CPU. The host
was shared. In an early 64-pair practice run the empty program itself
averaged 24.161 ms, against 10.505 ms in the final 400-pair run.
Compare within pairs. Absolute times from different runs can drift.
Intervals use the common benchmark helper, with the small-sample t
multiplier through 12 observations and 2.18 thereafter. No adjustment
was made for selecting settings after many comparisons.

Development used the 72 training files and public data. The 240 reserve
files were retained from the previous revision. They were evaluated
after freezing this candidate and were already seen for evaluation in
that earlier round. The 12 mixed files are the existing tune set.
The comparisons below use original row and point order, including
impossible and universal-row cases. The in-memory driver checks every
answer, times solver calls including setup and disables cyclic collection
inside timed blocks. Node counts are separate monitoring passes counting
entries to search, pair, tight and related routines. An inlined transition
or packed two-row loop need not generate another call.

## Rebuild and isolate the changes

Each line is paired with its predecessor in `lab/frame.py`, starting
from the entered file. Training has 12 rounds per file, public files
80 each. Deltas are new minus previous in ms. The initial move to a
single frame also replaces the packed path, changes the pair lists and
makes projection lazy. Its number includes all those costs. The
separate packed test below isolates the dense cases.

| Step | Training delta | New training calls | Practice delta | Large delta | Edges delta |
| --- | ---: | ---: | ---: | ---: | ---: |
| Single frame, previous weighting policy | +3.108 ± 0.877 | 1,486,339 | −0.227 | +2.007 | −0.105 |
| Include dense pricing and use +1 below 6n, +2 above | −1.063 ± 0.414 | 1,412,783 | −0.660 | −0.797 | +0.666 |
| Force owners without keeping the failed two-row state | +1.385 ± 0.460 | 1,507,702 | +1.148 | +0.655 | +0.498 |
| Save that state before testing its bound | −0.973 ± 0.328 | 1,419,065 | −1.343 | −0.728 | −0.898 |
| Raw lists from position 16 on eligible systems | +0.008 ± 0.350 | 1,458,859 | +1.111 | −0.627 | −0.955 |
| Rank starts even at small slack | −0.261 ± 0.325 | 1,427,064 | −0.928 | +3.068 | +0.319 |
| Tiny path with failed-budget cache | −0.318 ± 0.255 | 1,431,564 | −0.329 | +0.117 | +1.094 |

The last row's small-case subset alone went from 0.210 to 0.106 ms.
The public edge file contains only five cases below 25 points and four
requiring search. The tiny path saved 0.091 ms on this group in a
separate 96-round public comparison. It did not explain the multi-ms
gap. The final solver omits that extra code and uses one initialization.
The 16-remainder replay was already present in the entered version.

```sh
set -- lab/frame.py,WEIGHT=2,FORCE=0,RAW=0,SORT=0,TINY=0 \
       lab/frame.py,FORCE=0,RAW=0,SORT=0,TINY=0 \
       lab/frame.py,FORCE=1,RAW=0,SORT=0,TINY=0 \
       lab/frame.py,RAW=0,SORT=0,TINY=0 lab/frame.py,SORT=0,TINY=0 \
       lab/frame.py,TINY=0 lab/frame.py
"$PY" -P -s tests/controls.py "$@"
"$PY" -P -s tests/paired.py public 80 steps lab/entered.py "$@"
"$PY" -P -s tests/paired.py training 12 steps lab/entered.py "$@"
```

## Decisions from the paired experiments

* **Forcing.** In the first frame forcing with replay still cost
  0.145 ± 0.220 ms against no forcing over 18 training rounds. Move the
  test to the parent, where remaining weight and capacity have already
  been computed. In `lab/levels.py` this saved 0.743 ± 0.199 ms on
  uniform and close rows over 16 rounds. Raw high-position lists saved
  0.382 ± 0.158 on those shapes. Extending forcing into pair search
  cost 0.008 ± 0.031. Keep forcing only for a maximum one unit above
  the floor. Finish with raw pair search after recording the remainder.
* **Pricing.** Raising the sparse ceiling from longest plus one to
  longest plus two saved 0.041 ± 0.037 ms on sparse training cases in
  30 rounds. Higher ceilings of three and four cost 0.381 and 0.796 ms
  on medium and sparse cases combined in another comparison against
  the entered solver. Keep plus two including dense cases. Skip pricing
  below 25 points. With two groups, heavier points touch both groups
  and singletons alternate. The strict cyclic variant in the first
  frame also advances parity for weight three.
* **Ordering.** On regular rows, preserving traversal order below a
  slack of six cost 0.198 ± 0.222 ms on training in the second frame.
  A threshold of nine cost 0.649 ± 0.375. The latter helped large by
  2.002 ms but cost practice 2.504 ms. Those regressions concentrated
  on uniform rows. Retain the entered thresholds of six on equal
  lengths, nine on spread one or two, and zero otherwise. Also sort
  equal-length pivot options at high positions. The public comparisons
  influenced the policy.
* **Second level.** In `lab/levels.py` align the private-group bits of
  each maximum row at their first position, intersect the shifted
  bitsets and count full-gain owners only when remaining weight exceeds
  d(W−1). The extra test cost 0.101 ± 0.072 ms over 24 training rounds
  across the five nonuniform large shapes. In `lab/light.py`, testing
  for a full-gain pivot row at zero slack reduced training calls from
  1,421,465 to 1,396,127 but cost 0.164 ± 0.096 ms. Checking only above
  three slots cost 0.098 ± 0.066. Drop both.
* **Retry cost.** `tests/retry.py` measured three-row extensions on the
  next budget, taking the median of 11 runs per candidate. It excluded
  dense and small shapes. Of 2,138 retry lists, 1,568 contained a
  solution. Trying at most 1, 4, 8, 16 or 32 states solved 1,177,
  1,488, 1,553, 1,567 or 1,568 lists. Among solvable lists with multiple
  options, fit on 1,041 and validate on 365 from every fourth file.
  Ranking by 16 times weight minus 17 times live count reduced cumulative
  replay CPU from 18.045 to 16.011 ms on fitting data and 5.169 to
  4.708 on validation. The full solver saved only 0.079 ± 0.106 ms
  per training batch and cost 0.185 and 0.212 on practice and large.
  Earlier successes, ordering costs and subsequent full searches also
  matter. Keep 16 lightest remainders and their best original start.
* **Packed fields.** A 32-round dense-only comparison gave the entered
  packed solver a 0.805 ± 0.305 ms in-memory advantage over the first
  frame across the training files. The hybrid in `lab/hybrid.py`
  retained packing, and its 112-pair process test changed practice,
  large and edges by +0.162, +0.469 and −0.716 ms. The shorter grouped
  candidate in `lab/light.py` saved 2.435, 0.838 and 1.762 respectively
  in 180 pairs against the same baseline, and 0.341 ± 0.473 on training
  in 12 pairs per file. The solver-only advantage for dense rows did
  not justify compiling the packed implementation for every file.
  The entry drops it. Its residual cost on dense shapes appears below.

The intermediate `lab/sprint.py` inlines the forced chain. Its training
delta was −0.072 ± 0.274 ms in 18 rounds. `lab/owner.py` uses a separate
owner routine, projected dictionaries and narrower eligibility. It saved
0.548 ± 0.284 ms in 16 in-memory training rounds, but the paired process
changes on practice and large were +0.040 ± 0.558 and −0.228 ± 0.532.
The final entry uses the shorter shared lists from the light candidate,
without the second-level check or experiment switches. The older third,
fourth and staged versions remain for the historical comparison drivers.

```sh
"$PY" -P -s tests/paired.py training 32 dense3-4,dense5+ lab/entered.py lab/frame.py
"$PY" -P -s tests/paired.py training 16 close,equal3-6,equal7+ \
  lab/levels.py,SECOND=0 lab/levels.py,SECOND=0,FORCE=0 lab/levels.py,SECOND=0,RAW=2
"$PY" -P -s tests/paired.py training 24 medium,sparse,dense3-4,dense5+,close \
  lab/levels.py,SECOND=0 lab/levels.py
"$PY" -P -s tests/paired.py training 12 all lab/light.py,PIVOT_TEST=0 lab/light.py lab/light.py,CHECK=3
"$PY" -P -s tests/retry.py 11
"$PY" -P -s tests/paired.py training 12 all lab/levels.py,SECOND=0 lab/levels.py,SECOND=0,PRICE=17
"$PY" -P -s tests/paired.py public 104 quick lab/levels.py,SECOND=0 \
  lab/levels.py,SECOND=0,THRESHOLD=6 lab/levels.py,SECOND=0,THRESHOLD=9
```

## Results by shape

Classify small first (n below 25). Then separate equal rows by maximum
length, then spread one or two. For larger spreads classify by S/n,
the mean number of incidences per point. Sparse is below six, medium
is six to below nine, dense is at least nine. Separate dense rows by
spread. Each mean is over files containing that shape. For the process
test, extract that shape's instances from each original training file
in order, preserving the original point order. Run each such file in
12 alternating pairs. This charges each shape its own fixed cost.
The numbers cannot be summed to obtain a mixed batch time.

| Shape | Files | Entered ms | New ms | New minus entered |
| --- | ---: | ---: | ---: | ---: |
| Small | 72 | 2.197 | 1.641 | −0.556 ± 0.059 |
| Equal ≤6 | 72 | 7.500 | 6.536 | −0.964 ± 0.147 |
| Equal ≥7 | 71 | 5.831 | 5.395 | −0.436 ± 0.090 |
| Spread 1–2 | 72 | 6.060 | 5.177 | −0.883 ± 0.200 |
| Sparse | 72 | 4.387 | 3.975 | −0.413 ± 0.102 |
| Medium | 72 | 5.837 | 5.302 | −0.535 ± 0.073 |
| Dense spread 3–4 | 50 | 3.338 | 2.980 | −0.358 ± 0.216 |
| Dense spread ≥5 | 72 | 6.185 | 6.184 | −0.001 ± 0.275 |

All whole-process means are at least as fast on this split. The last
difference is unresolved. The following reserve comparison uses 10 pairs
per file with the solver already loaded. It measures the work contributed
by each shape inside a larger file. The slower individual shapes are a
real tradeoff. In particular a file containing unusually many dense
instances could regress.

| Shape | Cases | Entered calls | New calls | Entered ms | New ms | New minus entered |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Small | 1,002 | 5,417 | 6,320 | 0.200 | 0.199 | 0.000 ± 0.004 |
| Equal ≤6 | 2,250 | 1,174,002 | 1,182,455 | 4.954 | 4.531 | −0.424 ± 0.072 |
| Equal ≥7 | 1,030 | 669,463 | 672,134 | 3.754 | 3.870 | +0.116 ± 0.041 |
| Spread 1–2 | 2,630 | 698,514 | 732,801 | 3.803 | 3.491 | −0.312 ± 0.086 |
| Sparse | 2,230 | 412,851 | 413,648 | 2.326 | 2.354 | +0.028 ± 0.008 |
| Medium | 2,135 | 877,336 | 880,349 | 3.766 | 3.813 | +0.047 ± 0.024 |
| Dense spread 3–4 | 304 | 107,991 | 215,298 | 1.185 | 1.381 | +0.196 ± 0.106 |
| Dense spread ≥5 | 2,131 | 227,774 | 670,973 | 4.247 | 4.747 | +0.500 ± 0.147 |
| Overall | 13,712 | 4,173,348 | 4,773,978 | 23.870 | 23.969 | +0.099 ± 0.215 |

In memory on training the overall change was +0.111 ± 0.392 ms over
16 rounds. Compilation in a warm interpreter took 2.253 ± 0.011 ms
for the entered version and 1.821 ± 0.011 for the new one, a paired
saving of 0.432 ± 0.014 over 500 rounds. Fresh interpreter probes on
the new source estimated compilation at 3.896 ± 0.099, import of os
at −0.023 ± 0.089 (indistinguishable from zero), and normal shutdown
at 1.202 ± 0.096. The final reserve process comparison saved
0.487 ± 0.215 ms per file over 9,600 pairs.

```sh
"$PY" -P -s tests/paired.py training 16 all lab/entered.py main.py
"$PY" -P -s tests/paired.py reserve 10 all lab/entered.py main.py
"$PY" -P -s tests/shape_files.py training 12 lab/entered.py main.py
"$PY" -P -s tests/compile.py lab/entered.py main.py
"$PY" -P -s tests/startup.py
```

## Verification and limits

The reserve audit verified 283,916 owner mappings, 2,842,173 reached
states and 169,820,799 row capacity inequalities. Independently walking
the tight chains counted 464,036 forced picks. In 104,056 cases the
bound failed at two remaining slots, where the new code can save a
remainder before rejection. All outputs matched the reference.
The README lists the independent suites and overlap. Official grading,
hidden data, board position and a global worst-case runtime remain
unverified. The mixed mean also exceeded the earlier 28 ms target.

## Next experiments

1. Test a smaller dense gain representation sharing the grouped row
   masks and measure the extra compilation on each full mixed file.
2. Measure a low-cost way to order raw, wide, equal-length choices
   without building projected dictionaries at high pivots.
3. Fit the replay policy against the cost of the **entire next budget**,
   including a full search after all retries fail, on fresh training
   and validation files.
