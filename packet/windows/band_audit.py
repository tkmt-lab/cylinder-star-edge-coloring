"""An independent trace count and direct validation for the last band enumeration."""
import itertools
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from check import validate


def run(directory):
    words = (directory/'b2.words').read_text().splitlines()
    edges=[]
    for y in range(5):
        for x in range(5):
            if x:
                edges.append(((x-1,y),(x,y)))
            if y:
                edges.append(((x,y-1),(x,y)))
    perms=list(itertools.permutations(range(6)))
    index={p:i for i,p in enumerate(perms)}
    compose={}
    adj=defaultdict(list)
    for word in words:
        pair=[]
        for offset in [0,1]:
            view=[int(c) for (a,b),c in zip(edges,word) if offset<=a[0] and b[0]<offset+4]
            palette=tuple(dict.fromkeys(view))
            if len(palette)!=6:
                raise ValueError('trace requires a unique frame on every overlap')
            pair.append((tuple(palette.index(c) for c in view),palette))
        (u,left),(v,right)=pair
        rel=tuple(left.index(c) for c in right)
        if rel not in compose:
            compose[rel]=[index[tuple(p[c] for c in rel)] for p in perms]
        adj[u].append((v,compose[rel]))
    trace=0
    for root in list(adj):
        states=Counter({(root,0):1})
        for _ in range(19):
            new=Counter()
            for (node,color_frame),count in states.items():
                for dest,action in adj[node]:
                    new[dest,action[color_frame]]+=count
            states=new
        trace+=states[root,0]

    ring_edges=[]
    for x in range(19):
        ring_edges.extend([((x,y),(x,y+1)) for y in range(4)])
        ring_edges.extend([((x,y),((x+1)%19,y)) for y in range(5)])
    rings=(directory/'rings.words').read_text().splitlines()
    if trace!=len(rings) or len(set(rings))!=trace:
        raise ValueError('trace and ring cardinalities disagree')
    allowed=set(words)
    for line in rings:
        colors=list(map(int,line))
        if not validate(ring_edges,colors,6):
            raise ValueError('invalid band')
        if tuple(dict.fromkeys(colors))!=tuple(range(6)):
            raise ValueError('noncanonical band')
        lookup=dict(zip(ring_edges,colors))
        for start in range(19):
            local=[lookup[(((x+start)%19,y),((u+start)%19,v))] for (x,y),(u,v) in edges]
            palette=tuple(dict.fromkeys(local))
            if ''.join(str(palette.index(c)) for c in local) not in allowed:
                raise ValueError('forbidden window')
    return {'closed_walk_trace_mod_global_colors':trace,'distinct_canonical_valid_bands':len(rings),
            'checked_five_column_windows':19*len(rings),'colors_per_overlap':6}


if __name__=='__main__':
    print(json.dumps(run(Path(sys.argv[1])),indent=2))
