"""Read the selector table from the final CNF; audit coverage by set partitions."""
from itertools import combinations
from pathlib import Path
import sys
import search

from check_b112 import parse_cnf


def all_rings(m):
    # Form each unordered partition once by inserting a set which contains
    # the least remaining position. Each set is an independent color class.
    full=(1<<m)-1
    classes=[s for s in range(1,full+1) if not (s & (((s<<1)&full)|(s>>(m-1))))]
    choices=[[s for s in classes if s&(1<<x)] for x in range(m)]
    result=set()

    def visit(left,blocks):
        if not left:
            labels={i:b for b in blocks for i in range(m) if b & (1<<i)}
            if all(labels[i]!=labels[(i+2)%m] or labels[(i+1)%m]!=labels[(i+3)%m]
                   for i in range(m)):
                result.add(tuple(sorted(blocks)))
            return
        if len(blocks)==6:
            return
        first=(left&-left).bit_length()-1
        for block in choices[first]:
            if block&left==block:
                visit(left^block,blocks+(block,))

    visit(full,())
    return result


def orbit(word):
    m=len(word)
    return {tuple(sorted(sum(1<<((s*x+b)%m) for x,c in enumerate(word) if c==color)
                         for color in set(word)))
            for s in (-1,1) for b in range(m)}


def audit(path):
    n,clauses=parse_cnf(path)
    f=search.formula(9,0,0,normalize=False)
    size=len(f.clauses)
    assert clauses[:size]==list(map(tuple,f.clauses))
    selectors=clauses[size]
    assert selectors==tuple(range(f.count+1,n+1))
    words=[[] for _ in selectors]
    pos=size+1
    for x in range(11):
        edge=f.labels['H',x,4]
        for i,z in enumerate(selectors):
            neg,lit=clauses[pos]
            pos+=1
            assert neg==-z and lit in edge
            words[i].append(edge.index(lit))
        for c,lit in enumerate(edge):
            assert clauses[pos]==(-lit,*(z for z,w in zip(selectors,words) if w[-1]==c))
            pos+=1
    assert pos==len(clauses)
    covered=set()
    for word in words:
        images=orbit(word)
        assert not images.intersection(covered)
        covered.update(images)
    all_legal=all_rings(11)
    assert covered==all_legal
    print('selectors',len(words),'disjoint orbits',len(words),'covered partitions',len(covered),
          'legal partitions',len(all_legal),'missing',len(all_legal-covered),
          'extra',len(covered-all_legal),'CNF clauses checked',pos)


if __name__=='__main__':
    audit(Path(sys.argv[1]))
