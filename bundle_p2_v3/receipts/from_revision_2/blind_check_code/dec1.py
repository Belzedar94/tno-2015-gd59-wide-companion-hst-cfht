# DECam 2018: two nights, static sky for one night from the other
import sys; sys.path.insert(0,'code'); from maps import *
import warnings; warnings.filterwarnings('ignore'); from scipy.spatial import cKDTree
z=np.load('data/decam2018.npz'); m=json.loads(str(z['meta'])); n=len(m); i0=5
J0=np.array(m[i0]['J']); xy0=np.array(m[i0]['xy']); c=np.cos(np.radians(-9.4)); off=np.array([[(e['ra']-m[i0]['ra'])*c*3600,(e['dec']-m[i0]['dec'])*3600] for e in m])
s0=bgsub(clean(z['im%02d'%i0])); P0,sn0=find(s0,mad(s0),fw=3.7,th=20); F0=[fitstar(s0,*p,mad(s0),3.85,fwg=3.7) for p in P0]; F0=np.array([f[0] if f else [np.nan]*5 for f in F0]); F0=F0[np.isfinite(F0[:,0])&(F0[:,3]>2.5)&(F0[:,3]<8)&(F0[:,0]<4e5)]
H,W=s0.shape; H2,W2=H+0,W+0; gy,gx=np.mgrid[0:H2,0:W2]; A=[];fw=[];sg=[];tn=[]
for i,e in enumerate(m):
    s=bgsub(clean(z['im%02d'%i])); sig=mad(s); J=np.array(e['J']); xy=np.array(e['xy']); pr=((F0[:,1:3]-xy0)@np.linalg.inv(J0).T-off[i])@J.T+xy
    P,sn=find(s,sig,fw=4,th=10); t=cKDTree(P); dd=np.array([P[l]-pr[k] for k in range(len(pr)) for l in t.query_ball_point(pr[k],8)]); cnt=[(np.hypot(*(dd-v).T)<1.2).sum() for v in dd]; sh=dd[int(np.argmax(cnt))]; pa=[]
    for k in range(len(pr)):
        r=fitstar(s,*(pr[k]+sh),sig,3.85,fwg=4)
        if r and np.hypot(*(r[0][1:3]-pr[k]-sh))<2 and 2<abs(r[0][3])<9: pa.append([*F0[k,1:3],*r[0][1:3],r[0][0]/F0[k,0],abs(r[0][3]),F0[k,3]])
    pa=np.array(pa); G=np.c_[np.ones(len(pa)),pa[:,0]-xy0[0],pa[:,1]-xy0[1]]; u=np.ones(len(pa),bool)
    for _ in range(5): co=np.linalg.lstsq(G[u],pa[u,2:4],rcond=None)[0]; r=np.hypot(*(pa[:,2:4]-G@co).T); u=r<max(.2,2.5*np.median(r[u]))
    st=u&(pa[:,6]<np.percentile(pa[:,6],50)); f=np.median(pa[u,5][pa[u,6]<np.percentile(pa[:,6],50)]); fl=np.median(pa[st,4])
    px=co[0,0]+co[1,0]*(gx-xy0[0])+co[2,0]*(gy-xy0[1]); py=co[0,1]+co[1,1]*(gx-xy0[0])+co[2,1]*(gy-xy0[1]); nb=~np.isfinite(s); r=nd.map_coordinates(np.nan_to_num(s),[py,px],order=3,cval=0); mk=nd.map_coordinates(nb.astype('f4'),[py,px],order=1,cval=1.)>.05; r[mk]=np.nan; r/=fl
    A.append(r.astype('f4')); fw.append(f); sg.append(mad(r)); tn.append(xy0+J0@off[i]); print(e['img'][4:17],'FWHM %.2f"'%(f*.263),'n %d rms %.2f transp %.2f sig %.1f'%(u.sum(),np.median(np.hypot(*(pa[u,2:4]-G[u]@co).T)),fl,sg[-1]))
A=np.array(A); tn=np.array(tn); sg=np.array(sg); fw=np.array(fw); ni=np.array([0]*8+[1]*12); mjd=np.array([e['mjd'] for e in m])
def basis():
    B=[]; r=9; y,x=np.mgrid[-r:r+1,-r:r+1].astype(float)
    for s,d in [(0.7,3),(1.5,2),(3.0,1)]:
        for a in range(d+1):
            for b in range(d+1-a): B.append(np.exp(-(x**2+y**2)/2/s**2)*(x/s)**a*(y/s)**b)
    return B
