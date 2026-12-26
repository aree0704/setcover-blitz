"""Time each original batch's subfiles, including fixed cost once per subfile."""
import os
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from paired import batches
from bench import compare


def split(folder):
    base = Path('.work','shapes',folder)
    base.mkdir(parents=True,exist_ok=True)
    paths = {}
    for index,batch in enumerate(batches(folder)):
        for kind,cases in batch.items():
            path = base / f'{kind}-{index:03}.in'
            with path.open('w') as f, path.with_suffix('.out').open('w') as g:
                print(len(cases),file=f)
                for n,rows,expected in cases:
                    print(n,len(rows),file=f)
                    for row in rows:
                        print(len(row),*row,file=f)
                    print(expected,file=g)
            paths.setdefault(kind,[]).append(path)
    return paths


if __name__ == '__main__':
    cpus = os.sched_getaffinity(0)
    if len(cpus)>1:
        os.execvp('taskset',['taskset','-c',str(max(cpus)),sys.executable,'-P','-s',*sys.argv])
    folder,repeats,before,after = sys.argv[1:]
    for kind,paths in sorted(split(folder).items()):
        compare([Path(before),Path(after)],kind,int(repeats),paths)
