"""Read only the pinned legacy WM-811K file. Never import classes from the pickle."""
import pickle, hashlib, sys, json
from pathlib import Path
from collections import Counter
import numpy as np

DIGEST='1d04fccb3dd3176b276878b926b20fead7e077c5751e4d353ea9741a5e7b5c65'
blocks=[]
class Stub:
    def __init__(self,*args): pass
    def __setstate__(self,state): pass
class Type(Stub):
    def __init__(self,name,*args): self.name=name.decode()
class Array(Stub):
    def __setstate__(self,state):
        _,shape,dtype,fortran,data=state
        if shape==(2,811457):
            blocks.append(np.frombuffer(data,'<f8').reshape(shape,order='F' if fortran else 'C'))
        elif shape==(4,811457):
            blocks.append(data)
        elif dtype.name=='u1':
            self.x=np.frombuffer(data,'u1').reshape(shape,order='F' if fortran else 'C')
        else: self.x=data
class Reader(pickle.Unpickler):
    def find_class(self,m,n):
        if m.startswith('pandas.') or (m,n)==('__builtin__','slice'): return Stub
        return {('numpy.core.multiarray','scalar'):lambda d,x:x,('numpy.core.multiarray','_reconstruct'):Array,('numpy','ndarray'):Stub,('numpy','dtype'):Type}[(m,n)]
def unpack(path):
    with open(path,'rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=DIGEST: raise ValueError('Wrong raw file. Do not unpickle.')
        f.seek(0)
        Reader(f,encoding='bytes').load()
    return blocks

def string(a):
    x=getattr(a,'x',a)
    if isinstance(x,list): return string(x[0]) if x else ''
    return x.decode('utf-32-le') if x else ''

def main():
    (sizes,index),raw=unpack(sys.argv[1])
    n=len(sizes)
    lot=np.array([string(x) for x in raw[n:2*n]])
    lab=np.array([string(x) for x in raw[3*n:]])
    assert all(x.startswith('lot') and x[3:].isdigit() for x in set(lot))
    assert (index==index.astype(int)).all()
    masks=Counter()
    counts=Counter()
    owner={}
    cross=set()
    keys=[]
    ids=[]
    mismatches=0
    codes=np.zeros(3,dtype=np.int64)
    for i in range(n):
        a=raw[i].x
        assert a.ndim==2 and a.dtype==np.uint8
        c=np.bincount(a.ravel(),minlength=3)
        assert len(c)==3 and c[1]+c[2]>0
        codes+=c
        mismatches+=int(sizes[i]!=c[1]+c[2])
        shape=repr(a.shape).encode()
        mask=hashlib.sha256(shape+(a!=0).tobytes()).digest()
        key=hashlib.sha256(shape+a.tobytes()).digest()
        masks[mask]+=1
        counts[key]+=1
        if owner.setdefault(key,lot[i])!=lot[i]: cross.add(key)
        keys.append(key)
        ids.append(mask)
    second = sys.argv[2:] == ['--second']
    if sys.argv[2:] and not second:
        raise SystemExit('Usage: python audit.py LSWMD.pkl [--second]')
    # Rank by raw outline frequency only. Counter breaks ties by source order.
    skipped=[]
    for rank, (mode, frequency) in enumerate(masks.most_common(),1):
        if second and rank==1:
            continue
        selected=[i for i,k in enumerate(ids) if k==mode]
        seen=set()
        keep=[]
        for i in selected:
            key=keys[i]
            if key not in cross and key not in seen:
                keep.append(i)
                seen.add(key)
        if not second or (len(set(lot[keep]))>=60 and sizes[keep[0]]>=12):
            break
        skipped.append(dict(rank=rank,rows=frequency,mask_hash=mode.hex(),
            retained=len(keep),lots=len(set(lot[keep])),sites=int(sizes[selected[0]])))
    else:
        raise ValueError('No second outline with enough independent lots')
    mask=raw[keep[0]].x!=0
    data=np.stack([raw[i].x[mask]==2 for i in keep])
    assert np.all(sizes[keep]==mask.sum())
    def split(name):
        h=hashlib.sha256(('probe12-v1/'+name).encode()).digest()
        return [0,0,1,2][h[0]%4]
    sp=np.array([split(x) for x in lot[keep]])
    for j in range(3):
        assert not set(lot[keep][sp==j]) & set(lot[keep][sp!=j])
    info=dict(sha256=DIGEST,rows=n,lots=len(set(lot)),missing_lots=int((lot=='').sum()),
        repeated_lot_index=n-len(set(zip(lot,index))),cells_0_1_2=codes.tolist(),die_count_mismatch=mismatches,
        masks=len(masks),unique_maps=len(counts),repeat_groups=sum(v>1 for v in counts.values()),
        cross_lot_groups=len(cross),cross_lot_rows=sum(counts[k] for k in cross),
        shape=mask.shape,mask_hash=mode.hex(),sites=int(mask.sum()),modal_rows=len(selected),
        modal_cross_removed=sum(keys[i] in cross for i in selected),
        retained=len(keep),labels=dict(Counter(lab[keep])),partitions=[])
    for j in range(3):
        z=sp==j
        info['partitions'].append(dict(rows=int(z.sum()),lots=len(set(lot[keep][z]))))
    if second:
        info['outline_rank']=rank
        info['skipped']=skipped
        for name in ('rows','cross_removed'):
            info['selected_'+name]=info.pop('modal_'+name)
        Path('second_audit.json').write_text(json.dumps(info,indent=2))
        np.savez_compressed('second.npz',mask=mask,x=data,lot=lot[keep],row=keep,sp=sp)
        print(info)
        return
    print(info)
    Path('audit.json').write_text(json.dumps(info,indent=2))
    np.savez_compressed('grid.npz',mask=mask,x=data,lot=lot[keep],row=keep,sp=sp,label=lab[keep])
    # Sensitivity population: first occurrence of each exact map, independent of outcome.
    # Keep all such rows in a separate analysis, never pool fitted rules.
    first=list(dict.fromkeys(keys[i] for i in selected))
    reps={keys[i]:i for i in reversed(selected)}
    q=[reps[k] for k in first]
    np.savez_compressed('unique.npz',mask=mask,x=np.stack([raw[i].x[mask]==2 for i in q]),
                        lot=lot[q],row=q,sp=[split(x) for x in lot[q]],label=lab[q])

if __name__=='__main__': main()



