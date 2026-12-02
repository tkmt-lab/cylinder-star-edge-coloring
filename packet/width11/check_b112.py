from pathlib import Path

class Failure(Exception):
    pass

def need(ok, message):
    if not ok:
        raise Failure(message)

def parse_cnf(path):
    n, count, clauses, pending = None, None, [], []
    with Path(path).open() as f:
        for line in f:
            s = line.split()
            if not s or s[0] == 'c':
                continue
            if s[0] == 'p':
                need(n is None and not clauses and not pending and len(s) == 4 and s[1] == 'cnf', 'CNF header')
                n, count = map(int, s[2:])
                need(n >= 0 and count >= 0, 'negative CNF header')
                continue
            need(n is not None, 'missing CNF header')
            for word in s:
                lit = int(word)
                need(abs(lit) <= n, 'CNF literal outside range')
                if lit:
                    pending.append(lit)
                else:
                    clauses.append(tuple(pending))
                    pending = []
    need(n is not None and not pending and len(clauses) == count, 'CNF length')
    return n, clauses

