"""Count search entries without inserting counters in timed source files."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference import read
from kinds import load
from run_public import public

calls = 0
names = {'plain', 'tight', 'tagged', 'visit', 'pair', 'packed', 'search'}


def count(code, offset):
    global calls
    if code.co_name in names:
        calls += 1
    else:
        return sys.monitoring.DISABLE


if __name__ == '__main__':
    files = public()[2:] + sorted(Path('.work/tune').glob('*.in'))
    tests = [list(read(f)) for f in files]
    m = sys.monitoring
    m.use_tool_id(3, 'node counts')
    m.register_callback(3, m.events.PY_START, count)
    print('version practice large tune')
    for path in sys.argv[1:]:
        solve = load(path)
        counts = []
        for cases in tests:
            calls = 0
            m.set_events(3, m.events.PY_START)
            for case in cases:
                solve(*case)
            m.set_events(3, 0)
            counts.append(calls)
        print(path, counts[0], counts[1], sum(counts[2:]), flush=True)
