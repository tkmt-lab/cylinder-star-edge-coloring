"""Check text LRAT additions by the supplied positive RUP hints only."""
import sys


def verify(cnf, proof):
    clauses = {}
    with open(cnf) as f:
        header = next(f).split()
        if len(header) != 4 or header[:2] != ['p', 'cnf']:
            raise ValueError('invalid DIMACS header')
        nvars, nclauses = map(int,header[2:])
        for i,line in enumerate(f,1):
            terms = list(map(int,line.split()))
            if not terms or terms[-1] or any(not 1 <= abs(t) <= nvars for t in terms[:-1]):
                raise ValueError('invalid input clause')
            clauses[i] = terms[:-1]
    if len(clauses) != nclauses:
        raise ValueError('input length')
    last = nclauses
    additions = 0
    empty = False
    with open(proof) as f:
        for line in f:
            row = line.split()
            idx = int(row[0])
            if row[1] == 'd':
                if row[-1] != '0':
                    raise ValueError('invalid deletion')
                for k in map(int,row[2:-1]):
                    del clauses[k]
                continue
            values = list(map(int,row[1:]))
            split = values.index(0)
            clause, hints = values[:split], values[split+1:-1]
            if idx <= last or values[-1] or not hints:
                raise ValueError('invalid addition')
            last = idx
            assigned = {-v for v in clause}
            conflict = any(-v in assigned for v in assigned)
            for k in hints:
                if k <= 0 or k not in clauses:
                    raise ValueError('invalid RUP reference')
                if conflict:
                    continue
                source = clauses[k]
                if any(t in assigned for t in source):
                    raise ValueError('satisfied hint')
                open_literals = {t for t in source if -t not in assigned}
                if len(open_literals) > 1:
                    raise ValueError('non-unit hint')
                if open_literals:
                    assigned.update(open_literals)
                else:
                    conflict = True
            if not conflict:
                raise ValueError('no unit conflict')
            clauses[idx] = clause
            additions += 1
            empty |= not clause
    if not empty:
        raise ValueError('no empty clause')
    return additions


if __name__ == '__main__':
    print('VERIFIED RUP',verify(*sys.argv[1:]))
