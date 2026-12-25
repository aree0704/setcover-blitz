"""In-process screening only. Use bench.py for the final measurements."""
import importlib
from pathlib import Path
from statistics import mean
import sys
from time import process_time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference import read
from profile import shape
sys.path.insert(0, str(Path('lab').resolve()))
module = importlib.import_module(sys.argv[1])
groups = {'fixed': [], 'mixed': [], 'narrow': [], 'equal': []}
for path in sorted(Path('.work/tune').glob('*.in')):
    for n, rows in read(path):
        groups[shape(n, rows).rstrip('0123456789')].append((n, rows))
print(*groups, 'total')
for value in sys.argv[3:]:
    setattr(module, sys.argv[2], int(value))
    times = []
    for cases in groups.values():
        start = process_time()
        for case in cases:
            module.solve(*case)
        times.append((process_time()-start)*1000/12)
    print(value, *map(lambda t:round(t,2), times+[sum(times)]), flush=True)
