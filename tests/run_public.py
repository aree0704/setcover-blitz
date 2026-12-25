import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / 'tests/examples'


def public():
    names = ('ex1-brief', 'ex2-edges', 'p1-practice', 'p2-large')
    if any(not (EXAMPLES / (n+s)).exists() for n in names for s in ('.in', '.out')):
        sys.exit('Copy KIT/examples/input/*.in and KIT/examples/reference/*.out into tests/examples/ first.')
    return [EXAMPLES / (n+'.in') for n in names]


def prepare(source):
    # A folder of its own, so that two runs side by side cannot disturb each other.
    (ROOT / '.work').mkdir(exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='input-', dir=ROOT / '.work'))
    (folder / source.name).write_bytes(source.read_bytes())
    return str(folder)


if __name__ == '__main__':
    out = Path(os.getenv('MAKEFUN_OUTPUT_DIR', 'out')).resolve()
    out.mkdir(parents=True, exist_ok=True)
    failed = False
    for case in public():
        env = dict(os.environ, MAKEFUN_INPUT_DIR=prepare(case), MAKEFUN_OUTPUT_DIR=str(out))
        target = out / (case.stem+'.out')
        target.unlink(missing_ok=True)
        program = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT / 'main.py'
        result = subprocess.run([sys.executable, '-P', '-s', program], cwd=ROOT/'.work', env=env)
        expected = case.with_suffix('.out').read_text().splitlines()
        ok = result.returncode == 0 and target.is_file() and target.read_text().splitlines() == expected
        print(case.stem, len(expected), 'OK' if ok else 'FAIL')
        failed |= not ok
    sys.exit(int(failed))
