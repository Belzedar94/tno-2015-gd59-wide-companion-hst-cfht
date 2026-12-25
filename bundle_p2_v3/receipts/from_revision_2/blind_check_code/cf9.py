# 2023, second route: no blanket reference subtraction (reference subtracted only under significant static sources)
import sys; sys.path.insert(0,'code'); from maps import *
import warnings; warnings.filterwarnings('ignore')
np.set_printoptions(linewidth=220,suppress=True)
c0=np.load('out/c23.npz'); A=c0['A']; q=np.load('out/d23.npz'); D,V,cen,fl,efl,fw,tn,J,mjd=[q[k] for k in ['D','V','cen','fl','efl','fw','tn','J','mjd']]; n=27; g=np.arange(-30,30.01,.1); sg=c0['sg']
yy,xx=np.mgrid[:A.shape[1],:A.shape[2]]; t=(mjd-mjd.mean())*24; tr=np.c_[.643-.046*t,-.425-.007*t]; c=tn+tr@J.T; T=4165.
M_=A[:22].copy()
for i in range(22): M_[i][np.hypot(xx-c[i,0],yy-c[i,1])<14]=np.nan
ref=np.nanmedian(M_,0); rs=nd.gaussian_filter(np.nan_to_num(ref),1.7); s_rs=mad(rs); mask=nd.binary_dilation(rs>3.0*s_rs,iterations=3); print('masked fraction %.3f'%mask.mean())
F=[];S=[]
for i in range(n):
    M=A[i]-D[i]                      # kernel matched static model (NaN where very bright)
    d=np.where(mask,D[i],A[i]); d=d-np.nanmedian(d[~mask]); v=np.where(mask,V[i],mad(d[~mask])**2)
    d=d-T*moffat(xx-c[i,0],yy-c[i,1],fw[i]); f,s=fluxmap(d,v,fw[i]); f,s=grid(f,s,c[i],J,g); F.append(f/T); S.append(s/T)
F=np.array(F); S=np.array(S); E,N=np.meshgrid(g,g); R=np.hypot(E,N)
for i in range(n): b=np.isfinite(F[i])&(R>6); S[i]*=mad((F[i]/S[i])[b])
np.savez('out/map23b.npz',FF=F,SS=S,g=g,mjd=mjd)
def rep(nm,idx,k=8,th=3.):
    med,e,nk=combine(F[idx],S[idx]); sn=med/e; b=(R>6)&np.isfinite(sn)&(nk>.6*len(idx)); sc=mad(sn[b]); sn=sn/sc; sn[nk<.6*len(idx)]=np.nan; print('==',nm,'scale %.2f'%sc,'sigma ratio %.3f'%(np.nanmedian(e[R<5])*sc))
    for a,b in peaks(sn,g,th=th)[:k]: print(' E %5.1f N %5.1f r %.2f S/N %.2f ratio %.3f nk %d'%(g[b],g[a],R[a,b],sn[a,b],med[a,b],nk[a,b]),'frames',np.round(F[idx][:,a,b]/S[idx][:,a,b],1) if len(idx)>20 else '')
    o=far(sn,g); mx=np.nanmax(np.where((R>1.2)&(R<5),sn,np.nan)); print('  empty annuli %d median %.2f 95%% %.2f max %.2f | zone max %.2f FAP %d/%d'%(len(o),*np.percentile(o,[50,95]),o.max(),mx,(o>=mx).sum(),len(o)))
    return sn
sn=rep('all 27',np.arange(27)); rep('group1',np.arange(11),5); rep('group2',np.arange(11,22),5); rep('group3',np.arange(22,27),3); rep('even',np.arange(0,27,2),4); rep('odd',np.arange(1,27,2),4); rep('no frame 19',np.array([k for k in range(27) if k!=19]),4)
np.savez('out/sn23b.npz',sn=sn,g=g)
# same radius, other angles
r0=1.9; pa=np.radians(np.arange(0,360,20)); print('ring r=1.9 S/N vs PA', [(int(np.degrees(p)),round(float(nd.map_coordinates(np.nan_to_num(sn),[[ (r0*np.cos(p)+30)/.1],[(r0*np.sin(p)+30)/.1]],order=1)[0]),1)) for p in pa])
