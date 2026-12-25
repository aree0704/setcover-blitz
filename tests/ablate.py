"""Compare successive lab/stages.py settings with the normal process timer."""
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bench
from run_public import public

original = bench.measure


def measure(label, env):
    if isinstance(label, str):
        return original('lab/stages.py', dict(env, STAGE=label))
    return original(label, env)


if __name__ == '__main__':
    cpu = max(os.sched_getaffinity(0))
    if len(os.sched_getaffinity(0)) > 1:
        os.execvp('taskset',['taskset','-c',str(cpu),sys.executable,'-P','-s',*sys.argv])
    bench.measure = measure
    stages = ['0','1','2','3','4','5','6','8']
    for a,b in zip(stages, stages[1:]):
        for p in public()[2:]:
            bench.compare([a,b], p.stem, int(sys.argv[1]), [p])
