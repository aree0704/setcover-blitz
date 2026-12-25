# Search experiments

Work started at 05:19:16 UTC on 2026-12-25. The supplied interpreter
reported Python 3.13.18. RULES.txt describes 3.13.17 at kit release.
All results below are local. The official input distribution and CPU
tick behavior on the grader are unknown.

## Measurements

The first simple iterative search took 549.2 ms per development batch.
Moving the pivot to the high bit, projecting rows, removing contained
choices and summing the largest row sizes brought that to 124.9 ms.
Adding row-size tie breaking and group tags brought the next version to
68.8 ms. These preliminary runs used one, one and two rounds respectively.

The table uses two repetitions on each of 12 development files, alternating
pairs in table order. CPU is mean net milliseconds per file including
startup and I/O. Nodes count entries to search routines over all 699
instances in a separate run. Inline last-row tests and level expansion do
not create recursive calls, so these counts alone can overstate savings.
The variants branch from different baselines. The lab files share core.py
for parsing and setup and have extra import costs.

| File | Idea | CPU ms | Nodes | Decision and evidence |
| --- | --- | ---: | ---: | --- |
| plain | Frequency and size tie break, projection and capacity | 75.40 | 2,085,973 | Keep as control |
| cluster | Recompute column costs after each block of pivots | 78.51 | 1,912,509 | Drop, sorting absorbed the savings |
| high | Greedy incompatible elements near root | 78.13 | 2,073,839 | Drop, too few extra cuts |
| greedy | Construct a cover and try three rows for two | 72.48 | 1,922,370 | Keep for variable sizes |
| tail | Inline the pair and test maximum projected size | 75.88 | 1,380,983 | Keep size test in variable-size path, little gain alone |
| levels | Distinct rests at level two | 71.87 | 2,001,491 | Drop from final, modest gain against plain and extra sorting |
| slack | Switch to exact row matching at zero slack | 69.56 | 2,085,970 | Keep, cheaper per call |
| combo | Lazy tag masks, two-row loop and zero slack | 56.92 | 1,051,472 | Keep combined approach |
| budget | Separate near-uniform search and one-unit bucket | 53.88 | 1,060,300 | Keep, cheaper near the leaves |
| suffix | Index all projected size cutoffs | 54.27 | 1,060,280 | Drop, greater setup cost |
| order | Second-order frequency tie break | 53.28 | 1,025,922 | Drop, inconsistent across repeats |
| main.py | Integrated entry with tuned group threshold | 53.10 | 1,001,297 | Final |

In a separate 16-round paired run the entry saved 22.64 ± 4.04 ms over
plain. In that run null CPU averaged 11.25 ms on the development mix and
15.76 ms on practice. The entry took 61.77 ± 8.50, 78.29 ± 18.04 and
49.71 ± 1.82 ms on the development, practice and large batches. The
single-entry measurements in the README used identical settings across
the two mixed sets, with null means of 9.30 and 9.92 ms. Both sets of
measurements include fluctuations in machine load.

## Screening details

* In-process screening excludes process startup, parsing and file I/O.
  The tail experiment measured 80.38 ms with six-bit chunks of incidence
  masks, 900.18 with sets of pair complements, 84.24 with a dictionary
  of one-row answers and 74.72 with the projected maximum. The three-row
  guard adds the largest pivot projection to the two-row capacity.
* The top-level incompatible-element bound took 77.70 ms through the
  first choice and 77.23 through the second. Summing downward-rounded
  reciprocals of maximum live gains took 108.26. Recomputing the largest
  live gains took 93.10. These bounds are safe because incompatible
  elements need separate rows, reciprocal charges on one row sum to at
  most one, and overlaps can only decrease the sum of gains.
* Sorting distinct two-step rests took 70.78 ms. Testing containment too
  took 71.79. A smaller rest can always use a larger rest's completion.
