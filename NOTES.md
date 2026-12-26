# Revision five experiments

## Scope and provenance

The working tree at takeover is preserved in `lab/fourth.py`. The earlier
entered version is `lab/third.py`. The entrant supplied parts of the method
in words from their own entry in a similar contest, including combined
weights and groups, forced owners, ranked starts, fused marks and the
short incompatibility check. I implemented and tested those descriptions
here without reading the other entry. The earlier fit on 6,000 systems
was reported by the entrant. The measurements below are local reruns.

I moved superseded experiments out of the tracked lab directory.
The seven files left there preserve the two baselines, the two switchable
experiments, the first joined solver and two follow-up experiments.
Only the root `main.py` is needed to run the entry.

## Recover the fourth revision

The old reserve generation log listed 240 inputs. Of 47 existing
answer files, 34 were incomplete. I moved those aside and used
`tests/reference.py` through `tests/files.py` for missing answers.
The 240 batch sizes match seeds beginning at 1704030. Regenerating
batches 0, 120 and 239 reproduced their input bytes. The fourth
revision agreed with every reserve answer. I used reserve for the
requested baseline comparison and for evaluation after fixing the
new solver. No selector or fitted score was trained on reserve.

Whole-process net CPU in ms, with paired differences and approximate
95% half-widths. Early and late runs saw different CPU speeds. Compare
versions within a row.

| Batch | Pairs per file | Third | Fourth | Fourth minus third |
| --- | ---: | ---: | ---: | ---: |
| Practice | 40 | 31.037 ± 1.972 | 33.481 ± 2.813 | +2.444 ± 2.343 |
| Large | 40 | 27.797 ± 0.440 | 26.325 ± 0.303 | −1.472 ± 0.468 |
| Mixed | 40 | 36.892 ± 3.399 | 34.657 ± 2.918 | −2.235 ± 0.828 |
| Reserve | 6 | 34.308 ± 0.737 | 32.017 ± 0.635 | −2.290 ± 0.316 |

## Isolate the five changes

`tests/compare.py` retains file point order, rotates function order,
checks answers and disables cyclic collection inside timed blocks.
It times the nontrivial cases, including setup, without parsing, compilation
or process overhead. Counts come from a separate monitoring pass.
A call is an entry into recursive search or a last-pair routine, including
specialized tight searches where present. A packed search does more
inside a call. Calls measure work only approximately.

The control is the unit-weight group implementation in `lab/stages.py`,
with deep incompatibility testing on uneven rows and the old start order.
Each row adds one change to its predecessor. Training uses 72 files and
32 rounds per file. Public deltas use 180 rounds per file. Times are ms.
The stages share data structures, so these are marginal changes within
one implementation.

| Added change | Training CPU | Training delta | Calls | Practice delta | Large delta | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Control | 34.052 | — | 1,947,490 | — | — | Reference |
| Two passes of weights plus live groups | 32.012 | −2.040 ± 0.321 | 1,675,324 | −2.120 | −2.841 | Keep for uneven systems below the packed threshold |
| Force owners at equality | 33.305 | +1.292 ± 0.424 | 1,793,762 | +2.644 | +1.982 | Drop |
| Rank all expanded starts by 4w−g | 32.099 | −1.206 ± 0.435 | 1,691,759 | −1.867 | +1.217 | Keep selectively |
| Build both masks with one OR | 31.885 | −0.214 ± 0.154 | 1,691,759 | −0.157 | −0.071 | Keep |
| Restrict incompatibility to the last three rows | 31.704 | −0.180 ± 0.205 | 1,782,318 | −0.050 | +0.020 | Retain deep checks for sparse uneven cases |

The initial weighted run used the specified longest length plus one.
Taking forced rows can skip the three-row node where a useful failed
prefix would otherwise be saved. This is a possible explanation for
the larger search on regular cases. It has no effect on exactness.
The 16-prefix replay already existed in revision four. The ranking
row measures the change of order with that replay enabled throughout.

```sh
set -- lab/stages.py,WEIGHTS=0,FORCE=0,RANK=0,FUSE=0,DEEP=1 \
       lab/stages.py,FORCE=0,RANK=0,FUSE=0,DEEP=1 \
       lab/stages.py,RANK=0,FUSE=0,DEEP=1 \
       lab/stages.py,FUSE=0,DEEP=1 lab/stages.py,DEEP=1 lab/stages.py
"$PY" -P -s tests/controls.py "$@"
"$PY" -P -s tests/compare.py public 180 "$@"
"$PY" -P -s tests/compare.py training 32 "$@"
```

## Choose the search by shape

For this comparison all eligible systems take the same strategy in each
column. Plain means unit weights with groups. Packed uses the old packed
routine when the unweighted lower bound is at least three and falls
back to the fourth revision otherwise. Both grouped controls include
forced owners and start ranking. The weighted control tries pricing on
every shape. Small has priority, then spread zero, spread one or two,
then the incidence split. Sums are divided by the number of files
containing each kind, so columns need not add to the overall mean.
Times are ms per represented training file over 16 rounds.

