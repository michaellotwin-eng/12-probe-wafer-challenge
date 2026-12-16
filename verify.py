"""Independent map, lot and trace checks plus a comparison with archived rates."""
from pathlib import Path
import csv,hashlib
import numpy as np
for name in ['grid','unique']:
    data=np.load(name+'.npz',allow_pickle=False)
    x,lot,sp,mask=[data[k] for k in ['x','lot','sp','mask']]
    assert np.unique(np.packbits(x,axis=1),axis=0).shape[0]==len(x)
    assert sum(len(set(lot[sp==j])) for j in range(3))==len(set(lot))
    assert x.shape[1]==mask.sum()==710
    digest=hashlib.sha256()
    for r,l,s,xx in zip(data['row'],lot,sp,x):
        digest.update(f'{r}/{l}/{s}/'.encode()+xx.tobytes())
    print(name,len(x),digest.hexdigest())
g=np.load('grid.npz')
root=Path('results/grid12')
for key,expected in [('helps',[2,4]),('hurts',[4,2])]:
    q=np.load(root/(key+'.npz'))
    idx,=np.flatnonzero(g['row']==q['row'])
    assert g['sp'][idx]==2 and g['lot'][idx]==q['lot']
    assert (q['x']==g['x'][idx]).all() and q['x'].sum()>=142
    p,a=q['paths']
    assert np.array_equal(p[:9],a[:9])
    assert np.array_equal(q['x'][q['paths']].sum(1),expected)
    for item in csv.DictReader((root/'examples.csv').open()):
        if item['case']!=key: continue
        path=a if item['policy']=='Adaptive' else p
        i=path[int(item['step'])-1]
        assert tuple(np.argwhere(q['mask'])[i])==(int(item['grid_row']),int(item['grid_col']))
        assert q['x'][i]==int(item['fail'])
for name in ['rates','paired','curve','groups','support','stage','examples','rotations']:
    for f in Path('results').glob('*/'+name+'.csv'):
        old=Path('reference')/f.relative_to('results')
        if not old.exists(): continue
        def rows(file):
            with file.open() as handle: return list(csv.reader(handle))
        a,b=rows(f),rows(old)
        assert len(a)==len(b)
        for r,s in zip(a,b):
            assert len(r)==len(s)
            for i,j in zip(r,s):
                if i!=j: assert np.isclose(float(i),float(j),rtol=0,atol=1e-10),f
print('Replay and table checks passed.')
