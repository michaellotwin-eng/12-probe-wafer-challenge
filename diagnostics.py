"""Exploratory checks, no choice of comparator or threshold here."""
from study import *
g=np.load('grid.npz')
out=Path('results/grid12')
mask=g['mask']
test=g['sp']==2
val=g['sp']==1
x=g['x'][test]
f=x.sum(1)
s,plans=replay(x,mask,12,9212,True)
p,a,k=plans
r=np.array(json.loads((out/'freeze.json').read_text())['20']['probs'])
prob=np.stack([r[j,s[j]] for j in range(3)])
gap=prob[2]-prob[1]
rows=[]
for sign,key in [(1,'helps'),(-1,'hurts')]:
    # First decision reversal with no tie, on a bad wafer.
    ix=np.argwhere((f[:,None]>=142)&(gap*sign==1))
    print(key,len(ix))
    if not len(ix): continue
    i,u=ix[0]
    q=i*R+u
    paths=np.stack([p[q],a[q]])
    print(g['row'][test][i],g['lot'][test][i],u,f[i],s[:,i,u],k[q])
    np.savez(out/(key+'.npz'),mask=mask,x=x[i],paths=paths,k=k[q],
             scores=s[1:,i,u],prob=prob[1:,i,u],row=g['row'][test][i],draw=u,lot=g['lot'][test][i])
    for j,path in enumerate(paths):
        for step,id_ in enumerate(path,1):
            y0,x0=np.argwhere(mask)[id_]
            rows.append(dict(case=key,source_row=g['row'][test][i],lot=g['lot'][test][i],draw=u,
                        policy=POL[j+1],step=step,grid_row=y0,grid_col=x0,fail=int(x[i,id_]),
                        local=int(j==1 and step>12-k[q])))
table(out,'examples.csv',rows)
# Rotate both rings together without looking for an optimal angle.
xy=np.argwhere(mask)[:,::-1]
z=(xy-xy.mean(0))/(np.ptp(xy,axis=0)/2)
rot=[]
v=g['x'][val]
for deg in range(0,360,5):
    sites=[np.argmin((z*z).sum(1))]
    for n,radius,phase in [(5,.52,0),(6,.90,.5)]:
        for t in (np.arange(n)+phase)*2*np.pi/n+np.deg2rad(deg):
            sites.append(np.argmin(((z-radius*np.array([np.cos(t),np.sin(t)]))**2).sum(1)))
    assert len(set(sites))==12
    if deg==0: assert np.array_equal(sites,geometry(mask,12)[0])
    rr=rule(np.bincount(v[v.sum(1)<71][:,sites].sum(1),minlength=13))
    pr=rr[x[:,sites].sum(1)]
    rot.append(dict(deg=deg,scan=pr[f<71].mean(),miss=1-pr[f>=71].mean()))
table(out,'rotations.csv',rot)
print('ranges',np.percentile([[i['scan'],i['miss']] for i in rot],[0,50,100],axis=0))
print('sites',xy[sites],x[f>=71][:,geometry(mask,12)[0]].mean(0),x[f>=71].mean())
print('support near boundary',[(a,b,((f>=a)&(f<b)).sum()) for a,b in [(0,8),(8,36),(36,71),(71,107),(107,142)]])
print('test labels',np.unique(g['label'][test],return_counts=True))
# Center ablation: marginalize over one uniformly chosen substitute outside the fixed pattern.
sites=geometry(mask,12)[0]
def ablate(x):
    base=x[:,sites[1:]].sum(1)
    chance=(x.sum(1)-x[:,sites].sum(1))/(x.shape[1]-12)
    return np.stack([np.bincount(base,weights=1-chance,minlength=13),
                     np.bincount(base+1,weights=chance,minlength=13)]).sum(0)
r0=rule(ablate(v[v.sum(1)<71]))
control=metrics(np.stack([ablate(x[f<71]),ablate(x[f>=71])]),r0)
print('substitution',control)
(out/'center.json').write_text(json.dumps(dict(scan=control[0],miss=control[1],
    center_fail_bad=x[f>=71,sites[0]].mean(),center_fail_good=x[f<71,sites[0]].mean(),
    all_sites_bad=x[f>=71].mean()),indent=2))

