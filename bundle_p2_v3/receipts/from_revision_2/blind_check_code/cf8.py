import sys; sys.path.insert(0,'code'); from maps import *
import warnings; warnings.filterwarnings('ignore')
q=np.load('out/d23.npz'); D,V,cen,fl,efl,fw,tn,J,mjd=[q[k] for k in ['D','V','cen','fl','efl','fw','tn','J','mjd']]; n=len(D); g=np.arange(-30,30.01,.1)
off=np.linalg.solve(J,(cen-tn).T).T; t=(mjd-mjd.mean())*24; err=(fw*.187/2.355)*efl/fl*1.1; X=np.c_[np.ones(n),t]; tr=np.zeros((n,2))
for k in (0,1):
    u=np.ones(n,bool)
    for _ in range(3): co=np.linalg.lstsq(X[u]/err[u,None],off[u,k]/err[u],rcond=None)[0]; r=(off[:,k]-X@co)/err; u=np.abs(r)<3.5
    C=np.linalg.inv((X[u]/err[u,None]).T@(X[u]/err[u,None])); print('track EN'[0:5],'EN'[k],'mean %.3f+-%.3f drift %.3f+-%.3f "/h chi2 %.1f/%d'%(co[0],C[0,0]**.5,co[1],C[1,1]**.5,(r[u]**2).sum(),u.sum()-2)); tr[:,k]=X@co
c=tn+tr@J.T; w=1/efl**2; T=(fl*w).sum()/w.sum(); print('TNO flux %.0f chi2 const %.1f/%d'%(T,(((fl-T)/efl)**2).sum(),n-1),'group means',[round((fl[a]*w[a]).sum()/w[a].sum()) for a in (slice(0,11),slice(11,22),slice(22,27))])
yy,xx=np.mgrid[:D.shape[1],:D.shape[2]]; F=[];S=[]
for i in range(n):
    d=D[i]-T*moffat(xx-c[i,0],yy-c[i,1],fw[i]); f,s=fluxmap(d,V[i],fw[i]); f,s=grid(f,s,c[i],J,g); F.append(f/T); S.append(s/T)
F=np.array(F); S=np.array(S); E,N=np.meshgrid(g,g); R=np.hypot(E,N)
for i in range(n): b=np.isfinite(F[i])&(R>6); k=mad((F[i]/S[i])[b]); S[i]*=k; print(round(k,2),end=' ')
print()
np.savez('out/map23.npz',FF=F,SS=S,g=g,mjd=mjd)
def rep(nm,idx,k=8,th=3.):
    med,e,nk=combine(F[idx],S[idx]); sn=med/e; b=(R>6)&np.isfinite(sn)&(nk>.6*len(idx)); sc=mad(sn[b]); sn=sn/sc; sn[nk<.6*len(idx)]=np.nan; print('==',nm,'scale %.2f'%sc,'sigma ratio %.3f'%(np.nanmedian(e[R<5])*sc))
    for a,b in peaks(sn,g,th=th)[:k]: print(' E %5.1f N %5.1f r %.2f S/N %.2f ratio %.3f nk %d'%(g[b],g[a],R[a,b],sn[a,b],med[a,b],nk[a,b]),'frames',np.round(F[idx][:,a,b]/S[idx][:,a,b],1) if len(idx)>20 else '')
    o=far(sn,g); mx=np.nanmax(np.where((R>1.2)&(R<5),sn,np.nan)); print('  empty annuli %d median %.2f 95%% %.2f max %.2f | zone max %.2f FAP %d/%d'%(len(o),*np.percentile(o,[50,95]),o.max(),mx,(o>=mx).sum(),len(o))); return sn
np.set_printoptions(linewidth=220)
sn=rep('all 27',np.arange(27)); rep('group1',np.arange(11),5); rep('group2',np.arange(11,22),5); rep('g1 odd+even',np.arange(0,27,2),4); rep('odd',np.arange(1,27,2),4)
np.savez('out/sn23.npz',sn=sn,g=g)
