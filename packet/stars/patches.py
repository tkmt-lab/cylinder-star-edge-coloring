"""Enumerate two-by-two square neighborhoods modulo color names and D4."""
import itertools

# Internal cycle corners numbered counterclockwise; four peripheral-in-line
# stubs point away along the two face edges at each corner.
xy=((0,0),(1,0),(1,1),(0,1))
def rim():
    e=[]
    for i,p in enumerate(xy):
        q=xy[(i+1)%4]
        r=xy[(i-1)%4]
        e.extend([(p,q),(p,(2*p[0]-q[0],2*p[1]-q[1])),(p,(2*p[0]-r[0],2*p[1]-r[1]))])
    return [tuple(sorted(pair)) for pair in e]
E=rim()
sym=[]
for r in range(4):
 for flip in range(2):
    def move(p):
        x,y=p
        for _ in range(r):x,y=1-y,x
        return (1-x if flip else x,y)
    sym.append([E.index(tuple(sorted(map(move,e)))) for e in E])
def canon(word):
    names={}
    return tuple(names.setdefault(x,len(names)) for x in word)
def orbit(word):
    return {canon(word[j] for j in s) for s in sym}

def enumerate_patches():
    faces=((0,1,2,3),(0,1,0,2)) # all rainbow, or the equal edges rotated to 0 and 2
    result=set()
    for face in faces:
        opts=[list(itertools.permutations(set(range(6))-{face[i],face[i-1]},2)) for i in range(4)]
        for s in itertools.product(*opts):
            pal=[{face[i-1],face[i],*s[i]} for i in range(4)]
            if any(face[i] in pal[i-1] and face[i-1] in pal[(i+1)%4] for i in range(4)):continue
            word=tuple(b for i in range(4) for b in (face[i],*s[i]))
            result.add(min(orbit(word)))
    return sorted(result)

def star_library(path):
    reps=enumerate_patches()
    oriented=0
    with path.open('w') as out:
        for i,rep in enumerate(reps):
            for word in sorted(orbit(rep)):
                colors=dict(zip(E,word))
                stars=[]
                for x,y in xy:
                    star=0
                    for d,(dx,dy) in enumerate(((1,0),(0,1),(-1,0),(0,-1))):
                        edge=tuple(sorted(((x,y),(x+dx,y+dy))))
                        star|=colors[edge]<<(3*d)
                    stars.append(star)
                print(i,*stars,file=out)
                oriented+=1
    return len(reps),oriented
