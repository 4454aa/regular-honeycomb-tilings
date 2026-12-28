"""Run from an unpacked directory. --legacy adds archived NumPy-based imports."""
from pathlib import Path
import subprocess,sys,hashlib
assert __debug__
root=Path(__file__).resolve().parent
def run(p,*args):
    print('\n==',p,*args,flush=True)
    subprocess.run([sys.executable,'-B',p,*args],cwd=root,check=True)
if (root/'SHA256SUMS').exists():
    for line in (root/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        h,p=line.split('  ',1)
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
    print('SHA256SUMS PASS',flush=True)
run('input/正堆砌块数谱研究/verify_euclidean16.py')
for script in ('check_angles','check_simplex','replay45','check_period'):
    run('result/'+script+'.py')
run('result/check_period.py','result/period7.json')
if '--legacy' in sys.argv:
    run('result/audit.py')
    run('result/legacy.py')
print('ALL REQUESTED CHECKS PASSED')
