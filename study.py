"""Replay and inference. Run from the project directory after audit.py."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import json,csv
import numpy as np
from policies import geometry,broad,redirect

R=16
NBOOT=2000
POL=['Rings','Balanced','Adaptive']
TARGET=.10
THRESH=[10,5,20]

def replay(x,mask,b,seed,save=False):
    fixed,order,near=geometry(mask,b)
    rng=np.random.default_rng(seed)
    scores=[]
    traces=[]
    h=b//2
    for start in range(0,len(x),512):
        w=x[start:start+512]
        i=np.arange(len(w)).repeat(R)
        p=broad(order,b,len(i),rng)
        # Only stage-one reads are made before stage two is scheduled.
        first=w[i[:,None],p[:,:h]]
        a,k=redirect(p,first,near)
        assert (a[:,:h]==p[:,:h]).all() and (a[k==0]==p[k==0]).all()
        batch=[]
        for plan in (np.broadcast_to(fixed,p.shape),p,a):
            assert (np.diff(np.sort(plan,axis=1),axis=1)>0).all()
            batch.append(w[i[:,None],plan].sum(1).reshape(-1,R))
        scores.append(np.array(batch,dtype=np.uint8))
        if save: traces.append((p.astype('int16'),a.astype('int16'),k))
    return np.concatenate(scores,axis=1),[np.concatenate(t) for t in zip(*traces)]

def hist(s,lot,y,b):
    _,idx=np.unique(lot,return_inverse=True)
    bins=(idx*2+y)*(b+1)
    return np.stack([np.bincount((bins[:,None]+v).ravel(),
        minlength=2*(b+1)*(idx.max()+1)).reshape(-1,2,b+1) for v in s],axis=1)/R

def rule(g,rate=TARGET):
    # g has axes [..., score]. Expected escalation probability per count.
    above=g.sum(-1,keepdims=True)-g.cumsum(-1)
    left=rate*g.sum(-1,keepdims=True)-above
    return np.clip(np.divide(left,g,out=(left>0).astype(float),where=g>0),0,1)

def metrics(t,r):
    good,bad=t[...,0,:],t[...,1,:]
    return np.stack([(good*r).sum(-1)/good.sum(-1),
                     (bad*(1-r)).sum(-1)/bad.sum(-1)],axis=-1)

def boot(h,r):
    rng=np.random.default_rng(719)
    m=len(h)
    lock,match=[],[]
    for _ in range(NBOOT//100):
        weights=rng.multinomial(m,np.ones(m)/m,size=100)
        t=(weights@h.reshape(m,-1)).reshape(100,*h.shape[1:])
        lock.append(metrics(t,r))
        match.append(metrics(t,rule(t[:,:,0,:])))
    return np.concatenate(lock),np.concatenate(match)

def groups(x,mask):
    # Evaluator-only geometric summaries, independent of supplied annotations.
    xy=np.argwhere(mask)
    z=(xy-xy.mean(0))/(np.ptp(xy,axis=0)/2)
    n=x.sum(1)
    edge=x[:,np.linalg.norm(z,axis=1)>=.85].sum(1)>=.6*n
    near=((z[:,None]-z)**2).sum(2)<=.35**2
    peak=(x.astype('f')@near.astype('f')).max(1)/np.maximum(n,1)
    # Orthogonal failed pairs vs random placement conditional on count
    i,j=np.where(np.triu((abs(xy[:,None]-xy).sum(2)==1),1))
    pairs=(x[:,i]&x[:,j]).sum(1)
    expected=len(i)*n*(n-1)/(len(xy)*(len(xy)-1))
    return {'compact':(peak>=.45)&~edge,'edge':edge,'diffuse':(peak<.45)&~edge&(pairs<=1.25*expected)}

def counts(y,lot):
    return [int(y.sum()),len(set(lot[y])),int((~y).sum()),len(set(lot[~y]))]

def table(out,name,rows):
    if rows:
        with (out/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0])
            w.writeheader()
            w.writerows(rows)

def analyze(source,b):
    g=np.load(source+'.npz',allow_pickle=False)
    mask=g['mask']
    out=Path('results')/(source+str(b))
    out.mkdir(parents=True,exist_ok=True)
    def subset(split):
        i=g['sp']==split
        return g['x'][i],g['lot'][i],g['row'][i]
    val,vl,_=subset(1)
    vs,_=replay(val,mask,b,9100+b)
    frozen={}
    for t in THRESH:
        y=100*val.sum(1)>=t*val.shape[1]
        support=counts(y,vl)
        if min(support)<30:
            frozen[t]=dict(validation=support)
            continue
        v=hist(vs,vl,y,b).sum(0)
        r=rule(v[:,0])
        m=metrics(v,r)
        assert np.allclose(m[:,0],TARGET)
        frozen[t]=dict(validation=support,probs=r.tolist(),valid_miss=m[:,1].tolist(),
                       comparator=int(m[:2,1].argmin()))
    (out/'freeze.json').write_text(json.dumps(frozen,indent=2))
    test,lot,row=subset(2)
    trace=b==12 and source=='grid'
    scores,paths=replay(test,mask,b,9200+b,trace)
    rows,curves,deltas,sub,checks=[],[],[],[],[]
    for t,config in frozen.items():
        y=100*test.sum(1)>=t*test.shape[1]
        support=counts(y,lot)
        checks.append(dict(threshold=t,bad=support[0],bad_lots=support[1],good=support[2],good_lots=support[3]))
        if min(support)<30 or 'probs' not in config: continue
        r=np.array(config['probs'])
        h=hist(scores,lot,y,b)
        total=h.sum(0)
        locked=metrics(total,r)
        exact=metrics(total,rule(total[:,0]))
        samples=boot(h,r)
        for j,name in enumerate(POL):
            rows.append(dict(threshold=t,policy=name,scan=locked[j,0],miss=locked[j,1],
                             matched_miss=exact[j,1],expected_misses=locked[j,1]*support[0],
                             expected_extra_scans=locked[j,0]*support[2]))
        for mode,m,z in zip(['locked','matched'],[locked,exact],samples):
            for j in [0,1]:
                for col,label in enumerate(['scan','miss']):
                    lo,hi=np.quantile(z[:,2,col]-z[:,j,col],[.025,.975])
                    deltas.append(dict(threshold=t,mode=mode,baseline=POL[j],metric=label,
                                       delta=m[2,col]-m[j,col],lo=lo,hi=hi))
        for c in range(b+1,-1,-1):
            points=metrics(total,(np.arange(b+1)>=c).astype(float))
            for j,name in enumerate(POL):
                curves.append(dict(threshold=t,policy=name,minimum_hits=c,scan=points[j,0],miss=points[j,1]))
        if trace and t==10:
            for name,z in groups(test,mask).items():
                ix=z&y
                n,l=counts(ix,lot)[:2]
                vals=[(1-r[j,scores[j,ix]]).mean() for j in range(3)] if n>=30 and l>=10 else [None]*3
                sub.append(dict(group=name,bad=n,lots=l,**dict(zip(POL,vals))))
            p,a,k=paths
            probs=np.stack([r[j,scores[j]] for j in range(3)])
            diff=probs[2]-probs[1]
            print('disagreements',np.maximum(diff[y],0).sum()/R,np.maximum(-diff[y],0).sum()/R)
            # Separate probe contribution and decision changes by stage-one history.
            bins=[]
            hits=test[np.arange(len(test)).repeat(R)[:,None],p[:,:6]].sum(1)
            for lo,hi in [(0,0),(1,1),(2,6)]:
                ix=((hits>=lo)&(hits<=hi)).reshape(-1,R)&y[:,None]
                bins.append(dict(hits=f'{lo}-{hi}',share=ix.sum()/R/y.sum(),
                   saved=np.maximum(diff[ix],0).sum()/R,lost=np.maximum(-diff[ix],0).sum()/R))
            table(out,'stage.csv',bins)
    for name,records in [('rates',rows),('curve',curves),('paired',deltas),('groups',sub),('support',checks)]:
        table(out,name+'.csv',records)
    print(source,b,checks,rows[:3],flush=True)
    return len(rows)>=3

if __name__=='__main__':
    if analyze('grid',12):
        for b in [6,24]: analyze('grid',b)
        analyze('unique',12)

