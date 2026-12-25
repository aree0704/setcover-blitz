"""Observe the frozen entry on file-order data, outside timed runs."""
from collections import Counter
from pathlib import Path
import runpy
import sys

solve = runpy.run_path('main.py')['minimum']
source = Path('main.py').read_text().splitlines()
totals = Counter()


def observe(frame,event,value):
    if frame.f_code is solve.__code__ and event == 'return':
        state = frame.f_locals
        if 'groups' not in state:
            totals['trivial'] += 1
            return
        totals['nontrivial'] += 1
        if state['bits'] > state['n']:
            totals['weighted'] += 1
            price = state['price']
            assert max(price) <= 3 and min(price) >= 1
            assert sum(price) == state['bits'] <= 90
            assert state['groups'] == 0
            assert all(sum(price[i] for i in row) <= state['width']
                       for row in state['points'])
        assert value >= state['lower']
        totals['immediate'] += value == state['lower']
        previous = source[frame.f_lineno-2].strip()
        if 'search(tail,' in previous:
            totals['from_list'] += 1
        elif 'search(witness[' in previous:
            totals['from_one'] += 1
        if 'pending' in state:
            totals['frontier'] += 1


def check(path):
    nums = iter(map(int, path.read_bytes().split()))
    opts = list(map(int,path.with_suffix('.out').read_bytes().split()))
    assert next(nums) == len(opts)
    for optimum in opts:
        n, m = next(nums),next(nums)
        points = [[next(nums) for i in range(next(nums))] for j in range(m)]
        sys.setprofile(observe)
        answer = solve(n, points)
        sys.setprofile(None)
        assert answer == optimum
    assert next(nums,None) is None


for arg in sys.argv[1:]:
    totals.clear()
    files = sorted(Path('.work',arg).glob('*.in')) if not arg.endswith('.in') else [Path(arg)]
    for file in files:
        check(file)
    print(arg, len(files), dict(totals),flush=True)
