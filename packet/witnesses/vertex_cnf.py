"""An alternative exact encoding with local color incidence and cycle symmetry."""
import itertools
import sys
from verify import graph

m = 11
n = int(sys.argv[1])
adj = graph([("0"*m, "0"*m if y<n-1 else "") for y in range(n)])
ids = {(u,v):i for i,(u,v) in enumerate((u,v) for u in adj for v in adj[u] if u<v)}
edges = len(ids)
clauses = []
last = 6*(edges+len(adj))


def color(u,v,c):
    return 6*ids[tuple(sorted((u,v)))]+c+1


def has(v,c):
    return 6*(edges+v)+c+1


def fresh():
    global last
    last += 1
    return last


def one_of(variables):
    clauses.append(variables)
    clauses.extend([-a,-b] for a,b in itertools.combinations(variables,2))


for u,v in ids:
    one_of([color(u,v,c) for c in range(6)])
for v,nb in adj.items():
    for c in range(6):
        incident = [color(u,v,c) for u in nb]
        clauses.append([-has(v,c),*incident])
        clauses.extend([-i,has(v,c)] for i in incident)
        clauses.extend([-a,-b] for a,b in itertools.combinations(incident,2))
    # Exactly deg(v) colors are present; these redundant clauses propagate absence.
    for subset in itertools.combinations(range(6),len(nb)+1):
        clauses.append([-has(v,c) for c in subset])
    for subset in itertools.combinations(range(6),7-len(nb)):
        clauses.append([has(v,c) for c in subset])
    # If two middle edges carry a,b, their two outer ends cannot see b,a.
    for u,w in itertools.combinations(nb,2):
        for a,b in itertools.permutations(range(6),2):
            clauses.append([-color(u,v,a),-color(v,w,b),-has(u,b),-has(w,a)])

# Choose a rotation/reflection with lexicographically maximal horizontal
# equalities on the middle cycle. Geometric symmetries preserve all constraints.
y = n//2
ring = [ids[tuple(sorted((m*y+x,m*y+(x+1)%m)))] for x in range(m)]
eq = {}
for i,j in itertools.combinations(range(m),2):
    var = eq[i,j] = fresh()
    for c in range(6):
        a = 6*ring[i]+c+1
        b = 6*ring[j]+c+1
        clauses.extend([[-a,-b,var],[-var,-a,b],[-var,-b,a]])
def seq(start,step):
    return [eq[tuple(sorted(((start+i*step)%m,(start+(i+d)*step)%m)))]
            for d in range(2,6) for i in range(m)]
ref = seq(0,1)
for step in (1,-1):
    for start in range(m):
        active = []
        for a,b in zip(ref,seq(start,step)):
            if a==b:
                continue
            clauses.append(active+[a,-b])
            # While the leading bits agree, propagate the active prefix.
            v = fresh()
            clauses.extend([active+[-a,-b,v],active+[a,b,v]])
            active=[-v]

# Relabel colors by order of first occurrence, starting along selected cycle.
order = list(dict.fromkeys(ring+list(ids.values())))
for c in range(1,6):
    seen = None
    for e in order:
        use = 6*e+c+1
        prev = 6*e+c
        clauses.append([-use]+([seen] if seen is not None else []))
        v = fresh()
        clauses.append([-v,prev]+([seen] if seen is not None else []))
        clauses.append([-prev,v])
        if seen is not None:
            clauses.append([-seen,v])
        seen = v
if "--matching" in sys.argv:
    from matching import strengthen
    strengthen(adj, color, fresh, clauses)

print("p cnf",last,len(clauses))
for cl in clauses: print(*cl,0)
