from pathlib import Path
from fractions import Fraction as F
import csv
root=Path(__file__).resolve().parent
def load(name):
    with (root/name).open() as f:
        return list(csv.DictReader(f))
old=load('counts.csv')
new=load('runs.csv')
assert len(old)==32 and len(new)==264
for r in old+new:
    assert F(r['estimate'])-int(r['truth'])==F(r['error'])
for d in range(4):
    a=[r for r in old if int(r['d'])==d]
    assert sorted(int(r['seed']) for r in a)==list(range(4500,4508))
    print('D=3, d=',d,'MSE',round(float(sum(F(r['error'])**2 for r in a)/8),2))
    if d==3:
        for r in a:print(*[r[k] for k in ['seed','used','estimate','error']])
for D in (4,5):
    a=[r for r in new if int(r['D'])==D]
    assert len(a)==len(set((r['d'],r['table'],r['seed']) for r in a))==24*(D+1)
    print(D,a[0]['width'],len(a),sum(int(r['reads'])>int(r['cap']) for r in a))
    for r in a:
        assert sum(map(int,r['stages'].split('/')))+int(r['remaining'])==4096
        assert 0<int(r['sample'])<=int(r['remaining'])
        assert int(r['reads'])<=int(r['cap'])
        if int(r['d'])==D and r['table']=='mixed':
            n=sum(2**(D-i+1)-1 for i in range(D))
            q=int(r['sample'])
            larger=min(int(r['remaining']),q+(int(r['cap'])-int(r['reads']))//n)
            print('mixed',D,r['seed'],'error',r['error'],'sample',q,'affordable',larger)
