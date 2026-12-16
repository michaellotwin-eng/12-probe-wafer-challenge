"""Site scheduling. No outcome matrix, labels, row IDs or lot IDs here."""
import numpy as np

def geometry(mask,b):
    xy=np.argwhere(mask)[:,::-1]
    z=(xy-xy.mean(0))/(np.ptp(xy,axis=0)/2)
    angle=np.arctan2(z[:,1],z[:,0])
    sites=[np.argmin((z*z).sum(1))]
    for n,r,phase in [(b//2-1,.52,0),(b//2,.90,.5)]:
        for t in (np.arange(n)+phase)*2*np.pi/n:
            dist=((z-r*np.array([np.cos(t),np.sin(t)]))**2).sum(1)
            dist[sites]=np.inf
            sites.append(np.argmin(dist))
    # Split by angle into equal population sectors. Randomize the starting spoke.
    order=np.argsort(angle,kind='stable')
    neighbors=np.array([np.argsort(((xy-p)**2).sum(1),kind='stable')[:b+1] for p in xy])
    return np.array(sites),order,neighbors

def broad(order,b,n,rng):
    h=b//2
    edges=np.arange(b+1)*len(order)//b
    sector=np.r_[0:b:2,1:b:2]
    ix=rng.integers(edges[:-1],edges[1:],size=(n,b))
    return order[(ix[:,sector]+rng.integers(len(order),size=(n,1)))%len(order)]

def redirect(plan,first,neighbors):
    """Keep the first broad sites in stage 2, redirect its tail to failures."""
    n,b=plan.shape
    h=b//2
    assert first.shape==(n,h)
    hits=first.sum(1)
    k=np.minimum(2*hits,(h+1)//2)
    anchors=np.argsort(~first,axis=1,kind='stable')
    new=plan.copy()
    for j in range((h+1)//2):
        rows=np.flatnonzero(k>j)
        anchor=plan[rows,anchors[rows,j%hits[rows]]]
        where=b-k[rows]+j
        # No earlier probes can be visited twice. Future sites are still eligible.
        pending=np.arange(len(rows))
        for rank in range(1,b+1):
            if not len(pending): break
            rr=rows[pending]
            cc=where[pending]
            candidate=neighbors[anchor[pending],rank]
            used=((new[rr]==candidate[:,None]) & (np.arange(b)<cc[:,None])).any(1)
            new[rr[~used],cc[~used]]=candidate[~used]
            pending=pending[used]
        assert not len(pending)
    return new,k
