"""Check packed fields and the weighted capacity inequality on reached states."""
from collections import Counter
from pathlib import Path
import runpy
import sys

entry = runpy.run_path('main.py')
minimum = entry['minimum']
vector = entry['gain_cover']
totals = Counter()


def group_rows(state):
    bits = state['bits']
    price = state['price']
    assert min(price) >= 1 and max(price) <= 3
    assert sum(price) == bits
    full = (1 << bits)-1
    blocks = [value & full for value in state['mark']]
    assert sum(blocks) == full
    assert list(map(int.bit_count,blocks)) == price
    rows = []
    tag = 1
    floor = state['floor']
    for row,size in zip(state['points'],state['sizes'],strict=True):
        mask = sum(blocks[i] for i in row)
        assert mask.bit_count() == size
        end = tag << max(0,size-floor)
        rows.append((mask,end-tag))
        tag = end
    assert tag-1 == state['groups']
    totals['weighted' if bits>len(price) else 'unit'] += 1
    return rows,floor


def observe(frame,event,value):
    global stride,ranked,owner_rows,floor
    if event != 'call':
        return
    code = frame.f_code
    if code is vector.__code__:
        state = frame.f_locals
        pos = {i:1<<p for p,i in enumerate(state['order'])}
        ranked = sorted((len(row),sum(pos[i] for i in row)) for row in state['points'])
        stride = state['width'].bit_length()+1
        totals['packed'] += 1
    elif code.co_qualname == 'gain_cover.<locals>.search':
        state = frame.f_locals
        left = state['left']
        assert left.bit_count() == state['size']
        gain = state['gain']
        allowed = state['allowed']
        field = (1 << stride)-1
        guard = 1 << (stride-1)
        for _,mask in ranked:
            exact = (left & mask).bit_count()
            assert gain & field == exact
            assert allowed & field in (0,guard)
            if allowed & guard:
                assert exact <= state['top']
            gain >>= stride
            allowed >>= stride
        assert not gain and not allowed
        totals['vectors'] += 1
        totals['lanes'] += len(ranked)
    elif code.co_qualname == 'minimum.<locals>.search':
        if owner_rows is None:
            owner_rows,floor = group_rows(frame.f_back.f_locals)
        state = frame.f_locals
        left,live = state['left'],state['live']
        for mask,own in owner_rows:
            assert (left & mask).bit_count() <= floor+(live & own).bit_count()
        totals['group states'] += 1
        totals['row checks'] += len(owner_rows)


def check(path):
    global owner_rows
    nums = iter(map(int,path.read_bytes().split()))
    answers = list(map(int,path.with_suffix('.out').read_bytes().split()))
    assert next(nums)==len(answers)
    for opt in answers:
        n,m = next(nums),next(nums)
        points = [[next(nums) for _ in range(next(nums))] for _ in range(m)]
        owner_rows = None
        sys.setprofile(observe)
        got = minimum(n,points)
        sys.setprofile(None)
        assert got == opt
        totals['instances'] += 1
    assert next(nums,None) is None


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        totals.clear()
        files = [Path(arg)] if arg.endswith('.in') else sorted(Path('.work',arg).glob('*.in'))
        assert files
        for file in files:
            check(file)
        print(arg,len(files),dict(totals),flush=True)
