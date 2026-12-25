"""Isolate compile, import and shutdown costs in fresh Python processes."""
import os
from pathlib import Path
import sys
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bench import interval


def sample(statement):
    args = [sys.executable, '-P', '-s', '-c', statement]
    pid = os.posix_spawn(args[0], args, os.environ)
    _, status, usage = os.wait4(pid, 0)
    assert status == 0
    return (usage.ru_utime + usage.ru_stime)*1000


if __name__ == '__main__':
    cpus = sorted(os.sched_getaffinity(0))
    if len(cpus)>1:
        os.execvp('taskset', ['taskset','-c',str(cpus[-1]),sys.executable,'-P','-s',*sys.argv])
    read = "with open('main.py','rb') as f: source=f.read()\n"
    variants = ['', 'import os', 'import os\nos._exit(0)', read, read+"compile(source,'main.py','exec')"]
    samples = [[] for _ in variants]
    for j in range(80):
        for i in (range(5) if j%2 else reversed(range(5))):
            samples[i].append(sample(variants[i]))
    print('null -c', interval(samples[0]))
    for a,b,label in [(1,0,'os import'),(1,2,'normal exit'),(4,3,'compile')]:
        print(label, interval([x-y for x,y in zip(samples[a],samples[b])]))
