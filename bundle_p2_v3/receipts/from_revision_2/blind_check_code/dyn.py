# straight path with parallax vs bound orbit, from my own positions
import numpy as np, json
from astropy.time import Time; from astropy.coordinates import get_body_barycentric; import astropy.units as u
from astropy.utils import iers; iers.conf.auto_download=False; iers.conf.auto_max_age=None
from scipy.optimize import least_squares
e=json.load(open('data/ephem.json')); mj=np.array(e['mjd']); hel=np.array(e['helio']); geo=np.array(e['geo'])
o=np.argsort(mj); 
def earth(t): return (get_body_barycentric('earth',Time(t,format='mjd',scale='tdb'))-get_body_barycentric('sun',Time(t,format='mjd',scale='tdb'))).xyz.to(u.au).value
print('check geo vs mine (au):',[np.round(np.linalg.norm(hel[k]-earth(mj[k])-geo[k]),4) for k in range(len(mj))])
def helio(t): return np.array([np.polyval(np.polyfit(mj[o]-59000,hel[o,k],3),t-59000) for k in range(3)])
# weighted epochs: t, E, N, sE, sN
SY=0.03
B=[(57428.2,-3.132,.708,.22,.25),None,None]
import sys; ep=json.load(open('out/epochs.json'))
def basis_(g): 
    r=g/np.linalg.norm(g); E=np.cross([0,0,1.],r); E/=np.linalg.norm(E); return E,np.cross(r,E),r
AU=1.495978707e8; DAY=86400.
def prep(ep): 
    G=[]
    for t,*_ in ep: g=helio(t)-earth(t); E,N,r=basis_(g); G.append((g,E,N))
    return G
def proj(G,d): # exact offsets for 3D relative vector d (au), vectorised
    g=np.array([q[0] for q in G]); E=np.array([q[1] for q in G]); N=np.array([q[2] for q in G]); v=g+np.asarray(d); r=np.linalg.norm(v,axis=1); return np.c_[(v*E).sum(1)/r,(v*N).sum(1)/r].ravel()*206265
def dat(ep): a=np.array(ep); return a[:,0],a[:,1:3].ravel(),np.sqrt(a[:,3:5].ravel()**2+np.repeat(np.where((a[:,0]>58900)&(a[:,0]<59100),.0,SY),2)**2)
def line(ep,verbose=True,z=True):
    t,y,s=dat(ep); G=prep(ep); g,E,N=G[0]; r=g/np.linalg.norm(g); t0=59001.57; g0=helio(t0)-earth(t0); E,N,r=basis_(g0); D=np.linalg.norm(g0)
    def mod(p): return proj(G,[ (p[0]*E+p[1]*N)*D/206265+(p[2]*E+p[3]*N)*D/206265*(q-t0)/365.25+(p[4]*r+p[5]*r*(q-t0)/365.25)*(1e-3) for q in t])
    p0=np.zeros(6); 
    f=lambda p:np.r_[(mod(np.r_[p,0,0] if not z else p)-y)/s]
    q=least_squares(f,p0[:4] if not z else p0,x_scale='jac'); return 2*q.cost,len(y)-(6 if z else 4),q.x
def kep(el,GM,t,t0):
    a,ec,i,W,w,M0=el; n=np.sqrt(GM/a**3); M=M0+n*(np.asarray(t)-t0)*DAY; Ea=M+ec*np.sin(M); 
    for _ in range(14): Ea=Ea-(Ea-ec*np.sin(Ea)-M)/(1-ec*np.cos(Ea))
    x=a*(np.cos(Ea)-ec); y=a*np.sqrt(1-ec**2)*np.sin(Ea); P=np.array([np.cos(W)*np.cos(w)-np.sin(W)*np.sin(w)*np.cos(i),np.sin(W)*np.cos(w)+np.cos(W)*np.sin(w)*np.cos(i),np.sin(w)*np.sin(i)]); Q=np.array([-np.cos(W)*np.sin(w)-np.sin(W)*np.cos(w)*np.cos(i),-np.sin(W)*np.sin(w)+np.cos(W)*np.cos(w)*np.cos(i),np.cos(w)*np.sin(i)]); return (np.outer(x,P)+np.outer(y,Q))/AU
def orbit(ep,M,ntry=14,seed=1):
    t,y,s=dat(ep); G=prep(ep); GM=6.674e-20*M; rng=np.random.default_rng(seed); best=(9e9,None)
    f=lambda p:(proj(G,kep([np.exp(p[0]),.98/(1+np.exp(-p[1])),*p[2:]],GM,t,59001.57))-y)/s
    for k in range(ntry):
        p0=[np.log(rng.uniform(4e4,2.5e5)),rng.normal(0,1.5),np.arccos(rng.uniform(-1,1)),*rng.uniform(0,2*np.pi,3)]
        try: q=least_squares(f,p0,max_nfev=80)
        except Exception: continue
        if 2*q.cost<best[0]: best=(2*q.cost,q.x)
    p=best[1]; return best[0],dict(a_km=float(np.exp(p[0])),e=float(.98/(1+np.exp(-p[1]))),i=float(np.degrees(p[2])%360),P_yr=float(2*np.pi*np.sqrt(np.exp(p[0])**3/GM)/3.156e7)),p
if __name__=='__main__':
    print('helio interpolation residual (au): %.1e'%np.abs(np.array([helio(q) for q in mj])-hel).max())
    for nm,E in ep.items():
        print('=====',nm,'n data',2*len(E))
        t,y,s=dat(E); 
        c=line(E,z=False); print(' straight sky path, same distance (4 par): chi2 %.1f dof %d'%c[:2])
        c=line(E); print(' straight 3D path + parallax (6 par): chi2 %.1f dof %d'%c[:2],'p',np.round(c[2],3),'(E,N arcsec at 2020; arcsec/yr; radial 1e-3 au, 1e-3 au/yr)')
        for M in [1e17,3e17,1e18,3e18]:
            x,d,p=orbit(E,M); print(' bound orbit, system mass %.0e kg (6 par): chi2 %.1f dof %d'%(M,x,2*len(E)-6),{k:round(v,2) for k,v in d.items()}); 
            if M==1e18:
                G=prep([(57100,0,0,0,0),(57125,0,0,0,0),(58286.5,)]); print('   predicts 2015 Mar/Apr, 2018:',np.round(proj(G,kep([np.exp(p[0]),.98/(1+np.exp(-p[1])),*p[2:]],6.674e-20*M,[57100,57125,58286.5],59001.57)),2))
