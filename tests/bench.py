"""Paired process timings in milliseconds. Each batch has equal weight."""
import argparse
import os
from pathlib import Path
from statistics import mean, stdev
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_public import ROOT, prepare, public


def measure(program, env):
    cmd = [sys.executable, '-P', '-s', str(program)]
    start = perf_counter()
    pid = os.posix_spawn(cmd[0], cmd, env)
    _, status, usage = os.wait4(pid, 0)
    wall = (perf_counter()-start)*1000
    if status:
        raise RuntimeError((program, status))
    return 1000*(usage.ru_utime + usage.ru_stime), wall


def interval(values):
    n = len(values)
    factor = (12.706,4.303,3.182,2.776,2.571,2.447,2.365,2.306,2.262,2.228,2.201)
    t = factor[n-2] if 2 <= n <= 12 else 2.18
    radius = t*stdev(values)/n**.5 if n > 1 else float('nan')
    return f'{mean(values):.3f} +/- {radius:.3f}'


def compare(paths, folder, repeats, files):
    out = ROOT / '.work/timing'
    out.mkdir(parents=True, exist_ok=True)
    null = ROOT / '.work/null.py'
    null.write_bytes(b'')
    records = {p: [] for p in [*paths, null]}
    worst = {p: [0, 0] for p in paths}
    for i, case in enumerate(files):
        env = dict(os.environ, MAKEFUN_INPUT_DIR=prepare(case), MAKEFUN_OUTPUT_DIR=str(out))
        output = out / (case.stem+'.out')
        ref = case.with_suffix('.out')
        expected = ref.read_bytes().rstrip() if ref.exists() else None
        samples = {p: [] for p in records}
        for j in range(repeats):
            order = paths if (j+i)%2 == 0 else paths[::-1]
            for p in order:
                output.unlink(missing_ok=True)
                cpu, wall = measure(p, env)
                actual = output.read_bytes().rstrip()
                if expected is None:
                    expected = actual
                if expected != actual:
                    sys.exit(f'Difference on {case} for {p}')
                worst[p] = [max(a,b) for a,b in zip(worst[p], (cpu,wall))]
                base, _ = measure(null, env)
                samples[null].append(base)
                samples[p].append(cpu-base)
        for p in records:
            records[p].extend(samples[p] if len(files)==1 else [mean(samples[p])])
    print(folder, len(files), 'batches', repeats, 'rounds', 'null', interval(records[null]))
    for p in paths:
        print(p, interval(records[p]), 'max gross CPU/wall', *[round(v,2) for v in worst[p]])
    if len(paths)==2:
        a,b = paths
        print('second minus first', interval([y-x for x,y in zip(records[a], records[b])]))
    sys.stdout.flush()


if __name__ == '__main__':
    cpus = sorted(os.sched_getaffinity(0))
    if len(cpus)>1:
        os.execvp('taskset', ['taskset','-c',str(cpus[-1]),sys.executable,'-P','-s',*sys.argv])
    parser = argparse.ArgumentParser()
    parser.add_argument('paths', nargs='+', type=Path)
    parser.add_argument('-r', type=int, default=16)
    parser.add_argument('-d', default='tune')
    parser.add_argument('--mixed-only', action='store_true')
    args = parser.parse_args()
    files = sorted((ROOT / '.work' / args.d).glob('*.in'))
    if not files:
        sys.exit('Generate the mixed batches first.')
    compare(args.paths, args.d, args.r, files)
    if not args.mixed_only:
        for case in public()[2:]:
            compare(args.paths, case.stem, args.r, [case])
