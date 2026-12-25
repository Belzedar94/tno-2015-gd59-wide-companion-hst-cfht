import numpy as np, json
from scipy import ndimage as nd
from scipy.optimize import least_squares
def mad(a): a=a[np.isfinite(a)]; return 1.4826*np.median(np.abs(a-np.median(a)))
def clean(s):
    s=s.astype('f4').copy(); bad=(s<=0)|~np.isfinite(s); med=np.median(s[~bad]); s[bad]=np.nan
    s[s<med-8*np.sqrt(med)]=np.nan
    return s
def bgsub(s,box=65):
    # coarse sky map by clipped medians in tiles
    H,W=s.shape; ny=max(1,round(H/box)); nx=max(1,round(W/box)); g=np.zeros((ny,nx)); 
    ys=np.linspace(0,H,ny+1).astype(int); xs=np.linspace(0,W,nx+1).astype(int)
    for a in range(ny):
        for b in range(nx):
            t=s[ys[a]:ys[a+1],xs[b]:xs[b+1]]; t=t[np.isfinite(t)]
            if t.size<50: g[a,b]=np.nan; continue
            for _ in range(5):
                m=np.median(t); q=1.4826*np.median(np.abs(t-m)); t=t[np.abs(t-m)<2.5*q]
            g[a,b]=2.5*np.median(t)-1.5*t.mean() if t.size else np.nan
    g=np.where(np.isfinite(g),g,np.nanmedian(g)); g=nd.median_filter(g,3)
    yy=(np.arange(H)+.5)*ny/H-.5; xx=(np.arange(W)+.5)*nx/W-.5
    Y,X=np.meshgrid(yy,xx,indexing='ij'); return s-nd.map_coordinates(g,[Y,X],order=1,mode='nearest').astype('f4')
def moffat(dx,dy,fw,b=3.0):
    a=fw/2/np.sqrt(2**(1/b)-1); return (b-1)/np.pi/a**2*(1+(dx**2+dy**2)/a**2)**(-b)
def find(im,sig,fw=4.,th=6):
    k=nd.gaussian_filter(np.nan_to_num(im),fw/2.355); n=sig/np.sqrt(4*np.pi*(fw/2.355)**2); 
    p=(nd.maximum_filter(k,7)==k)&(k>th*n); j=np.argwhere(p); return j[:,::-1].astype(float),k[p]/n
def fitstar(im,x,y,sig,gain,r=8,fw=None,fwg=4.):
    X,Y=int(round(x)),int(round(y)); H,W=im.shape
    if X-r<0 or Y-r<0 or X+r>=W or Y+r>=H: return None
    yy,xx=np.mgrid[Y-r:Y+r+1,X-r:X+r+1]; d=im[Y-r:Y+r+1,X-r:X+r+1]; g=np.isfinite(d)
    if g.mean()<.9: return None
    w=1/np.sqrt(sig**2+np.clip(np.nan_to_num(d),0,None)/gain); f0=max(np.nansum(d[r-3:r+4,r-3:r+4]),10)
    if fw is None:
        f=lambda q:((q[0]*moffat(xx-q[1],yy-q[2],abs(q[3]))+q[4]-np.nan_to_num(d))*w)[g]; q0=[f0,x,y,fwg,0]
    else:
        f=lambda q:((q[0]*moffat(xx-q[1],yy-q[2],fw)+q[3]-np.nan_to_num(d))*w)[g]; q0=[f0,x,y,0]
    try: q=least_squares(f,q0,loss='soft_l1',max_nfev=60)
    except Exception: return None
    C=np.linalg.pinv(q.jac.T@q.jac); return q.x,np.sqrt(np.diag(C)),2*q.cost/g.sum()
def seeing(im,sig,gain,full=60000):
    P,sn=find(im,sig,th=25); out=[]
    for (x,y),s in zip(P,sn):
        r=fitstar(im,x,y,sig,gain)
        if r is None: continue
        q,e,c=r; X,Y=int(x),int(y)
        if np.nanmax(im[max(Y-4,0):Y+5,max(X-4,0):X+5])>full*.75: continue
        out.append((abs(q[3]),q[0],q[1],q[2],c))
    out=np.array(out); return out
