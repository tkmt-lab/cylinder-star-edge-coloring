def parse(raw, m, n, factor):
    rows = [tuple(row.split("|")) for row in raw.strip().split("/")]
    if len(rows) != n or factor not in ("C", "P"):
        raise ValueError("height or topology")
    for y, (h, v) in enumerate(rows):
        if len(h) != m or len(v) != (m if y < n-1 or factor == "C" else 0):
            raise ValueError("row length")
        if set(h+v) - set("012345"):
            raise ValueError("palette")
    return rows


def graph(rows):
    m, n = len(rows[0][0]), len(rows)
    adj = {v: {} for v in range(m*n)}
    for y, (h, vertical) in enumerate(rows):
        for x in range(m):
            v = y*m+x
            edges = [(y*m+(x+1)%m, h[x])]
            if vertical:
                edges.append((((y+1)%n)*m+x, vertical[x]))
            for w, c in edges:
                adj[v][w] = adj[w][v] = int(c)
    return adj


def objects(adj):
    """Exactly one edge list per undirected 4-path or 4-cycle."""
    def extend(vs):
        for w in adj[vs[-1]]:
            if len(vs) == 4:
                if w == vs[0]:
                    if vs[0] == min(vs) and vs[1] < vs[-1]:
                        yield True, vs+(w,)
                elif w not in vs and w > vs[0]:
                    yield False, vs+(w,)
            elif w not in vs:
                yield from extend(vs+(w,))
    for v in adj:
        yield from extend((v,))


def check(adj):
    for v, nb in adj.items():
        if len(nb) != len(set(nb.values())):
            raise ValueError(f"proper at {v}")
    counts = [0, 0]
    for cycle, vs in objects(adj):
        colors = {adj[u][v] for u, v in zip(vs, vs[1:])}
        if len(colors) < 3:
            raise ValueError(f"{'C4' if cycle else 'P5'} {vs}")
        counts[cycle] += 1
    return counts