| Shape | Cases | Packed | Weighted | Plain | Entry policy |
| --- | ---: | ---: | ---: | ---: | --- |
| n below 25 | 258 | 0.183 | 0.251 | 0.202 | Unit weights, dense rule still applies |
| Equal length up to 6 | 656 | 9.317 | 12.996 | 6.212 | Plain |
| Equal length at least 7 | 286 | 3.948 | 7.502 | 4.340 | Plain after removing forcing and tuning setup |
| Spread 1–2 | 710 | 5.957 | 6.899 | 4.567 | Plain |
| Spread ≥3, S below 6n | 584 | 10.131 | 2.941 | 4.206 | Weighted if longest ≥6 |
| Spread ≥3, 6n ≤ S < 9n | 591 | 5.850 | 4.815 | 5.605 | Weighted if longest ≥6 |
| Spread 3–4, S ≥9n | 89 | 1.476 | 1.879 | 1.920 | Packed from budget 3 |
| Spread ≥5, S ≥9n | 539 | 4.113 | 4.966 | 5.853 | Packed from budget 3 |

The packed branch saves enough on dense uneven rows to keep its source
in the entry. In the tuned equal-length search the long-row time fell
to 3.733 ms in a later run. There was no paired test of that final
branch against packing long equal rows. The table measures broad shapes,
not a guarantee that the chosen strategy wins on every instance.

```sh
"$PY" -P -s tests/compare.py training 16 tests/gains.py \
  lab/stages.py,WEIGHTS=2 lab/stages.py,WEIGHTS=0 lab/fourth.py lab/stages.py,FORCE=0
```

## Failure cost, conflicts and one unit of slack

`tests/learn.py` collects complete two-row start lists at the feasible
budget when replay has not already succeeded. It excludes the two dense
classes. A quarter of the training files by index were held back within
this fit. There were 529 fitting systems with 11,867 starts and 174
validation systems with 3,541 starts. The grid combines remaining weight
w, live count g, remaining bit length p and second choice index.
Scoring all failed calls before the first success selected 24w−8g+p.
Failed calls fell from 142,170 to 138,687 in fitting but rose from
33,156 to 33,432 on validation. Counting failed starts selected 4w−g.
The offline replay approximates live execution because earlier starts
can affect which pivot tables are already built.

The second implementation in `lab/bounds.py` separates a tight search
from ordinary recursion. The three new alternatives below each change
only the equality control. A conflict requires a common uncovered point
and two disjoint pairs of owners. Slack-one branching tries dropping a
single live group of a single-group owner or taking that owner. Proofs
are in the README. These experiments used 14 rounds per training file.

| Setting | CPU ms | Calls | Change from equality | Decision |
| --- | ---: | ---: | ---: | --- |
| No forcing | 26.591 | 1,636,906 | −1.598 | Keep |
| Equality control | 28.189 | 1,919,706 | — | Drop |
| Failure-cost order | 28.221 | 1,926,505 | +0.032 | Drop |
| Conflict matching | 28.439 | 1,886,542 | +0.250 | Fewer calls, slower |
| Slack-one branching | 28.655 | 2,198,422 | +0.465 | Drop |
| Force only from four slots | 27.906 | 1,767,977 | −0.283 | Still slower than no forcing |

```sh
"$PY" -P -s tests/learn.py
set -- lab/bounds.py,FORCE=0 lab/bounds.py lab/bounds.py,COST=1 \
       lab/bounds.py,CONFLICT=1 lab/bounds.py,ONE=1 lab/bounds.py,DEPTH=4
"$PY" -P -s tests/controls.py "$@"
"$PY" -P -s tests/compare.py training 14 "$@"
```

## Constants, setup and compilation

* In 24 rounds per training file, the lower floor and four-incidences
  expansion threshold in the uneven branch gave 3.869 and 2.315 ms
  on medium and sparse shapes. Changing the weight ceiling from longest
  plus one to plus two gave 3.761 and 2.264. Plus three gave 3.800 and
  2.339. The fourth revision took 5.129 and 2.755 in that comparison.
* `lab/joined.py` combines both searches with those new weights. In
  100 process pairs per file it saved 1.739 ± 0.355 ms on practice
  and 2.075 ± 1.043 on mixed but cost 0.812 ± 0.421 on large.
* `lab/saturated.py` uses group incidence to enumerate only full-gain
  rows at maximum capacity. Against the join it saved 0.138 ± 0.103
  ms on short uniform rows and cost 0.184 ± 0.048 on long uniform rows.
  Drop the extra tables and recursive path.
