"""Independent color check via connected components of each pair of colors."""
from itertools import combinations


def validate(edges, colors, k):
    if len(edges) != len(colors) or any(type(c) != int or c not in range(k) for c in colors):
        return False
    used = set()
    for (a,b), color in zip(edges, colors):
        if (a,color) in used or (b,color) in used:
            return False
        used.update(((a,color),(b,color)))
    for pair in combinations(range(k),2):
        neighbors = {}
        for (a,b), color in zip(edges, colors):
            if color in pair:
                neighbors.setdefault(a,[]).append(b)
                neighbors.setdefault(b,[]).append(a)
        seen = set()
        for root in neighbors:
            if root in seen:
                continue
            stack = [root]
            seen.add(root)
            degrees = 0
            while stack:
                v = stack.pop()
                degrees += len(neighbors[v])
                for u in neighbors[v]:
                    if u not in seen:
                        seen.add(u)
                        stack.append(u)
            if degrees >= 8:
                return False
    return True


def read_model(path, edges, k):
    lines = open(path).read().splitlines()
    if 's SATISFIABLE' not in lines:
        raise ValueError('missing SAT')
    chosen = {int(t) for line in lines if line.startswith('v ') for t in line.split()[1:]}
    colors = []
    for i in range(len(edges)):
        c, = [c for c in range(k) if k*i+c+1 in chosen]
        colors.append(c)
    return colors
