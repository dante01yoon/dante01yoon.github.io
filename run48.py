"""Python 3.9+, standard library. python3 run48.py > runs.csv"""
from fractions import Fraction
from random import Random
import csv,sys
from itertools import product

def trial(D,d,kind,m=4096,diagnostic=False):
    sizes=[2**(D-j+1)-1 for j in range(D)]
    M=sum(sizes)
    K=8*(M-sizes[0])
    N=M+K+3
    t3=3*(sizes[0]+K)+8
    cap=(m*t3+2)//3
    groups=[]
    n=0
    for length in sizes[:d or 1]:
        groups.append(range(n,n+length))
        n+=length
    end=n+3*(3*(M-n)+1)
    rng=Random(48000+D*100+d)
    rows=[]
    truth=0
    for j in range(m):
        row=bytearray(rng.randbytes(N).translate(bytes(i%2 for i in range(256))))
        if kind!='dense':
            if d:
                row[:n]=bytes(n)
                for b,g in enumerate(groups,1):
                    if kind=='mixed' and j<m//(2**(6*b//d)):
                        row[rng.choice(g)]=1
            for b in range(n,end,3):
                val=rng.randrange(2)
                row[b:b+3]=bytes([val]*3)
                row[b+rng.randrange(3)]=1-val
        rows.append(row)
        score=sum(row[end:])+sum(sum(row[i:i+3])>=2 for i in range(n,end,3))
        if d:
            for g in groups:
                if not any(row[g.start:g.stop]): break
                score+=1
        else: score+=sum(row[:n])
        truth+=score%2

    def execute(seed,table):
        rnd=Random(seed)
        seen=[bytearray(N) for _ in table]
        left=cap
        def ask(y):
            nonlocal left
            assert left>0 and not seen[x][y]
            seen[x][y]=1
            left-=1
            return table[x][y]
        def aux():
            v=0
            for y in range(n,end,3):
                a,b,c=rnd.sample(range(y,y+3),3)
                u,w=ask(a),ask(b)
                v^=u if u==w else ask(c)
            for y in range(end,N): v^=ask(y)
            return v
        idx=list(range(m))
        rnd.shuffle(idx)
        stage=total=0
        stages=[0]*max(d,1)
        for pos,x in enumerate(idx):
            r=m-pos
            z=t3*r-3*left
            if r<=2*N or z>=3*r: break
            while stage+1<d and z>0 and z**(2*d)*m**(d-stage-1)>=(3*r)**(2*d):
                stage+=1
            stages[stage]+=1
            v=aux()
            if not d:
                total+=v^(sum(ask(y) for y in range(n))%2)
                continue
            k=d-stage
            full=stage==0 or rnd.randrange(2)
            h=0
            for g in groups[:d if full else k]:
                if not any(ask(y) for y in rnd.sample(g,len(g))): break
                h+=1
            y=2*(h%2)-min(k,h)%2 if full else h%2
            total+=v+(1-2*v)*y
        assert 6*left>(2*t3-9)*r
        tail=idx[pos:]
        rnd.shuffle(tail)
        q=min(r,left//N) if not d or left>=N*r else r//M
        assert q>0
        delta=0
        for j,x in enumerate(tail):
            if j>=q and not d: break
            if q==r or not d:
                bits=[ask(y) for y in range(N)]
                v=(sum(bits[end:])+sum((bits[b]+bits[b+1]+bits[b+2])//2 for b in range(n,end,3)))%2
            else:
                v=aux()
                if j<q: bits=[ask(y) for y in range(n)]
            if not d:
                delta+=v^(sum(bits[:n])%2)
            else:
                total+=v
                if j<q:
                    h=0
                    for g in groups:
                        if not max(bits[g.start:g.stop]): break
                        h+=1
                    delta+=(1-2*v)*(h%2)
        estimate=total+Fraction(delta*r,q)
        if q==r and not sum(stages[1:]): assert estimate==truth
        assert cap-left==sum(map(sum,seen))
        if diagnostic: return (estimate,delta),seen
        return (estimate,cap-left,r,q,'/'.join(map(str,stages))),seen

    for seed in range(480,488):
        result,seen=execute(seed,rows)
        alt=[bytearray(a^b^1 for a,b in zip(row,mask)) for row,mask in zip(rows,seen)]
        assert execute(seed,alt)==(result,seen)
        if diagnostic:
            yield seed,result
            continue
        val,used,r,q,counts=result
        yield D,d,kind,seed,N,cap,used,truth,val,val-truth,r,q,counts

def batch(args):
    return list(trial(*args))

if __name__=='__main__':
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('D d table seed width cap reads truth estimate error remaining sample stages'.split())
    from multiprocessing import Pool
    tasks=[(D,d,kind) for D in (4,5) for d in range(D+1) for kind in ('empty','mixed','dense')]
    with Pool(8) as pool:
        for rows in pool.imap(batch,tasks):
            out.writerows(rows)
            sys.stdout.flush()
