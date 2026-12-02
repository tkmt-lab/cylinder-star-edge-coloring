"""Reconstruct both 4-row endpoints from coordinate-labelled edges of raw rings."""
from collections import defaultdict, deque
from pathlib import Path
import sys

from grid import dimacs


def signature(row):
    renaming = {}
    return ''.join(str(renaming.setdefault(c,len(renaming))) for c in row)


def endpoints(line, w, h):
    # bands.cpp writes each column as h-1 upward and h rightward edges.
    labels = {}
    it = iter(line)
    for x in range(w):
        for direction in ['up','right']:
            for y in range(h-(direction=='up')):
                labels[x,y,direction]=next(it)
    if next(it,None) is not None or set(line)-set('012345'):
        raise ValueError('bad ring')
    return [signature(labels[x,y+dy,d] for y in range(h-1) for x in range(w)
                      for d in ['right','up'] if d=='right' or y<h-2) for dy in (0,1)]


def main(path, dest, w, h):
    arcs=set()
    with open(path) as f:
        for line in f:
            arcs.add(tuple(endpoints(line.strip(),w,h)))
    names=sorted({v for arc in arcs for v in arc})
    ids={v:i+1 for i,v in enumerate(names)}
    g=defaultdict(list)
    indegree=defaultdict(int)
    for a,b in sorted(arcs):
        g[a].append(b)
        indegree[b]+=1
    queue=deque(v for v in names if not indegree[v])
    distance=defaultdict(int)
    processed=0
    while queue:
        a=queue.popleft()
        processed+=1
        for b in g[a]:
            distance[b]=max(distance[b],distance[a]+1)
            indegree[b]-=1
            if not indegree[b]:
                queue.append(b)
    print('4-row states',len(names),'distinct arcs',len(arcs),'topologically removed',processed)
    if len(names)!=processed:
        raise ValueError('cycle in the band graph')
    print('longest path in bands',max(distance.values(),default=0))
    # Some active vertex; each active vertex must have an active successor.
    clauses=[list(ids.values())]+[[-ids[a],*(ids[b] for b in g[a])] for a in names]
    with open(dest,'w') as f:
        dimacs(len(ids),clauses,f)


if __name__=='__main__':
    main(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
