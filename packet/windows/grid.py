"""Construct finite restrictions, full torus instances, and their DIMACS encodings."""
import itertools
import sys


def grid(w, h, wrap_x=True, wrap_y=False):
    edges = []
    for x, y in itertools.product(range(w), range(h)):
        if wrap_x or x + 1 < w:
            edges.append(((x, y), ((x + 1) % w, y)))
        if wrap_y or y + 1 < h:
            edges.append(((x, y), (x, (y + 1) % h)))
    return edges


def encode(edges, k, fixed):
    incident = {}
    for i, (a, b) in enumerate(edges):
        incident.setdefault(a, []).append((b, i))
        incident.setdefault(b, []).append((a, i))
    clauses = []
    top = k * len(edges)

    def var(i, c):
        return 1 + i * k + c

    for i in range(len(edges)):
        row = [var(i, c) for c in range(k)]
        clauses.append(row)
        clauses.extend([-a, -b] for a, b in itertools.combinations(row, 2))
    for adj in incident.values():
        for (_, i), (_, j) in itertools.combinations(adj, 2):
            for c in range(k):
                clauses.append([-var(i,c), -var(j,c)])
    equal = {}

    def same(i, j):
        nonlocal top
        key = tuple(sorted((i, j)))
        if key not in equal:
            top += 1
            equal[key] = top
            for c in range(k):
                clauses.append([-var(i,c), -var(j,c), top])
        return equal[key]

    def walk(start, vertices, ids):
        v = vertices[-1]
        for u, e in incident[v]:
            if u in vertices and not (len(ids) == 3 and u == start):
                continue
            seq = ids + (e,)
            if len(seq) < 4:
                walk(start, vertices + (u,), seq)
            elif seq[0] < seq[-1]:
                yield_pair = tuple(sorted((same(seq[0],seq[2]),same(seq[1],seq[3]))))
                forbidden.add(yield_pair)
    forbidden = set()
    for v in incident:
        walk(v, (v,), ())
    clauses.extend([-a,-b] for a,b in sorted(forbidden))
    for i,c in fixed:
        clauses.append([var(i,c)])
    return top, clauses


def symmetry(edges):
    counts = {}
    for i, edge in enumerate(edges):
        for v in edge:
            counts.setdefault(v, []).append(i)
    return list(zip(max(counts.values(), key=len), range(6)))


def dimacs(top, clauses, out):
    print('p cnf', top,len(clauses),file=out)
    for clause in clauses:
        print(*clause,0,file=out)


if __name__ == '__main__':
    w,h,wx,wy = map(int,sys.argv[1:])
    edges = grid(w,h,wx,wy)
    dimacs(*encode(edges,6,symmetry(edges)),sys.stdout)
