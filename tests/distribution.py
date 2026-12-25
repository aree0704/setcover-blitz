"""Report file-level variability without treating repetitions as new batches."""
import os
from pathlib import Path
from statistics import mean, median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bench import interval, measure
from run_public import ROOT, prepare, public


def compare(programs, label, files, rounds):
    out = ROOT / '.work/distribution'
    out.mkdir(parents=True, exist_ok=True)
    null = ROOT / '.work/null.py'
    null.write_bytes(b'')
    times = [[], []]
    peak = [0, 0]
    net = []
    for i, case in enumerate(files):
        expected = case.with_suffix('.out').read_bytes()
        target = out / (case.stem + '.out')
        env = dict(os.environ, MAKEFUN_INPUT_DIR=prepare(case), MAKEFUN_OUTPUT_DIR=str(out))
        samples = [[], []]
        for j in range(rounds):
            for k in ([1, 0] if (i+j)%2 else [0, 1]):
                target.unlink(missing_ok=True)
                cpu, wall = measure(programs[k], env)
                if expected != target.read_bytes():
                    sys.exit(f'{programs[k]} differs on {case}')
                base, _ = measure(null, env)
                samples[k].append(cpu-base)
                if k:
                    peak[0] = max(peak[0], cpu)
                    peak[1] = max(peak[1], wall)
        for k in range(2):
            times[k].append(mean(samples[k]))
        delta = [a-b for a,b in zip(*samples)]
        net.append(mean(delta))
        print(label, case.stem, 'saved', interval(delta), flush=True)
    print(label, len(files), 'batches', rounds, 'pairs',
          'old', interval(times[0]), 'new', interval(times[1]), 'saved', interval(net))
    print('faster', sum(d>0 for d in net), 'min median max saved',
          *[round(x,3) for x in (min(net),median(net),max(net))],
          'max gross cpu wall', *[round(x,3) for x in peak], flush=True)


if __name__ == '__main__':
    cpus = os.sched_getaffinity(0)
    if len(cpus)>1:
        os.execvp('taskset',['taskset','-c',str(max(cpus)),sys.executable,'-P','-s',*sys.argv])
    for name in sys.argv[4:]:
        files = public() if name == 'public' else sorted((ROOT/'.work'/name).glob('*.in'))
        if not files:
            sys.exit('No inputs for '+name)
        compare(sys.argv[1:3], name, files, int(sys.argv[3]))
