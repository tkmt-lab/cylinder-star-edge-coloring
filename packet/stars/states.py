"""A row contains left/right cycle edges, lower/upper spokes and one blocker bit per site."""
from dataclasses import dataclass
from math import factorial

@dataclass(frozen=True)
class Row:
    right: tuple
    down: tuple
    up: tuple
    upper_blocks: tuple

    def palette(self,i):
        i %= len(self.right)
        return {self.right[i-1],self.right[i],self.down[i],self.up[i]}

    def valid(self):
        w=len(self.right)
        if not (w>=3 and len(self.down)==len(self.up)==len(self.upper_blocks)==w):
            return False
        if any(type(b)!=int or not 0<=b<6 for b in self.right+self.up+self.down):
            return False
        if any(b not in (False,True) for b in self.upper_blocks):
            return False
        for x in range(w):
            if len(self.palette(x))<4:
                return False
            if self.right[x] in self.palette(x-1) and self.right[x-1] in self.palette(x+1):
                return False
        return True

def transition(lo,hi):
    if lo.up!=hi.down or not lo.valid() or not hi.valid():
        return False
    for x,spoke in enumerate(lo.up):
        if lo.upper_blocks[x] and lo.down[x] in hi.palette(x):
            return False
        if not hi.upper_blocks[x] and hi.up[x] in lo.palette(x):
            return False
        for row,other in ((lo,hi),(hi,lo)):
            for step,side in ((-1,row.right[x-1]),(1,row.right[x])):
                if spoke in row.palette(x+step) and side in other.palette(x):
                    return False
    return True

def rows_from_edges(right,up):
    # Torus with H[y,x], V[y,x]. Choose the lower blocker whenever possible.
    n,w=len(right),len(right[0])
    def pal(y,x):
        return {right[y%n][x-1],right[y%n][x],up[(y-1)%n][x],up[y%n][x]}
    return [Row(tuple(right[y]),tuple(up[y-1]),tuple(up[y]),
                tuple(up[y][x] in pal(y-1,x) for x in range(w))) for y in range(n)]

def bounds():
    w=19
    raw=(5**w-5)*24**w
    orbits=raw//(w*factorial(6))
    return {'raw':raw,'orbits_at_most':orbits,'N0_if_empty':orbits+3}

if __name__=='__main__':
    print(bounds())
