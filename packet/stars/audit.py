"""Independent graph construction and literal path/cycle test of a coloring."""
from itertools import combinations
from collections import defaultdict

def audit(edges, colors, k):
    if len(edges)!=len(colors) or any(type(b)!=int or not 0<=b<k for b in colors):
        return 'domain'
    adj=defaultdict(list)
    for (v,u),b in zip(edges,colors):
        adj[u].append((v,b))
        adj[v].append((u,b))
    if any(len({b for u,b in nb})!=len(nb) for nb in adj.values()):
        return 'incident'
    def walk(path,used):
        for u,b in adj[path[-1]]:
            nxt=used|{b}
            if len(nxt)>2:
                continue
            if len(path)==4:
                if u==path[0]:
                    return 'cycle'
                if u not in path:
                    return 'path'
            elif u not in path:
                err=walk(path+[u],nxt)
                if err:
                    return err
    for v in adj:
        err=walk([v],set())
        if err:
            return err
    return 'valid'

def grid_edges(w,h,wrap):
    edges=[]
    for y in range(h):
        for x in range(w):
            edges.append(((x,y),((x+1)%w,y)))
            if y<h-1 or wrap:
                edges.append(((x,y),(x,(y+1)%h)))
    return edges

def decode(w,h,k,wrap,model):
    edges=grid_edges(w,h,wrap)
    values={int(z) for line in model.splitlines() if line.startswith('v ') for z in line.split()[1:]}
    colors=[]
    for e in range(len(edges)):
        b,=[b for b in range(k) if 1+e*k+b in values]
        colors.append(b)
    return colors,audit(edges,colors,k)
