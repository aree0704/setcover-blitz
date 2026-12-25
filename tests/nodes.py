"""Count search entries without inserting counters in timed source files."""
import os
from pathlib import Path
import runpy
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference import read

calls = 0
names = {'plain', 'tight', 'tagged', 'visit', 'last', 'search'}


def count(code, offset):
    global calls
    if code.co_name in names:
        calls += 1
    else:
        return sys.monitoring.DISABLE


if __name__ == '__main__':
    tests = [case for f in sorted(Path('.work/tune').glob('*.in')) for case in read(f)]
    m = sys.monitoring
    m.use_tool_id(3, 'node counts')
    m.register_callback(3, m.events.PY_START, count)
    for path in sys.argv[1:]:
        for name in ('core','plain'):
            sys.modules.pop(name, None)
        solve = runpy.run_path(path)['solve']
        calls = 0
        m.set_events(3, m.events.PY_START)
        for case in tests:
            solve(*case)
        m.set_events(3, 0)
        print(path, len(tests), calls, flush=True)
