import itertools,hashlib
from collections import defaultdict
from pathlib import Path
GROUP=list(itertools.permutations(range(6)))

class CNF:
    def __init__(self):
        self.n=0
        self.cs=[]
    def variables(self,k):
        lo=self.n+1
        self.n+=k
        return list(range(lo,self.n+1))
    def add(self,*clause):
        self.cs.append(clause)
    def one(self,choices):
        self.add(*choices)
        if len(choices)<6:
            for a,b in itertools.combinations(choices,2):self.add(-a,-b)
            return
        # If a choice was true to the left, all later choices are false.
        flags=self.variables(len(choices)-1)
        for i,a in enumerate(choices):
            if i:self.add(-flags[i-1],-a)
            if i<len(flags):
                self.add(-a,flags[i])
                if i:self.add(-flags[i-1],flags[i])
    def write(self,path):
        with path.open('w') as f:
            print('p cnf',self.n,len(self.cs),file=f)
            for c in self.cs:print(*c,0,file=f)

def missing(blocks,w,root,listed,index):
    # Position zero is a least-ID block on the loop.
    domains=[[root]]
    for _ in range(1,w):
        domains.append(sorted({j for i in domains[-1] for j in index[blocks[i][1]] if j>=root}))
    closing=any(blocks[i][1]==blocks[root][0] for i in domains[-1])
    if closing:
        # In a loop each chosen position also has a suffix back to the root.
        # Ignore color frames here; the independent DFS uses colored reverse states.
        ends={blocks[root][0]}
        for x in reversed(range(1,w)):
            domains[x]=[i for i in domains[x] if blocks[i][1] in ends]
            ends={blocks[i][0] for i in domains[x]}
    cnf=CNF()
    choose=[dict(zip(d,cnf.variables(len(d)))) for d in domains]
    for x,domain in enumerate(domains):
        cnf.one(list(choose[x].values()))
        nx=choose[(x+1)%w]
        for i in domain:
            cnf.add(-choose[x][i],*[nx[j] for j in index[blocks[i][1]] if j in nx])
    # With no possible closing edge the uncolored graph already suffices.
    if not closing:
        return cnf,choose
    frame=[[cnf.variables(3) for c in range(6)] for x in range(w)]
    for c in range(6):
        for bit,v in enumerate(frame[0][c]):cnf.add(v if c>>bit&1 else -v)
    for x,domain in enumerate(domains):
        labels=sorted({blocks[i][5] for i in domain})
        active=dict(zip(labels,cnf.variables(len(labels))))
        for i in domain:cnf.add(-choose[x][i],active[blocks[i][5]])
        for g,on in active.items():
            for c,s in enumerate(GROUP[g]):
                for a,b in zip(frame[x][s],frame[(x+1)%w][c]):
                    cnf.add(-on,-a,b)
                    cnf.add(-on,a,-b)
    for word in listed.get(root,()):
        if all(i in row for i,row in zip(word,choose)):
            cnf.add(*[-row[i] for i,row in zip(word,choose)])
    return cnf,choose

def rotations(belts):
    out=defaultdict(set)
    for word in belts:
        for j,i in enumerate(word):
            if i==min(word):out[i].add(tuple(word[j:]+word[:j]))
    return {i:sorted(words) for i,words in out.items()}

def recurrence(count,arcs):
    cnf=CNF()
    nodes=cnf.variables(count)
    cnf.add(*nodes)
    for i,u in enumerate(nodes):
        cnf.add(-u,*[nodes[j] for origin,j in arcs if origin==i])
    return cnf

def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

