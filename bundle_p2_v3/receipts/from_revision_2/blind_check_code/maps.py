# generic co-moving flux-ratio map builder. Input: list of dict(D,var,c,J,fw,ref)
import sys; sys.path.insert(0,'code'); from lib import *
from scipy.signal import fftconvolve
def fluxmap(D,var,fw,b=3.0,r=None):
    """optimal PSF flux at each pixel centre and its sigma (pixels with NaN excluded)"""
    r=r or int(np.ceil(2.2*fw)); yy,xx=np.mgrid[-r:r+1,-r:r+1]; p=moffat(xx,yy,fw,b); 
    g=np.isfinite(D)&np.isfinite(var); iv=np.where(g,1/np.where(g,var,1),0); d=np.where(g,D,0)
    num=fftconvolve(d*iv,p,mode='same'); den=fftconvolve(iv,p*p,mode='same'); cov=fftconvolve(g.astype(float),p*p,mode='same')/np.sum(p*p)
    F=np.where((cov>.75)&(den>0),num/np.maximum(den,1e-12),np.nan); return F.astype('f4'),np.where(cov>.75,1/np.sqrt(np.maximum(den,1e-12)),np.nan).astype('f4')
def grid(F,S,c,J,g):
    E,N=np.meshgrid(g,g); x=c[0]+J[0,0]*E+J[0,1]*N; y=c[1]+J[1,0]*E+J[1,1]*N
    bad=~np.isfinite(F); f=nd.map_coordinates(np.where(bad,0,F),[y,x],order=1,cval=0); s=nd.map_coordinates(np.where(bad,0,S),[y,x],order=1,cval=0); b=nd.map_coordinates(bad.astype('f4'),[y,x],order=1,cval=1.)
    k=b>.02; f[k]=np.nan; s[k]=np.nan; return f.astype('f4'),s.astype('f4')
def combine(f,s,ck=3.5,idx=None):
    if idx is not None: f=f[idx]; s=s[idx]
    ok=np.isfinite(f)&np.isfinite(s); med=np.nanmedian(np.where(ok,f,np.nan),0)
    for _ in range(2):
        ok&=np.abs(np.nan_to_num(f)-med)<ck*np.nan_to_num(s,nan=1.); w=np.where(ok,1/np.where(ok,s,1)**2,0); sw=w.sum(0); med=np.where(sw>0,(np.where(ok,f,0)*w).sum(0)/np.maximum(sw,1e-20),np.nan)
    return med,1/np.sqrt(np.maximum(sw,1e-20)),ok.sum(0)
def peaks(sn,g,rmin=1.2,rmax=5.,th=3.,c=(0,0),box=9):
    E,N=np.meshgrid(g,g); R=np.hypot(E-c[0],N-c[1]); a=np.nan_to_num(sn,nan=-9); p=(nd.maximum_filter(a,box)==a)&(R>=rmin)&(R<=rmax)&(a>th); j=np.argwhere(p); return j[np.argsort(-a[p])]
def far(sn,g,rmin=1.2,rmax=5.,rex=8.,step=2.5,lim=None):
    """max S/N in the same annulus around empty centres"""
    lim=lim or g[-1]-rmax; E,N=np.meshgrid(g,g); a=np.nan_to_num(sn,nan=-9); o=[]
    for ce in np.arange(-lim,lim+.1,step):
        for cn in np.arange(-lim,lim+.1,step):
            if np.hypot(ce,cn)<rex+rmax-0: continue
            x0=np.searchsorted(g,ce-rmax); x1=np.searchsorted(g,ce+rmax); y0=np.searchsorted(g,cn-rmax); y1=np.searchsorted(g,cn+rmax)
            R=np.hypot(E[y0:y1,x0:x1]-ce,N[y0:y1,x0:x1]-cn); q=(R>=rmin)&(R<=rmax); t=a[y0:y1,x0:x1][q]
            if (t>-9).mean()<.9: continue
            o.append(t.max())
    return np.array(o)