* `lab/start.py` reuses equal-length tags for pivot scoring and varies
  dominance, start ordering and the order of projected choices.
  Skipping dominance at bit length 16 and above saved 0.126, 0.254
  and 0.136 ms against the join on close, short equal and long equal
  rows in 20 rounds. Extending the same settings indiscriminately
  raised the sparse call count from 111,753 to 163,231 in a combined
  experiment. Keep the earlier cutoff for uneven rows.
* Sorting regular pivot choices numerically before sorting by projected
  size starts at S ≥6n. For start ranking, slack thresholds 6 and 9
  traded off training and public times. The higher threshold on close
  lengths saved about 1.63 ms on large in a 160-round screen. The
  public results influenced the settings, so reserve is the more
  informative generalization test.
* Small and large grouped cases share initialization. Compiling the
  fourth revision and final source in a warm interpreter took 2.204
  and 2.284 ms over 500 alternating pairs, a cost of 0.081 ± 0.018.
  Fresh interpreter probes estimated compilation at 4.311 ± 0.183,
  importing os at 0.087 ± 0.128 and normal shutdown at 1.288 ± 0.127.
  The output context closes before immediate exit.

```sh
"$PY" -P -s tests/parameters.py training 24 medium,sparse lab/fourth.py \
  lab/bounds.py,FORCE=0,OFFSET=2,EXPAND=4 \
  lab/bounds.py,FORCE=0,OFFSET=2,EXPAND=4,CEILING=2 \
  lab/bounds.py,FORCE=0,OFFSET=2,EXPAND=4,CEILING=3
"$PY" -P -s tests/parameters.py training 16 close,equal3-6,equal7+ \
  lab/joined.py lab/saturated.py lab/start.py,LAZY=16
"$PY" -P -s tests/inspect_cost.py 160 lab/fourth.py \
  lab/start.py,LAZY=16,SWITCH=6,DENSE=6 lab/start.py,LAZY=16,SWITCH=9,DENSE=6
"$PY" -P -s tests/compile.py lab/fourth.py main.py
"$PY" -P -s tests/startup.py
```

## Final evaluation

The README reports whole-process timings. The following table isolates
the solver on 240 reserve files, eight rounds each, using the same shape
definitions as above. Each delta is entry minus fourth in milliseconds.
Intervals use file-level paired differences. The overall result includes
all files and all nontrivial cases. A positive endpoint is still possible
for the widest dense class. No multiple-comparison adjustment was made.

| Shape | Cases | Fourth calls | Entry calls | Fourth ms | Entry ms | Delta |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Small | 942 | 5,298 | 5,417 | 0.220 | 0.213 | −0.007 ± 0.005 |
| Equal up to 6 | 2,075 | 1,231,885 | 1,174,002 | 5.225 | 4.964 | −0.260 ± 0.136 |
| Equal at least 7 | 941 | 689,279 | 669,463 | 4.042 | 3.804 | −0.238 ± 0.052 |
| Close | 2,409 | 755,846 | 698,514 | 4.095 | 3.828 | −0.267 ± 0.093 |
| Sparse | 2,030 | 1,033,094 | 412,851 | 2.944 | 2.360 | −0.584 ± 0.087 |
| Medium | 1,947 | 1,984,884 | 877,336 | 5.421 | 3.764 | −1.658 ± 0.174 |
| Dense spread 3–4 | 272 | 107,991 | 107,991 | 1.249 | 1.237 | −0.012 ± 0.011 |
| Dense spread ≥5 | 1,969 | 227,774 | 227,774 | 4.219 | 4.204 | −0.015 ± 0.018 |
| Overall | 12,585 | 6,036,051 | 4,173,348 | 26.993 | 23.959 | −3.034 ± 0.260 |

On 72 training files, 32 rounds, the same comparison gave 26.654
to 23.616 ms and 1,784,270 to 1,245,991 calls. On reserve the
independent field audit examined 335,828 gain vectors with 20,867,182
fields and 2,594,692 grouped states with 154,488,170 row inequalities.
All passed. The full 40-instance public edge file regressed by
0.983 ± 0.267 ms despite the improvement on the generated edge batch.
The brief example changed by +0.014 ± 0.187 ms. The 22 and 21 ms
targets and the earlier 28 ms mixed target remain unmet. No official
grading, hidden tests or ranking were available. There is no universal
runtime guarantee for this exponential search.

```sh
"$PY" -P -s tests/compare.py training 32 lab/fourth.py main.py
"$PY" -P -s tests/compare.py reserve 8 lab/fourth.py main.py
```

## Next three experiments

1. Preserve a cheap three-row replay candidate when a tight owner chain
   bypasses that level. Compare failed and feasible budgets separately.
2. Measure the cost of filling projected dictionaries lazily for points
   that are only visited by the last-pair containment loop.
3. Fit the order using actual failed CPU plus the first successful
   subtree's CPU, with validation split by row shape and a new untouched
   batch set. Include the cost of calculating the score.
