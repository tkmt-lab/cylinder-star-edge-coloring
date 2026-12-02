"""Verify two local rejection rules independently of their search implementations."""
from collections import deque
import numpy as np

def check_component_order(source, target, component):
    """Supply a monotone order on the components; a cycle cannot cross a strict step."""
    labels, renumber = np.unique(component, return_inverse=True)
    n = len(labels)
    u = renumber[source]
    v = renumber[target]
    cross = u != v
    if not cross.any():
        return
    pairs = np.unique(u[cross].astype(np.int64) * n + v[cross])
    starts, ends = np.divmod(pairs, n)
    offsets = np.zeros(n + 1, dtype=np.int64)
    offsets[1:] = np.cumsum(np.bincount(starts, minlength=n))
    indegree = np.bincount(ends, minlength=n)
    queue = deque(np.flatnonzero(indegree == 0).tolist())
    rank = np.full(n, -1, dtype=np.int64)
    visited = 0
    while queue:
        i = queue.popleft()
        rank[i] = visited
        visited += 1
        for j in ends[offsets[i]:offsets[i+1]]:
            indegree[j] -= 1
            if indegree[j] == 0:
                queue.append(j)
    assert visited == n
    assert np.all(rank[u] <= rank[v]) and np.all(rank[u[cross]] < rank[v[cross]])

def check_exact_return(source, target, n, steps, keep):
    """Propagate destinations backward, 64 at a time, on the unmodified edge list."""
    pairs = np.unique(source.astype(np.int64) * n + target)
    u, v = np.divmod(pairs, n)
    for offset in range(0, n, 64):
        length = min(64, n - offset)
        result = np.zeros(n, dtype=np.uint64)
        result[offset:offset+length] = np.uint64(1) << np.arange(length, dtype=np.uint64)
        for _ in range(steps):
            previous = np.zeros_like(result)
            np.bitwise_or.at(previous, u, result[v])
            result = previous
        selected = (source >= offset) & (source < offset + length)
        bit = (source[selected] - offset).astype(np.uint64)
        possible = ((result[target[selected]] >> bit) & 1).astype(bool)
        assert np.array_equal(possible, keep[selected])
