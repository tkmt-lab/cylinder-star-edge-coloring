"""A periodic coloring survives every strip and overlap test in this ladder."""
import hashlib
from pathlib import Path
import subprocess
import numpy as np
from pruning_check import check_component_order,check_exact_return

def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def component_ids(forward,reverse):
    """Kosaraju's two passes, with explicit stacks for the unbounded graph size."""
    n=len(forward)
    seen=bytearray(n)
    order=[]
    for root in range(n):
        if seen[root]:continue
        seen[root]=1
        stack=[(root,iter(forward[root]))]
        while stack:
            u,arcs=stack[-1]
            v=next(arcs,None)
            if v is None:
                order.append(u)
                stack.pop()
            elif not seen[v]:
                seen[v]=1
                stack.append((v,iter(forward[v])))
    ids=[-1]*n
    for root in reversed(order):
        if ids[root]>=0:continue
        ids[root]=root
        stack=[root]
        while stack:
            u=stack.pop()
            for v in reverse[u]:
                if ids[v]<0:
                    ids[v]=root
                    stack.append(v)
    return ids

def sides(data,j):
    pairs=data[:,j:j+2]
    _,inv=np.unique(pairs,return_inverse=True)
    a,b=inv.reshape(-1,2).T
    n=int(inv.max())+1
    return n,a,b

def scc(data):
    while len(data):
        live=np.ones(len(data),dtype=bool)
        for j in (0,2):
            n,a,b=sides(data,j)
            forward=[[] for _ in range(n)]
            reverse=[[] for _ in range(n)]
            for u,v in zip(a.tolist(),b.tolist()):
                forward[u].append(v)
                reverse[v].append(u)
            ids=np.array(component_ids(forward,reverse))
            check_component_order(a,b,ids)
            live&=ids[a]==ids[b]
            del forward,reverse
        if live.all():break
        data=data[live]
    return data

def horizontal(data,width):
    # Bit u in reach[v] means a walk of the current exact length from u to v.
    if not len(data):return data
    n,a,b=sides(data,0)
    incoming=[set() for _ in range(n)]
    for u,v in zip(a.tolist(),b.tolist()):incoming[v].add(u)
    bits=[1<<u for u in range(n)]
    reach=bits
    for _ in range(width-1):
        nxt=[]
        for parents in incoming:
            mask=0
            for u in parents:mask|=reach[u]
            nxt.append(mask)
        reach=nxt
    keep=[bool(reach[u]&bits[v]) for u,v in zip(a.tolist(),b.tolist())]
    mask=np.array(keep,dtype=bool)
    check_exact_return(a,b,n,width-1,mask)
    return data[mask]

def ladder(work,width,last=5,observe=None):
    prefix=work/'patch'
    raw=work/'patch.blocks'
    cut=work/'patch.cut'
    subprocess.run([work/'squares',work/'tiles',prefix],check=True)
    stages=[]
    for k in range(3,last+1):
        data=np.fromfile(raw,dtype='<i4').reshape(-1,7)
        stage={'size':k,'generated':len(data),'raw_sha256':digest(raw),'passes':[]}
        if observe:
            stage['geometry']=observe.reconstruct(k,data,work)
            data=np.column_stack((data,np.arange(len(data),dtype='<i4')))
        raw.unlink()
        while len(data):
            old=len(data)
            data=scc(data)
            after_scc=len(data)
            data=horizontal(data,width)
            stage['passes'].append([after_scc,len(data)])
            if len(data)==old:break
        if observe:
            observe.retain(data[:,7],data[:,:7])
            data=np.ascontiguousarray(data[:,:7])
        data.tofile(cut)
        stage.update(kept=len(data),cut_sha256=digest(cut))
        stages.append(stage)
        if not len(data) or k==last:break
        subprocess.run([work/'join',cut,raw,'4000000'],check=True)
    return stages,cut
