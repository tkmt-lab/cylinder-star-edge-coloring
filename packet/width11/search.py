from itertools import combinations
M = 11
COLORS = range(6)

class Formula:
    def __init__(self):
        self.count = 0
        self.labels = {}
        self.clauses = []

    def fresh(self):
        self.count += 1
        return self.count

    def row(self, key):
        if key not in self.labels:
            self.labels[key] = [self.fresh() for _ in COLORS]
        return self.labels[key]

    def exactly_one(self, row):
        self.clauses.append(row)
        self.clauses.extend((-a, -b) for a, b in combinations(row, 2))

    def save(self, path):
        with path.open('w') as out:
            print('p cnf', self.count, len(self.clauses), file=out)
            for clause in self.clauses:
                print(*clause, 0, file=out)


def formula(k, s, b, normalize=True):
    f = Formula()

    def row(kind, x, y):
        return f.row((kind, x % M, y))

    def around(x, y):
        arcs = [(row('H', x-1, y), x-1, y), (row('H', x, y), x+1, y)]
        if y+1 < k or s:
            arcs.append((row('V', x, y), x, y+1))
        if y > 0 or s:
            arcs.append((row('V', x, y-1), x, y-1))
        return arcs

    for y in range(k):
        for x in range(M):
            f.exactly_one(row('H', x, y))
            if s or y < k-1:
                f.exactly_one(row('V', x, y))
            arcs = around(x, y)
            palette = row('P', x, y)
            degree = len(arcs)
            for c, p in enumerate(palette):
                edges = [e[c] for e, _, _ in arcs]
                f.clauses.append([-p, *edges])
                for e in edges:
                    f.clauses.append([-e, p])
                f.clauses.extend((-u, -v) for u, v in combinations(edges, 2))
            f.clauses.extend(combinations(palette, 7-degree))
            f.clauses.extend(tuple(-p for p in subset) for subset in combinations(palette, degree+1))
            flags = {}
            for i, (_, u, v) in enumerate(arcs):
                outer = row('P', u, v)
                for j, (edge, _, _) in enumerate(arcs):
                    if i == j:
                        continue
                    bit = flags[i,j] = f.fresh()
                    for lit, p in zip(edge, outer):
                        f.clauses.extend(((-lit,-p,bit), (-lit,p,-bit)))
                other_degree = 4 if s or 0 < v < k-1 else 3
                lower = max(0, degree+other_degree-7)
                f.clauses.extend(combinations([flags[i,j] for j in range(degree) if i != j],
                                              degree-lower))
            for i, j in combinations(range(degree), 2):
                f.clauses.append((-flags[i,j], -flags[j,i]))

    if s:
        perm = [f.row(('perm', c)) for c in COLORS]
        for entries in [*perm, *zip(*perm)]:
            f.exactly_one(entries)
        for x in range(M):
            for kind, y in [('P',-1), ('P',0), ('V',-1)]:
                # The only ghost objects are the incoming vertical edges
                # and the two layers of neighbouring vertex palettes.
                a = row(kind, x, y)
                z = row(kind, s*x+b, y+k)
                for c, lit in enumerate(a):
                    for d, moved in enumerate(z):
                        choice = perm[c][d]
                        f.clauses.extend(((-choice,-lit,moved), (-choice,lit,-moved)))
    if not normalize:
        return f
    center = k//2
    for c, (edge, _, _) in enumerate(around(0,center)):
        f.clauses.append((edge[c],))
    ring = [row('H', x, center) for x in range(M)]
    for i, edge in enumerate(ring):
        f.clauses.append([-edge[5], *(prev[4] for prev in ring[:i])])
    return f


