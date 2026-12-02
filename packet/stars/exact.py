"""List physical length-w returns in the normalized overlap graph.
Fix the least block ID on a cycle, and use a single frame at its first cell."""
from collections import defaultdict
from itertools import permutations
from pathlib import Path
import struct,sys
def records(file):
    return list(struct.iter_unpack('<7i',Path(file).read_bytes()))
def search(file,w,limit=1000000):
    blocks=records(file)
    group=list(permutations(range(6)))
    names={g:i for i,g in enumerate(group)}
    moves={g for *_,g,gy in blocks}
    inverse={g:names[tuple(group[g].index(i) for i in range(6))] for g in moves}
    moves|=set(inverse.values())
    mul={g:[names[tuple(p[b] for b in group[g])] for p in group] for g in moves}
    byleft=defaultdict(list)
    for i,row in enumerate(blocks):byleft[row[0]].append((i,row[1],row[5]))
    byright=defaultdict(list)
    for i,row in enumerate(blocks):byright[row[1]].append((i,row[0],inverse[row[5]]))
    belts=set()
    def necklace(s):
        s=tuple(s)
        return min(s[i:]+s[:i] for i in range(w))
    path=[]
    def dfs(start,u,g,left,least):
        if (u,g) not in can[left]:return
        if left==0:
            if u==start and g==0:
                belts.add(necklace(path))
                if len(belts)>limit:raise RuntimeError('belt cap')
            return
        for i,v,t in byleft[u]:
            if i<least:continue
            path.append(i)
            dfs(start,v,mul[t][g],left-1,least)
            path.pop()
    for i,(u,v,_,_,_,g,_) in enumerate(blocks):
        can=[{(u,0)}]
        for _ in range(w-1):
            can.append({(s,mul[t][a]) for dest,a in can[-1] for j,s,t in byright[dest] if j>=i})
        path.append(i)
        dfs(u,v,g,w-1,i)
        path.pop()
    arcs={(necklace([blocks[i][2] for i in belt]),necklace([blocks[i][3] for i in belt])) for belt in belts}
    nodes=sorted({s for e in arcs for s in e})
    index={s:i for i,s in enumerate(nodes)}
    return sorted(belts),nodes,sorted((index[a],index[b]) for a,b in arcs)
if __name__=='__main__':
    belts,nodes,arcs=search(sys.argv[1],int(sys.argv[2]))
    print('belts',len(belts),'vertical interfaces',len(nodes),'vertical arcs',len(arcs))
    Path(sys.argv[3]).write_text(''.join(f'{a} {b}\n' for a,b in arcs))
