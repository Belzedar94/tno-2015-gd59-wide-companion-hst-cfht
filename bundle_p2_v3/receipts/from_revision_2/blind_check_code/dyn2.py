import sys; sys.path.insert(0,'code'); import json; import dyn; from dyn import *
ep=json.load(open('out/epochs.json')); rng=np.random.default_rng(5)
for nm in ['3 epochs','2016 split','2016 split + DECam 2018']:
    E=ep[nm]; t,y,s=dat(E); G=prep(E); t0=59001.57; g0=helio(t0)-earth(t0); eE,eN,r=basis_(g0); D=np.linalg.norm(g0); dt=(t-t0)/365.25
    mod=lambda p: proj(G,(np.outer(p[0]+p[2]*dt,eE)+np.outer(p[1]+p[3]*dt,eN))*D/206265+np.outer((p[4]+p[5]*dt)*1e-3,r))
    # model is linear for small offsets: solve by Gauss-Newton from several starts
    best=[]
    for k in range(25):
        p0=np.r_[rng.normal(0,2,4),rng.normal(0,30,2)] if k else np.zeros(6)
        q=least_squares(lambda p:(mod(p)-y)/s,p0,x_scale=[1,1,1,1,10,10],xtol=1e-14,ftol=1e-14,gtol=1e-14,max_nfev=300); best.append((2*q.cost,q.x))
    best.sort(key=lambda b:b[0]); C=[round(b[0],1) for b in best]; print(nm,'straight+parallax chi2 best/worst start',C[0],C[-1],'dof',len(y)-6,'p',np.round(best[0][1],3)); print('   residual/sigma',np.round((mod(best[0][1])-y)/s,1))
    if nm=='3 epochs':
        # what that exact unbound solution predicts inside 2016
        G2=prep([(q,0,0,0,0) for q in (57428.2,57484.8,57544.5)]); d2=(np.array([57428.2,57484.8,57544.5])-t0)/365.25; p=best[0][1]
        print('   exact 3-epoch unbound path predicts 2016 sub-epochs',np.round(proj(G2,(np.outer(p[0]+p[2]*d2,eE)+np.outer(p[1]+p[3]*d2,eN))*D/206265+np.outer((p[4]+p[5]*d2)*1e-3,r)),2),'rel speed "/yr',np.round(np.hypot(p[2],p[3]),2))
E=ep['2016 split + DECam 2018']
for M in [2e17,3e17,4e17,5e17,7e17,1e18,2e18]:
    x,d,p=orbit(E,M,ntry=24,seed=7); print('bound M %.0e chi2 %.1f/6'%(M,x),{k:round(v,2) for k,v in d.items()})
r=np.array([[.161,.027],[.193,.027],[.155,.026],[.135,.026],[.204,.045]]); w=1/r[:,1]**2; mu=(r[:,0]*w).sum()/w.sum(); print('flux ratio mean %.3f+-%.3f chi2 %.2f/4'%(mu,w.sum()**-.5,(((r[:,0]-mu)/r[:,1])**2).sum()))
