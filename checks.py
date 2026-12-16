"""Deterministic software checks only. No synthetic data enter the study."""
from study import *
from itertools import product
mask=np.ones((17,17),bool)
for b in [6,12,24]:
    fixed,order,near=geometry(mask,b)
    bits=np.array(list(product([False,True],repeat=b//2)))
    p=broad(order,b,len(bits),np.random.default_rng(3))
    a,k=redirect(p,bits,near)
    assert len(set(fixed))==b
    assert np.array_equal(k,np.minimum(2*bits.sum(1),(b//2+1)//2))
    assert (np.diff(np.sort(a,axis=1),axis=1)>0).all()
    for i,n in enumerate(k):
        assert np.array_equal(p[i,:b-n],a[i,:b-n])
        anchors=p[i,:b//2][bits[i]]
        for j in range(n):
            t=b-n+j
            assert a[i,t]==next(v for v in near[anchors[j%len(anchors)]] if v not in a[i,:t])
    x=np.array([[False]*mask.sum(),[True]*mask.sum()])
    s,_=replay(x,mask,b,1)
    assert (s[:,0]==0).all() and (s[:,1]==b).all()
    for f in [.01,.1,.5,.9]:
        g=np.arange(b+1)
        r=rule(g,f)
        assert np.isclose(r@g,f*g.sum()) and (np.diff(r)>=0).all()
print('All synthetic and calibration checks passed.')
