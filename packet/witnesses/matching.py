"""Redundant deductions for the intersection of the two stars at an edge."""
from itertools import combinations


def strengthen(adj, color, fresh, clauses):
    # Shared[(v,u,w)] says that the color on vw occurs beyond vu at u.
    shared = {}
    same = {}
    for v in adj:
        for u in adj[v]:
            if u<v:
                continue
            rows = [w for w in adj[v] if w!=u]
            cols = [z for z in adj[u] if z!=v]
            matrix = {}
            for w in rows:
                for z in cols:
                    e,f = tuple(sorted((v,w))),tuple(sorted((u,z)))
                    key=tuple(sorted((e,f)))
                    if key not in same:
                        var=same[key]=fresh()
                        for c in range(6):
                            a,b=color(*e,c),color(*f,c)
                            clauses.extend([[-a,-b,var],[-var,-a,b],[-var,-b,a]])
                    matrix[w,z]=same[key]
            for left,right,indices,groups in [
                (v,u,rows,[[matrix[w,z] for z in cols] for w in rows]),
                (u,v,cols,[[matrix[w,z] for w in rows] for z in cols])]:
                for neighbor,group in zip(indices,groups):
                    flag=shared[left,right,neighbor]=fresh()
                    clauses.append([-flag]+group)
                    clauses.extend([-x,flag] for x in group)
                    clauses.extend([-a,-b] for a,b in combinations(group,2))
            # Apart from the middle color, the two lists lie in five colors.
            # Disjoint sublists of total length six are impossible.
            for nr in range(1,len(rows)+1):
                for rs in combinations(rows,nr):
                    for cs in combinations(cols,6-nr):
                        clauses.append([matrix[w,z] for w in rs for z in cs])
            if len(rows)+len(cols)>5:
                clauses.extend([[shared[v,u,w] for w in rows],
                                [shared[u,v,z] for z in cols]])
    for v,nbs in adj.items():
        for u,w in combinations(nbs,2):
            clauses.append([-shared[v,u,w],-shared[v,w,u]])
