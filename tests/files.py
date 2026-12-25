"""Verify file handling against independent answers, including process exit."""
from pathlib import Path
import os
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference import exact, read
from run_public import ROOT, prepare, public

out = ROOT / '.work/files'
out.mkdir(parents=True, exist_ok=True)
versions = [ROOT / 'main.py']
if '--all' in sys.argv:
    sys.argv.remove('--all')
    versions.extend(sorted((ROOT / 'lab').glob('*.py')))
for folder in sys.argv[1:]:
    count = 0
    files = public() if folder == 'public' else sorted((ROOT / '.work' / folder).glob('*.in'))
    if not files:
        sys.exit('No inputs for '+folder)
    for case in files:
        env = dict(os.environ, MAKEFUN_INPUT_DIR=prepare(case), MAKEFUN_OUTPUT_DIR=str(out))
        target = out / (case.stem+'.out')
        expected = case.with_suffix('.out')
        if not expected.exists():
            if folder == 'public':
                sys.exit('Official answers missing.')
            expected.write_text(''.join(f'{exact(*x)[0]}\n' for x in read(case)))
        for program in versions:
            target.unlink(missing_ok=True)
            subprocess.run([sys.executable, '-P', '-s', program], cwd=ROOT/'.work', env=env, check=True)
            if target.read_bytes() != expected.read_bytes():
                sys.exit(f'{program} differs on {case}')
        count += len(expected.read_bytes().splitlines())
    print(folder, len(files), count, 'OK', len(versions), 'versions', flush=True)
