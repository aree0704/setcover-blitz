"""Matched runs for cumulative changes and parameter settings."""
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bench
from run_public import public

original = bench.measure


def measure(label, env):
    if isinstance(label, str):
        filename, *opts = label.split(',')
        return original(filename, dict(env, **dict(item.split('=') for item in opts)))
    return original(label, env)


if __name__ == '__main__':
    cpu = max(os.sched_getaffinity(0))
    if len(os.sched_getaffinity(0)) > 1:
        os.execvp('taskset',['taskset','-c',str(cpu),sys.executable,'-P','-s',*sys.argv])
    bench.measure = measure
    stages = sys.argv[3:] or ['lab/second.py'] + ['lab/stages.py,STAGE='+str(i) for i in range(1,5)]
    for a,b in zip(stages, stages[1:]):
        for p in public()[2:]:
            bench.compare([a,b], p.stem, int(sys.argv[1]), [p])
        if int(sys.argv[2]):
            bench.compare([a,b], 'mixed', int(sys.argv[2]), sorted(Path('.work/tune').glob('*.in')))
