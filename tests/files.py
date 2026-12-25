"""Check file I/O against independently calculated answers for generated batches."""
from pathlib import Path
import os
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference import exact, read
from run_public import ROOT, prepare

out = ROOT / '.work/files'
out.mkdir(parents=True, exist_ok=True)
for folder in sys.argv[1:]:
    count = 0
    files = sorted((ROOT / '.work' / folder).glob('*.in'))
    if not files:
        sys.exit('No inputs for '+folder)
    for case in files:
        env = dict(os.environ, MAKEFUN_INPUT_DIR=prepare(case), MAKEFUN_OUTPUT_DIR=str(out))
        target = out / (case.stem+'.out')
        target.unlink(missing_ok=True)
        subprocess.run([sys.executable, '-P', '-s', ROOT/'main.py'], cwd=ROOT/'.work', env=env, check=True)
        expected = case.with_suffix('.out')
        if not expected.exists():
            expected.write_text(''.join(f'{exact(*x)[0]}\n' for x in read(case)))
        if target.read_bytes() != expected.read_bytes():
            sys.exit('Difference on '+str(case))
        count += len(target.read_bytes().splitlines())
    print(folder, len(files), count, 'OK', flush=True)
