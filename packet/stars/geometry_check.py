"""Recover physical star labels and independently validate every generated square."""
from collections import Counter,defaultdict
from itertools import permutations
import numpy as np

def stars_apply():
    colors=np.array(list(permutations(range(6))),dtype='uint16')
    lookup=np.zeros((720,4096),dtype='uint16')
    ids=np.arange(4096)
    for d in range(4):
        c=(ids>>(3*d))&7
        ok=c<6
        lookup[:,ok]|=colors[:,c[ok]]<<(3*d)
    return lookup

def inspect_grids(grids):
    # Neighbor palettes at both ends of each unordered two-edge turn.
    # Work on the interior of the patch, wherever both endpoint stars exist.
    k=grids.shape[1]
    dx=(1,0,-1,0);dy=(0,1,0,-1)
    for start in range(0,len(grids),4096):
        s=grids[start:start+4096]
        c=[(s>>(3*d))&7 for d in range(4)]
        assert all((a<6).all() for a in c)
        for i in range(4):
            for j in range(i):assert (c[i]!=c[j]).all()
        assert np.array_equal(c[0][:,:,:-1],c[2][:,:,1:])
        assert np.array_equal(c[1][:,:-1],c[3][:,1:])
        palette=(1<<c[0])|(1<<c[1])|(1<<c[2])|(1<<c[3])
        for i in range(4):
            for j in range(i):
                x0=-min(0,dx[i],dx[j]);x1=k-max(0,dx[i],dx[j])
                y0=-min(0,dy[i],dy[j]);y1=k-max(0,dy[i],dy[j])
                pi=palette[:,y0+dy[i]:y1+dy[i],x0+dx[i]:x1+dx[i]]
                pj=palette[:,y0+dy[j]:y1+dy[j],x0+dx[j]:x1+dx[j]]
                a=c[i][:,y0:y1,x0:x1];b=c[j][:,y0:y1,x0:x1]
                assert not (((pi>>b)&(pj>>a)&1)!=0).any()

class Geometry:
    def __init__(self):
        self.apply=stars_apply()
        self.grids=None
        self.blocks=None

    def reconstruct(self,k,data,work):
        n=len(data)
        grids=np.empty((n,k,k),dtype='<u2')
        if k==3:
            h=np.fromfile(work/'patch.horizontal',dtype='<u2').reshape(-1,3,2)
            v=np.fromfile(work/'patch.vertical',dtype='<u2').reshape(-1,2,3)
        else:
            # Independent count of all joinable quadruples from the previous table.
            prev=self.blocks.tolist()
            right=defaultdict(list);top=defaultdict(list)
            fourth=Counter((row[0],row[2]) for row in prev)
            for row in prev:
                right[row[0]].append(row[3]);top[row[2]].append(row[1])
            expected=sum(fourth[cr,bt] for _,ar,_,at,*_ in prev for bt in right[ar] for cr in top[at])
            assert n==expected
            hp=np.fromfile(work/'patch.blocks.hpair',dtype='<i4').reshape(-1,2)
            vp=np.fromfile(work/'patch.blocks.vpair',dtype='<i4').reshape(-1,2)
            def combine(pairs,axis,g):
                first=self.grids[pairs[:,0]]
                second=self.apply[self.blocks[pairs[:,0],g,None,None],self.grids[pairs[:,1]]]
                if axis==1:
                    assert np.array_equal(first[:,1:],second[:,:-1])
                    return np.concatenate((first,second[:,-1:]),axis=1)
                assert np.array_equal(first[:,:,1:],second[:,:,:-1])
                return np.concatenate((first,second[:,:,-1:]),axis=2)
            h=combine(hp,1,6)
            v=combine(vp,2,5)
        for i in range(0,n,8192):
            rows=data[i:i+8192];s=grids[i:i+8192]
            left=h[rows[:,0]]
            right=self.apply[rows[:,5,None,None],h[rows[:,1]]]
            assert np.array_equal(left[:,:,1:],right[:,:,:-1])
            s[:,:,:-1]=left;s[:,:,-1]=right[:,:,-1]
            assert np.array_equal(s[:,:-1],v[rows[:,2]])
            assert np.array_equal(s[:,1:],self.apply[rows[:,6,None,None],v[rows[:,3]]])
        inspect_grids(grids)
        packed=grids.reshape(n,-1).view(np.dtype((np.void,2*k*k))).ravel()
        assert len(np.unique(packed))==n
        self.grids=grids
        return {'distinct_physical_patches':n,'all_wedges_and_sides_checked':True}

    def retain(self,ids,blocks):
        self.grids=self.grids[ids]
        self.blocks=blocks.copy()

