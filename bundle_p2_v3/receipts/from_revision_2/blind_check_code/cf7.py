import sys; sys.path.insert(0,'code'); from maps import *
import warnings; warnings.filterwarnings('ignore')
q=np.load('out/c23.npz'); A=q['A']; tn=q['tn']; J=q['J']; mjd=q['mjd']; n=len(A); sg=q['sg']
med=np.nanmedian(A[:22],0); s0=mad(med); P,sn=find(med,s0,fw=4,th=60)
# homogeneous seeing: same isolated stars in every frame
FW=np.full((n,len(P)),np.nan); 
for i in range(n):
    for k,p in enumerate(P):
        r=fitstar(A[i],*p,sg[i],1.6,fwg=4.5)
        if r and np.nanmax(A[i][int(p[1])-3:int(p[1])+4,int(p[0])-3:int(p[0])+4])<35000: FW[i,k]=abs(r[0][3])
mk=np.nanmedian(FW[:22],0); st=mk<np.nanpercentile(mk,40); star=(mk<4.1)&(mk>2.3)&(np.isfinite(FW).mean(0)>.8); print('stars',star.sum(),np.round(np.sort(mk),2)); fw=np.nanmedian(FW[:,star],1); print('FWHM arcsec',np.round(fw*.187,2))
gr=np.array([0]*11+[1]*11+[2]*5); yy,xx=np.mgrid[:A.shape[1],:A.shape[2]]
def basis(sc=1.):
    B=[]; r=10; y,x=np.mgrid[-r:r+1,-r:r+1].astype(float)
    for s,d in [(0.7,3),(1.6,2),(3.2,1)]:
        for a in range(d+1):
            for b in range(d+1-a): B.append(np.exp(-(x**2+y**2)/2/s**2)*(x/s)**a*(y/s)**b)
    return B
M_=A.copy()
for i in range(n): M_[i][np.hypot(xx-(tn[i,0]-3.9),yy-(tn[i,1]-2.4))<10.5]=np.nan
refs={0:np.arange(11,22),1:np.arange(0,11),2:np.arange(0,22)}; Rg={}
for k,v in refs.items():
    a=M_[v]; w=1/sg[v][:,None,None]**2; mm=np.nanmedian(a,0); ok=np.abs(a-mm)<4*sg[v][:,None,None]+.15*np.abs(mm); a=np.where(ok,a,np.nan); Rg[k]=(np.nansum(a*w,0)/np.nansum(np.where(ok,w,0),0)).astype('f4')
D=np.zeros_like(A); V=np.zeros_like(A); cen=np.zeros((n,2)); fl=np.zeros(n); efl=np.zeros(n); sat=nd.binary_dilation(med>35000,iterations=18)
for i in range(n):
    R=Rg[gr[i]]; R0=np.nan_to_num(R); badR=nd.binary_dilation(~np.isfinite(R),iterations=3); c0=tn[i]-np.array([3.9,2.4]); rT=np.hypot(xx-c0[0],yy-c0[1])
    good=np.isfinite(A[i])&~badR&~sat&(rT>34)&(rT<230); sm=nd.gaussian_filter(R0,1.5); fit=good&nd.binary_dilation((sm>.8*s0*3)&(sm<150*sg[i]),iterations=4)
    Bs=[fftconvolve(R0,b,mode='same') for b in basis()]; X=np.stack([b[fit] for b in Bs]+[np.ones(fit.sum())],1); d=A[i][fit]; w=1/np.sqrt(sg[i]**2+np.clip(R0[fit],0,None)/1.6+(.03*np.clip(R0[fit],0,None))**2); u=np.ones(len(d),bool)
    for _ in range(4): co=np.linalg.lstsq(X[u]*w[u,None],d[u]*w[u],rcond=None)[0]; r=(d-X@co)*w; u=np.abs(r)<4*mad(r)
    M=sum(c*b for c,b in zip(co,Bs))+co[-1]; d=A[i]-M; d[badR]=np.nan; d-=np.nanmedian(d[good&(M<sg[i])]); sd=mad(d[good&(M<.5*sg[i])]); v=sd**2+np.clip(M,0,None)/1.6+(.05*np.clip(M,0,None))**2; d[M>10*sd]=np.nan
    r=fitstar(np.nan_to_num(d),*c0,sd,1.6,fw=fw[i]); fl[i],cen[i,0],cen[i,1]=r[0][:3]; efl[i]=r[1][0]; D[i]=d; V[i]=v
    print(i,'c-nom px',np.round(cen[i]-tn[i],2),'EN',np.round(np.linalg.solve(J,cen[i]-tn[i]),3),'flux %.0f+-%.0f'%(fl[i],efl[i]),'sd %.1f  M/sd at TNO %.1f'%(sd,np.nanmax(M[int(c0[1])-9:int(c0[1])+10,int(c0[0])-9:int(c0[0])+10])/sd),'resid chi %.2f'%mad((d/np.sqrt(v))[good&(M>2*sd)]))
np.savez('out/d23.npz',D=D,V=V,cen=cen,fl=fl,efl=efl,fw=fw,tn=tn,J=J,mjd=mjd)
