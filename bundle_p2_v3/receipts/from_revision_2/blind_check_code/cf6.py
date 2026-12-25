# CFHT 2023 sequence: self-built static sky (frames >1.4 h away only), kernel matched, TNO centroids
import sys; sys.path.insert(0,'code'); from lib import *
import warnings; warnings.filterwarnings('ignore')
from scipy.spatial import cKDTree
from scipy.signal import fftconvolve
z=np.load('data/cfht2023.npz'); m=json.loads(str(z['meta'])); n=len(m); HW=200
def star_fwhm(o):
    o=o[(o[:,0]>2.2)&(o[:,0]<14)&(o[:,4]<30)]; f=np.sort(o[:,0]); cnt=[((f>=a)&(f<a*1.12)).sum() for a in f]; a=f[int(np.argmax(cnt))]; return np.median(f[(f>=a)&(f<a*1.12)])
# common grid: sky patch around mean TNO position, frame 13 as geometric reference
i0=13; J0=np.array(m[i0]['J']); xy0=np.array(m[i0]['xy']); ra0,de0=m[i0]['ra'],m[i0]['dec']; c=np.cos(np.radians(de0))
off=np.array([[(e['ra']-ra0)*c*3600,(e['dec']-de0)*3600] for e in m])
s0=bgsub(clean(z['im%02d'%i0])); H,W=641,640; gy,gx=np.mgrid[0:H,0:W]
P0,sn0=find(s0,mad(s0),fw=4,th=25); F0=[fitstar(s0,*p,mad(s0),1.6) for p in P0]; F0=np.array([f[0] if f else [np.nan]*5 for f in F0]); k=np.isfinite(F0[:,0])&(F0[:,3]>2.5)&(F0[:,3]<9); F0=F0[k]
A3=[];tn=[];sg=[];fws=[];fls=[]
for i,e in enumerate(m):
    s=bgsub(clean(z['im%02d'%i])); sig=mad(s); fw=star_fwhm(seeing(s,sig,e['gain'])); J=np.array(e['J']); xy=np.array(e['xy'])
    # ref px -> sky offset from frame0 TNO -> frame i px
    sk=(F0[:,1:3]-xy0)@np.linalg.inv(J0).T; pr=(sk-off[i])@J.T+xy
    P,sn=find(s,sig,fw=fw,th=12); t=cKDTree(P); dd=[P[l]-pr[k] for k in range(len(pr)) for l in t.query_ball_point(pr[k],10)]; dd=np.array(dd); cnt=[(np.hypot(*(dd-v).T)<1.5).sum() for v in dd]; sh=dd[int(np.argmax(cnt))]
    pa=[]
    for k in range(len(pr)):
        r=fitstar(s,*(pr[k]+sh),sig,1.6,fwg=fw)
        if r and np.hypot(*(r[0][1:3]-pr[k]-sh))<2.5 and .5*fw<abs(r[0][3])<2.2*fw: pa.append([*F0[k,1:3],*r[0][1:3],r[0][0]/F0[k,0],F0[k,0]])
    pa=np.array(pa); G=np.c_[np.ones(len(pa)),pa[:,0]-xy0[0],pa[:,1]-xy0[1]]; u=np.ones(len(pa),bool)
    for _ in range(5): co=np.linalg.lstsq(G[u],pa[u,2:4],rcond=None)[0]; r=np.hypot(*(pa[:,2:4]-G@co).T); u=r<max(.15,2.5*np.median(r[u]))
    fl=np.median(pa[u&(pa[:,5]>np.median(pa[:,5])),4])
    px=co[0,0]+co[1,0]*(gx-xy0[0])+co[2,0]*(gy-xy0[1]); py=co[0,1]+co[1,1]*(gx-xy0[0])+co[2,1]*(gy-xy0[1]); nb=~np.isfinite(s)
    r=nd.map_coordinates(np.nan_to_num(s),[py,px],order=3,cval=0); mk=nd.map_coordinates(nb.astype('f4'),[py,px],order=1,cval=1.)>.05; r[mk]=np.nan
    A3.append((r/fl).astype('f4')); sg.append(mad(r/fl)); fws.append(fw); fls.append(fl)
    # nominal TNO in common grid
    tn.append(xy0+J0@off[i]); print(e['img'],'FWHM %.2f"'%(fw*.187),'shift',np.round(co[0]-(off[i]*0-off[i])@J.T-xy,2),'n %d rms %.2f'%(u.sum(),np.median(r[np.isfinite(r)]) if 0 else np.median(np.hypot(*(pa[u,2:4]-G[u]@co).T))),'transp %.3f'%fl,'sig %.1f'%sg[-1])
A3=np.array(A3); np.savez('out/c23.npz',A=A3,tn=np.array(tn),sg=sg,fw=fws,fl=fls,J=J0,mjd=[e['mjd'] for e in m])
