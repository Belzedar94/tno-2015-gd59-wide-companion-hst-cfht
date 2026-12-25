# kernel matched difference + TNO centroid + PSF flux maps for the CFHT 2016 frames
import sys; sys.path.insert(0,'code'); from lib import *
import warnings; warnings.filterwarnings('ignore')
z=np.load('data/cfht2016.npz'); m=json.loads(str(z['meta'])); HW=236
def basis(fw):
    B=[]; r=9; yy,xx=np.mgrid[-r:r+1,-r:r+1].astype(float)
    for s,d in [(0.7,3),(1.5,2),(3.0,1)]:
        for a in range(d+1):
            for b in range(d+1-a): B.append(np.exp(-(xx**2+yy**2)/2/s**2)*(xx/s)**a*(yy/s)**b)
    return B
from scipy.signal import fftconvolve
out=[]
for i,e in enumerate(m):
    q=np.load('out/c16_%02d.npz'%i); sc,R,fw,sig,xyc,J=q['sc'],q['R'],float(q['fw']),float(q['sig']),q['xyc'],q['J']
    yy,xx=np.mgrid[:2*HW+1,:2*HW+1]; rT=np.hypot(xx-xyc[0],yy-xyc[1])
    R0=np.nan_to_num(R); nb=~np.isfinite(R); 
    Bs=[fftconvolve(R0,b,mode='same') for b in basis(fw)]
    badR=nd.binary_dilation(nb,iterations=6); sat=nd.binary_dilation(np.nan_to_num(sc)>40000,iterations=15)
    sm=nd.gaussian_filter(R0,1.5)
    good=np.isfinite(sc)&~badR&~sat&(rT>34)&(rT<200)
    fit=good&nd.binary_dilation((sm>1.2*sig)&(sm<200*sig),iterations=4)
    A=np.stack([b[fit] for b in Bs]+[np.ones(fit.sum())],1); d=sc[fit]; w=1/np.sqrt(sig**2+np.clip(R0[fit],0,None)/1.5+(.03*np.clip(R0[fit],0,None))**2); u=np.ones(len(d),bool)
    for _ in range(4):
        co=np.linalg.lstsq(A[u]*w[u,None],d[u]*w[u],rcond=None)[0]; r=(d-A@co)*w; u=np.abs(r)<4*mad(r)
    M=sum(c*b for c,b in zip(co,Bs))+co[-1]; D=sc-M; D[badR]=np.nan
    D=D-np.nanmedian(D[good&(M<sig)]); sd=mad(D[good&(M<.5*sig)])
    var=sd**2+np.clip(M,0,None)/1.5+(.05*np.clip(M,0,None))**2
    # TNO centroid
    gsm=nd.gaussian_filter(np.nan_to_num(D),fw/2.355); X,Y=np.rint(xyc).astype(int); w_=gsm[Y-6:Y+7,X-6:X+7]; p=np.unravel_index(np.argmax(w_),w_.shape)
    fs=fitstar(np.nan_to_num(D),X-6+p[1],Y-6+p[0],sd,1.5,fw=fw); f,x,y=fs[0][0],fs[0][1],fs[0][2]; 
    Mloc=M[Y-20:Y+21,X-20:X+21]
    print(e['img'],'FWHM %.2f sig %.1f sdD %.1f'%(fw,sig,sd),'TNO off px %.2f %.2f'%(x-xyc[0],y-xyc[1]),'EN off',np.round(np.linalg.solve(J,[x-xyc[0],y-xyc[1]]),3),'flux %.0f+-%.0f'%(f,fs[1][0]),'mag %.2f'%(e['zp']-2.5*np.log10(max(f,1))),'static src near: max/sig %.1f'%(np.nanmax(nd.gaussian_filter(np.nan_to_num(Mloc),1))/sig),'resid near bright chi %.2f'%mad((D/np.sqrt(var))[good&(M>2*sig)]))
    np.savez('out/d16_%02d.npz'%i,D=D.astype('f4'),M=M.astype('f4'),var=var.astype('f4'),c=np.array([x,y]),xyc=xyc,J=J,fw=fw,f=f,ef=fs[1][0],sd=sd,sc=sc,R=R)
