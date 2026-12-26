"""Independently check reached weighted states, live marks and forced owners."""
from collections import Counter
from pathlib import Path
import runpy
import sys

minimum = runpy.run_path('main.py')['minimum']
totals = Counter()


def setup(state):
    global floor,rows,owners,full,marks,groups
    price = state['price']
    bits = state['bits']
    full = (1 << bits)-1
    floor = state['floor']
    groups = state['groups']
    owners = state['owners']
    assert min(price) >= 1 and max(price) <= 3 and sum(price) == bits
    blocks = [value & full for value in state['mark']]
    assert list(map(int.bit_count,blocks)) == price
    assert sum(blocks) == full
    marks = [None]*(bits+1)
    for i,block in enumerate(blocks):
        marks[block.bit_length()] = block,state['mark'][i] >> bits
    tag = 1
    rows = []
    for row,size in zip(state['points'],state['sizes'],strict=True):
        mask = sum(blocks[i] for i in row)
        assert mask.bit_count() == size
        end = tag << max(0,size-floor)
        rows.append((mask,end-tag))
        if state['force'] and end > tag:
            assert end == 2*tag
            a,b = owners[tag.bit_length()]
            assert a == full ^ mask
            killed = 0
            for i in row:
                killed |= state['mark'][i] >> bits
            assert b == groups ^ killed and not (b & tag)
            totals['owners'] += 1
        tag = end
    assert tag-1 == groups
    totals['weighted' if bits > len(price) else 'unit'] += 1


def observe(frame,event,value):
    if event!='call':
        return
    name = frame.f_code.co_qualname
    if name not in ('minimum.<locals>.search','minimum.<locals>.tight'):
        return
    if rows is None:
        setup(frame.f_back.f_locals)
    state = frame.f_locals
    left,live = state['left'],state['live']
    gone = full ^ left
    killed = 0
    while gone:
        block,hit = marks[gone.bit_length()]
        assert gone & block == block
        gone ^= block
        killed |= hit
    assert live == groups ^ killed
    for mask,own in rows:
        assert (left & mask).bit_count() <= floor+(live & own).bit_count()
    totals['states'] += 1
    totals['row checks'] += len(rows)
    if name.endswith('.tight'):
        assert live
        d = state['d']
        while live and d >= 3:
            assert left.bit_count() == d*floor+live.bit_count()
            a,b = owners[live.bit_length()]
            left &= a
            live &= b
            d -= 1
            totals['forced'] += 1
            if left.bit_count() > d*floor+live.bit_count():
                if d == 2:
                    totals['failed at two'] += 1
                break


def audit(path):
    global rows
    data = iter(map(int,path.read_bytes().split()))
    answers = list(map(int,path.with_suffix('.out').read_bytes().split()))
    assert next(data)==len(answers)
    for expected in answers:
        n,m = next(data),next(data)
        points = [[next(data) for i in range(next(data))] for j in range(m)]
        rows = None
        sys.setprofile(observe)
        result = minimum(n,points)
        sys.setprofile(None)
        assert result == expected
        totals['instances'] += 1
    assert next(data,None) is None


if __name__ == '__main__':
    for name in sys.argv[1:]:
        totals.clear()
        files = [Path(name)] if name.endswith('.in') else sorted(Path('.work',name).glob('*.in'))
        assert files
        for path in files:
            audit(path)
        print(name,len(files),dict(totals),flush=True)
