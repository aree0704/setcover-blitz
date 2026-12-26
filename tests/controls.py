"""Exercise the nondefault settings used for the paired experiments."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify import families,small,large
from kinds import load
from run_public import public
from reference import read


def files():
    for p in public()+sorted(Path('.work/training').glob('*.in')):
        answers = list(map(int,p.with_suffix('.out').read_bytes().split()))
        nums = iter(map(int,p.read_bytes().split()))
        assert next(nums) == len(answers)
        for opt in answers:
            n,m = next(nums),next(nums)
            points = [[next(nums) for x in range(next(nums))] for j in range(m)]
            yield (n,points),opt


if __name__ == '__main__':
    versions = [load(spec) for spec in sys.argv[1:]]
    for suite in (families,small,large,files):
        funcs = [v.__globals__['minimum'] for v in versions] if suite==files else versions
        for j,(case,want) in enumerate(suite(),1):
            for spec,solve in zip(sys.argv[1:],funcs):
                got = solve(*case)
                if got!=want:
                    sys.exit((spec,suite.__name__,j,got,want))
        print(suite.__name__,j,len(funcs),'OK',flush=True)