Rf=[np.nanmedian(A[ni==1],0),np.nanmedian(A[ni==0],0)]; yy,xx=np.mgrid[:H2,:W2]; D=[];V=[];cen=[];fl=[];ef=[]
for i in range(n):
    R=Rf[ni[i]]; R0=np.nan_to_num(R); bR=nd.binary_dilation(~np.isfinite(R),iterations=2); rT=np.hypot(xx-tn[i,0],yy-tn[i,1]); sat=nd.binary_dilation(R0>15000,iterations=12); good=np.isfinite(A[i])&~bR&~sat&(rT>26)&(rT<230); sm=nd.gaussian_filter(R0,1.5); fit=good&nd.binary_dilation((sm>.8*sg[i])&(sm<200*sg[i]),iterations=4)
    Bs=[fftconvolve(R0,b,mode='same') for b in basis()]; X=np.stack([b[fit] for b in Bs]+[np.ones(fit.sum())],1); d=A[i][fit]; w=1/np.sqrt(sg[i]**2+np.clip(R0[fit],0,None)/3.85+(.03*np.clip(R0[fit],0,None))**2); u=np.ones(len(d),bool)
    for _ in range(4): co=np.linalg.lstsq(X[u]*w[u,None],d[u]*w[u],rcond=None)[0]; r=(d-X@co)*w; u=np.abs(r)<4*mad(r)
    M=sum(c_*b for c_,b in zip(co,Bs))+co[-1]; d=A[i]-M; d[bR]=np.nan; d-=np.nanmedian(d[good&(M<sg[i])]); sd=mad(d[good&(M<.5*sg[i])]); d[M>12*sd]=np.nan; D.append(d.astype('f4')); V.append((sd**2+np.clip(M,0,None)/3.85+(.05*np.clip(M,0,None))**2).astype('f4'))
    r=fitstar(np.nan_to_num(d),*tn[i],sd,3.85,fw=fw[i]); cen.append(r[0][1:3]); fl.append(r[0][0]); ef.append(r[1][0]); print(i,'c-nom',np.round(cen[-1]-tn[i],2),'EN',np.round(np.linalg.solve(J0,cen[-1]-tn[i]),2),'flux %.0f+-%.0f sd %.1f'%(fl[-1],ef[-1],sd))
cen=np.array(cen);fl=np.array(fl);ef=np.array(ef); k=(np.hypot(*(cen-tn).T)<3)&(fl/ef>3); o=np.average((cen-tn)[k],axis=0,weights=(fl/ef)[k]**2/fw[k]**2); cc=tn+o; print('mean offset px',o,'EN',np.linalg.solve(J0,o)); T=np.average(fl[k],weights=1/ef[k]**2); print('T',T)
g=np.arange(-30,30.01,.1); F=[];S=[]
for i in range(n):
    f,s=fluxmap(D[i]-T*moffat(xx-cc[i,0],yy-cc[i,1],fw[i]),V[i],fw[i]); f,s=grid(f,s,cc[i],J0,g); F.append(f/T);S.append(s/T)
F=np.array(F);S=np.array(S);E,N=np.meshgrid(g,g);R=np.hypot(E,N)
for i in range(n): b=np.isfinite(F[i])&(R>6); S[i]*=mad((F[i]/S[i])[b])
np.savez('out/map18.npz',FF=F,SS=S,g=g,mjd=mjd,fw=fw)
for lab,idx in [('all',np.arange(n)),('n1',np.arange(8)),('n2',np.arange(8,20))]:
    med,e,nk=combine(F[idx],S[idx]); sn=med/e; sc=mad(sn[(R>6)&np.isfinite(sn)]); sn/=sc; sn[nk<.6*len(idx)]=np.nan; print('==',lab,'scale %.2f sigma ratio %.3f'%(sc,np.nanmedian(e[R<5])*sc))
    for a,b in peaks(sn,g,th=2.2)[:6]: print(' E %5.1f N %5.1f r %.2f S/N %.2f ratio %.3f nk %d'%(g[b],g[a],R[a,b],sn[a,b],med[a,b],nk[a,b]))
    of=far(sn,g); print('  far median %.2f 95%% %.2f n %d'%(*np.percentile(of,[50,95]),len(of)))
    b=(abs(E+2.75)<.45)&(abs(N+.15)<.45); a=np.nanargmax(np.where(b,sn,np.nan)); print('  near (-2.75,-0.15): best S/N %.2f at E %.1f N %.1f ratio %.3f'%(sn.flat[a],E.flat[a],N.flat[a],med.flat[a]))
