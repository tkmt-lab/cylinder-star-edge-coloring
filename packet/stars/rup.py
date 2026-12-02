"""Strict ASCII LRAT subset. Each addition must have a positive unit/conflict trace."""
import sys

def check(cnf,proof):
    if not __debug__:
        raise ValueError('assertions required')
    db={}
    with open(cnf) as f:
        tag,kind,n,m=f.readline().split()
        assert (tag,kind)==('p','cnf')
        n,m=int(n),int(m)
        for i,line in enumerate(f,1):
            *clause,end=map(int,line.split())
            assert end==0 and all(0<abs(x)<=n for x in clause)
            db[i]=tuple(dict.fromkeys(clause))
        assert len(db)==m
    last=m
    empty=False
    additions=deletions=0
    with open(proof) as f:
        for line in f:
            cols=line.split()
            ident=int(cols[0])
            if cols[1]=='d':
                assert int(cols[-1])==0
                for sym in cols[2:-1]:
                    del db[int(sym)]
                    deletions+=1
                continue
            vals=list(map(int,cols[1:]))
            pos=vals.index(0)
            clause,hints=vals[:pos],vals[pos+1:-1]
            assert ident>last and vals[-1]==0 and hints
            assert all(0<abs(x)<=n for x in clause)
            true={-x for x in clause}
            assert not any(-x in true for x in true)
            for j,h in enumerate(hints):
                assert h>0
                reason=db[h]
                assert not any(x in true for x in reason)
                left=[x for x in reason if -x not in true]
                if j+1==len(hints):
                    assert left==[]
                else:
                    assert len(left)==1
                    true.add(left[0])
            db[ident]=tuple(dict.fromkeys(clause))
            last=ident
            additions+=1
            empty |= not clause
    if not empty:
        raise ValueError('no checked empty clause')
    return additions,deletions

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('checks require assertions enabled')
    a,d=check(*sys.argv[1:])
    print('VERIFIED UNSAT',a,'additions',d,'deletions')