* At a base taken from zero-based rank L + offset, offsets 0, 2, 4, 6,
  9 and 12 took 57.28, 55.88, 54.26, 53.19, 53.42 and 57.59 ms. The
  integrated code uses 7 between the two best settings. Switching out
  of tagged recursion with 2, 3, 4 or 5 choices left took 56.25,
  58.92, 61.05 and 62.97 ms respectively.
* The last three changes failed to give a reliable improvement. Increasing
  the exchange size from two trailing rows to three or four moved 74.16 ms
  to 73.34 or 73.78. Indexing every size cutoff cost an extra 1.11 ± 1.32
  ms against budget in three rounds. Using the frequencies of other
  elements to break ties moved 53.14 to 53.15 and 53.24 to 52.86 ms.
  Exploration stopped there.
* In 80 alternating startup samples the empty command cost 9.134 ± 0.036
  ms, importing os added −0.007 ± 0.056 ms, ordinary shutdown cost
  1.234 ± 0.062 ms against immediate exit, and compiling the entry after
  reading it cost 3.281 ± 0.047 ms. The small negative import delta is
  consistent with noise. Normal shutdown also appears in the null control.
  The entry imports only os and uses ordinary interpreter shutdown.

## Workload and verification

The generator uses a different solver's attempted rows as its work unit.
Practice took 2,148,395 and large took 2,872,424. The target for development
and holdout is about 2.15 million. The six stress files reached 3.12 to
3.65 million. Instances that exceed a trial limit are redrawn. The
generator tries to include a case missed by greedy, twenty tie shuffles
and a width-24 beam, with bounded retries. The rules give ranges and
describe filtering without the full sampling law. The local mix emphasizes
38 to 40 elements and 60 to 64 rows, with other ranges for figures, small
cases and fixed counts. Figures include finite planes, Hamming neighborhoods,
triple systems and board moves. The twelve edge instances come directly
from the public edge file. Seed 624103 and its next eleven seeds were
used only after the search code was finalized.

The benchmark pins itself with taskset and uses wait4 to measure fresh
Python processes. Each entry sample subtracts the immediately following
empty program. For multiple files the unit of the interval is a file mean.
For one file the unit is a repetition. The multiplier uses a two-sided
Student t interval up to 12 samples and a conservative 2.18 thereafter.
The numbers estimate local variation, without predicting a rank.

All eleven runnable experiments at their defaults and the final entry
passed all four public examples and the three differential suites. An
empty family is included as an extra mathematical test outside the file
format. The separate file suite compares bytes with independently computed
results. The 0.3 second guard was observed for the final entry in the
reported runs. The slower plain comparison control hit 469.87 ms wall
once. There is no bound of 0.3 seconds on arbitrary set cover inputs.

After the README setup, these commands reproduce the lab checks in Bash.

```sh
variants=(lab/{budget,cluster,combo,greedy,high,levels,order,plain,slack,suffix,tail}.py)
for file in "${variants[@]}"; do "$PY" -P -s tests/run_public.py "$file" || exit 1; done
"$PY" -P -s tests/verify.py main.py "${variants[@]}"
"$PY" -P -s tests/nodes.py main.py "${variants[@]}"
"$PY" -P -s tests/profile.py main.py
"$PY" -P -s tests/scan.py tail mode 4 1 3 2
"$PY" -P -s tests/scan.py high mode 1 2 3 4
"$PY" -P -s tests/scan.py combo offset 0 2 4 6 9 12
"$PY" -P -s tests/bench.py lab/budget.py lab/suffix.py -r 2 --mixed-only
```

## Three next experiments

1. Build a bit mask of disjoint successor rows only for zero-slack calls
   above the last pair. Measure the setup break-even point by row density.
2. At three rows left, cache a tighter pair capacity conditioned on the
   first chosen row and pivot. Measure the rejection rate per cache build.
3. Try pricing the extra units of large rows with alternative partitions
   that balance how often each group is hit. Preserve disjointness inside
   each row and measure the effect on variable-size instances.
