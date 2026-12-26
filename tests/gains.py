"""Measure revision four's packed branch outside its usual density range."""
import runpy

entry = runpy.run_path('lab/fourth.py')
gain_cover = entry['gain_cover']


def solve(n, rows):
    return minimum(n, [[i for i in range(n) if r >> i & 1] for r in rows])


def minimum(n, points):
    scores = [0]*n
    sizes = []
    for row in points:
        k = len(row)
        sizes.append(k)
        cost = k+2
        for i in row:
            scores[i] += cost
    if not all(scores):
        return -1
    sizes.sort(reverse=True)
    width = sizes[0]
    if width == n:
        return 1
    order = sorted(range(n), key=scores.__getitem__, reverse=True)
    count = 0
    for lower,size in enumerate(sizes,1):
        count += size
        if count >= n:
            break
    if lower < 3:
        return entry['minimum'](n,points)
    return gain_cover(n,points,order,width,lower)
