# HST: PSF flux maps per frame on an (E,N) grid, three co-moving frames (TNO, sky, detector)
import numpy as np, json
from scipy import ndimage as nd
from scipy.optimize import least_squares
z=np.load('data/hst2020.npz'); m=json.loads(str(z['meta'])); sci=z['sci'].astype('f4'); dq=z['dq']
n=len(m)
CD=np.array([np.array(e['cd']).reshape(2,2)*3600 for e in m])  # arcsec/px  (E,N)=CD@(dx,dy)
bad=(dq&(4|16|32|1))!=0
bg=np.zeros(n); sd=np.zeros(n); im=np.zeros_like(sci)
for i in range(n):
    s=sci[i]; g=~bad[i]; 
    b=nd.median_filter(np.where(g,s,np.median(s[g])),41); im[i]=s-b
    sd[i]=1.4826*np.median(np.abs(im[i][g]))
def gpsf(dx,dy,s): return np.exp(-(dx**2+dy**2)/2/s**2)/(2*np.pi*s**2)
def fitc(i,x,y,s0=.85,r=4):
    X,Y=int(round(x)),int(round(y)); yy,xx=np.mgrid[Y-r:Y+r+1,X-r:X+r+1]; d=im[i][Y-r:Y+r+1,X-r:X+r+1]; g=~bad[i][Y-r:Y+r+1,X-r:X+r+1]
    w=1/np.sqrt(sd[i]**2+np.clip(d,0,None))
    f=lambda p:((p[0]*gpsf(xx-p[1],yy-p[2],abs(p[3]))-d)*w)[g]
    q=least_squares(f,[400,x,y,s0],loss='soft_l1'); return q.x
cen=np.zeros((n,2)); fl=np.zeros(n); sg=np.zeros(n)
for i,e in enumerate(m):
    q=fitc(i,e['nom'][0]+4,e['nom'][1]-4); fl[i],cen[i,0],cen[i,1],sg[i]=q
    off=CD[i]@(cen[i]-np.array(e['nom']))
    print(e['obs'],e['filt'],'c-nom px',np.round(cen[i]-e['nom'],2),'arcsec E,N',np.round(off,3),'flux e %.0f sig %.2f sd %.2f e/s %.2f'%(fl[i],abs(sg[i]),sd[i],fl[i]/e['exp']))
np.savez('out/hst_cen.npz',cen=cen,fl=fl,sd=sd)
# flux maps
S={'F606W':np.median(np.abs(sg[:4])),'F814W':np.median(np.abs(sg[4:]))}
print(S)
step=0.02; g=np.arange(-5.4,5.4+step/2,step); GE,GN=np.meshgrid(g,g)
def fluxat(i,x,y,s):
    # optimal PSF photometry at arrays x,y, masked px excluded
    R=3; X=np.rint(x).astype(int); Y=np.rint(y).astype(int); num=np.zeros(x.shape,'f4'); den=np.zeros(x.shape,'f4'); 
    H,W=im[i].shape
    for dy in range(-R,R+1):
        for dx in range(-R,R+1):
            xx=X+dx; yy=Y+dy; ok=(xx>=0)&(xx<W)&(yy>=0)&(yy<H); xc=np.clip(xx,0,W-1); yc=np.clip(yy,0,H-1); ok&=~bad[i][yc,xc]
            p=gpsf(xx-x,yy-y,s)*ok; num+=p*im[i][yc,xc]; den+=p*p
    full=1/(4*np.pi*s*s)
    F=np.where(den>0.4*full,num/np.maximum(den,1e-9),np.nan); 
    return F,sd[i]/np.sqrt(np.maximum(den,1e-9))
# sky motion of TNO
ra=np.array([e['ra'] for e in m]); de=np.array([e['dec'] for e in m]); c=np.cos(np.radians(de.mean()))
mot=np.c_[(ra-ra.mean())*c,de-de.mean()]*3600
print('TNO sky track E,N arcsec',np.round(mot,3).tolist())
# centroid in actual sky coords relative; verify stationarity vs nominal
detoff=np.array([[e['x0'],e['y0']] for e in m]); dcen=cen+detoff
maps={}
for mode in ['tno','sky','det']:
    F=np.zeros((n,)+GE.shape,'f4'); V=np.zeros_like(F)
    for i,e in enumerate(m):
        E,N=GE,GN
        if mode=='sky': E=GE-mot[i,0]; N=GN-mot[i,1]
        iv=np.linalg.inv(CD[i]); x=cen[i,0]+iv[0,0]*E+iv[0,1]*N; y=cen[i,1]+iv[1,0]*E+iv[1,1]*N
        if mode=='det': d=dcen.mean(0)-dcen[i]; x=x+d[0]; y=y+d[1]
        F[i],V[i]=fluxat(i,x,y,S[e['filt']])
    maps[mode]=(F,V)
    np.savez('out/hst_map_%s.npz'%mode,F=F,V=V,g=g)