def canonical_grid(grid):
    """Recode an actual square in the prescribed bottom-left two-by-two frame."""
    names={}
    for s in grid[:2,:2].flat:
        for d in range(4):
            c=(int(s)>>(3*d))&7
            names.setdefault(c,len(names))
    assert len(names)>=5
    for c in range(6):names.setdefault(c,len(names))
    out=np.zeros_like(grid)
    for d in range(4):
        out|=np.take(np.array([names[c] for c in range(6)],dtype='<u2'),(grid>>(3*d))&7)<<(3*d)
    return out

def check_control_strip(width,height,colors,geometry,belts):
    """Follow this particular small torus into the final retained record IDs."""
    stars=np.empty((height,width),dtype='<u2')
    def edge(x,y,d):return colors[2*(width*(y%height)+(x%width))+d]
    for y in range(height):
        for x in range(width):
            dirs=(edge(x,y,0),edge(x,y,1),edge(x-1,y,0),edge(x,y-1,1))
            stars[y,x]=sum(c<<(3*d) for d,c in enumerate(dirs))
    keys={g.tobytes():i for i,g in enumerate(geometry.grids)}
    k=geometry.grids.shape[1]
    words=set(belts)
    for y in range(height):
        ids=[]
        for x in range(width):
            grid=stars[np.ix_((y+np.arange(k))%height,(x+np.arange(k))%width)]
            ids.append(keys[canonical_grid(grid).tobytes()])
        assert min(tuple(ids[i:]+ids[:i]) for i in range(width)) in words

def check_physical_belts(width,geometry,belts,nodes,arcs):
    from audit import grid_edges,audit
    group=list(permutations(range(6)));names={g:i for i,g in enumerate(group)}
    G=geometry.grids;k=G.shape[1];sides={}
    physical_arcs=set()
    for belt in belts:
        grid=np.full((k,width),65535,dtype='<u2')
        frame=group[0]
        for x,j in enumerate(belt):
            patch=geometry.apply[names[frame],G[j]]
            for t in range(k):
                u=(x+t)%width
                assert ((grid[:,u]==65535)|(grid[:,u]==patch[:,t])).all()
                grid[:,u]=patch[:,t]
            gx=group[geometry.blocks[j,5]]
            frame=tuple(frame[v] for v in gx)
        assert frame==group[0]
        edges=grid_edges(width,k,False);colors=[]
        for y in range(k):
            for s in grid[y]:
                colors.append(int(s)&7)
                if y+1<k:colors.append((int(s)>>3)&7)
        for x in range(width):
            edges.extend([((x,0),(x,-1)),((x,k-1),(x,k))])
            colors.extend([(int(grid[0,x])>>9)&7,(int(grid[-1,x])>>3)&7])
        assert audit(edges,colors,6)=='valid'
        boundaries=[]
        for band,d in ((grid[:-1],2),(grid[1:],3)):
            word=[int(geometry.blocks[t,d]) for t in belt]
            label=min(tuple(word[j:]+word[:j]) for j in range(width))
            physical=min(canonical_grid(np.roll(band,-j,axis=1)).tobytes() for j in range(width))
            assert sides.setdefault(label,physical)==physical
            boundaries.append(physical)
        physical_arcs.add(tuple(boundaries))
    assert set(sides)==set(nodes) and len(set(sides.values()))==len(sides)
    reverse={sides[word]:i for i,word in enumerate(nodes)}
    assert {(reverse[a],reverse[b]) for a,b in physical_arcs}==set(arcs)
    return len(sides)
