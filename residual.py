"""Post hoc, fixed mixed D=4,d=4. Integrate over the final uniform sample."""
import csv
from fractions import Fraction as F
from random import Random
from pathlib import Path
rng=Random(48404)
c=[]
for j in range(4096):
    row=bytearray(rng.randbytes(259).translate(bytes(i%2 for i in range(256))))
    h=0
    for i,n in enumerate((31,15,7,3),1):
        if j<4096//(2**(6*i//4)):
            rng.randrange(n)
            h+=1
    p=(sum(row[59:])+rng.randrange(2))%2
    rng.randrange(3)
    c.append((1-2*p)*(h%2))
def variance(r,q,total,squares):
    return F(r-q,q*(r-1))*(r*squares-total**2)
with Path(__file__).with_name('runs.csv').open() as f:
    cases=[a for a in csv.DictReader(f) if a['D']==a['d']=='4' and a['table']=='mixed']
assert len(cases)==8
print('seed q capacity old_variance larger_variance first_stage_error_squared')
from run48 import trial
logs=dict(trial(4,4,"mixed",diagnostic=True))
for a in cases:
    seed=int(a['seed'])
    idx=list(range(4096))
    Random(seed).shuffle(idx)
    r=int(a['remaining'])
    tail=[c[x] for x in idx[-r:]]
    q=int(a['sample'])
    q2=min(r,q+(int(a['cap'])-int(a['reads']))//56)
    est,delta=logs[seed]
    assert est==F(a['estimate'])
    prefix=est-F(r*delta,q)+sum(tail)-int(a['truth'])
    assert prefix.denominator==1
    if int(a['stages'].split('/')[0])==4096-r: assert prefix==0
    prefix=prefix**2
    print(seed,q,q2,*[round(float(variance(r,s,sum(tail),sum(x*x for x in tail))),3) for s in (q,q2)],prefix)
