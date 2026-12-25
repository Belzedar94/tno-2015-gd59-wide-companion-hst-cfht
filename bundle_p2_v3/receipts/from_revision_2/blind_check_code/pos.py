# position + flux + error at the candidate, by injections of the same brightness at empty places (flux-map space)
import sys; sys.path.insert(0,'code'); from maps import *
import warnings; warnings.filterwarnings('ignore')
rng=np.random.default_rng(3)
def ac(fw,scale):   # response of the flux map to a unit source vs radius (arcsec)
    h=np.arange(-40,41); X,Y=np.meshgrid(h,h); p=moffat(X,Y,fw); a=fftconvolve(p,p,mode='same')/np.sum(p*p); r=np.arange(0,41)*scale; return r,a[40,40:]
def run(fn,fws,scale,c0,label,sel=None):
    z=np.load(fn); F,S,g=z['FF'],z['SS'],z['g']; 
    if sel is not None: F,S,fws=F[sel],S[sel],np.array(fws)[sel]
    E,N=np.meshgrid(g,g); R=np.hypot(E,N); AC=[ac(f,scale) for f in fws]
    med,e,nk=combine(F,S); sn=med/e; sc=mad(sn[(R>6)&(R<28)&np.isfinite(sn)])
    def meas(F,S,ce,cn,rad=.65):
        i0=int(round((ce-g[0])/.1)); j0=int(round((cn-g[0])/.1)); h=14; f=F[:,j0-h:j0+h+1,i0-h:i0+h+1]; s=S[:,j0-h:j0+h+1,i0-h:i0+h+1]
        m,ee,k=combine(f,s); q=np.nan_to_num(m/ee,nan=-9); y,x=np.mgrid[-h:h+1,-h:h+1]*.1; w=np.where(np.hypot(x-(ce-g[i0]),y-(cn-g[j0]))<=rad,q,-9); a,b=np.unravel_index(np.argmax(w),w.shape)
        if a in(0,2*h) or b in (0,2*h): return None
        # quadratic fit of S/N^2 on 7x7 around the peak
        aa=slice(max(a-3,0),a+4); bb=slice(max(b-3,0),b+4); G=np.c_[np.ones(q[aa,bb].size),(x[aa,bb]-x[a,b]).ravel(),(y[aa,bb]-y[a,b]).ravel(),(x[aa,bb]-x[a,b]).ravel()**2,(y[aa,bb]-y[a,b]).ravel()**2,((x[aa,bb]-x[a,b])*(y[aa,bb]-y[a,b])).ravel()]
        p=np.linalg.lstsq(G,(q[aa,bb]).ravel(),rcond=None)[0]; H=np.array([[2*p[3],p[5]],[p[5],2*p[4]]]); d=-np.linalg.solve(H,p[1:3]); 
        if np.hypot(*d)>.35: d=np.zeros(2)
        return g[i0]+x[a,b]+d[0],g[j0]+y[a,b]+d[1],m[a,b],q[a,b]/sc,k[a,b]
    r=meas(F,S,*c0); out=[]
    ok=0
    while ok<250:
        ce,cn=rng.uniform(-20,20,2)
        if np.hypot(ce,cn)<8: continue
        i0=int(round((ce-g[0])/.1)); j0=int(round((cn-g[0])/.1)); h=22; sl=(slice(None),slice(j0-h,j0+h+1),slice(i0-h,i0+h+1)); f=F[sl]; s=S[sl]
        if np.isfinite(f).mean()<.97: continue
        ok+=1; e1,n1=ce,cn; rr=np.hypot(E[sl[1:]]-e1,N[sl[1:]]-n1); ff=F.copy() if 0 else None
        fi=np.stack([f[k]+r[2]*np.interp(rr,*AC[k]) for k in range(len(f))]); 
        G0=g; # local meas
        m,ee,kk=combine(fi,s); q=np.nan_to_num(m/ee,nan=-9); w=np.where(rr<=.65,q,-9); a,b=np.unravel_index(np.argmax(w),w.shape); a=min(max(a,3),q.shape[0]-4); b=min(max(b,3),q.shape[1]-4); aa=slice(a-3,a+4); bb=slice(b-3,b+4); x=E[sl[1:]]; y=N[sl[1:]]
        X=x[aa,bb]-x[a,b]; Y=y[aa,bb]-y[a,b]; p=np.linalg.lstsq(np.c_[np.ones(X.size),X.ravel(),Y.ravel(),X.ravel()**2,Y.ravel()**2,(X*Y).ravel()],q[aa,bb].ravel(),rcond=None)[0]; d=-np.linalg.solve(np.array([[2*p[3],p[5]],[p[5],2*p[4]]]),p[1:3]); 
        if np.hypot(*d)>.35: d=np.zeros(2)
        out.append([x[a,b]+d[0]-e1,y[a,b]+d[1]-n1,m[a,b]-r[2],q[a,b]/sc])
    o=np.array(out); far_=np.hypot(o[:,0],o[:,1])>.5
    print('%-14s E %.3f N %.3f ratio %.3f S/N %.2f nk %d | injected: rms E %.3f N %.3f bias %.3f %.3f flux bias %.3f rms %.3f, median S/N %.2f, misplaced>0.5" %.2f'%(label,*r,1.4826*np.median(abs(o[:,0])),1.4826*np.median(abs(o[:,1])),*np.median(o[:,:2],0),np.median(o[:,2]),mad(o[:,2]),np.median(o[:,3]),far_.mean()))
    return r
fw16=[float(np.load('out/d16_%02d.npz'%i)['fw']) for i in [0,1,2,3,4,6,7,8,9,10]]; fw23=np.load('out/d23.npz')['fw']
run('out/map16.npz',fw16,.186,(-3.1,.7),'2016 all')
run('out/map16.npz',fw16,.186,(-3.1,.7),'2016 early(5)',np.arange(0,5)); run('out/map16.npz',fw16,.186,(-3.1,.7),'2016 late(5)',np.arange(5,10))
for f,l in [('out/map23.npz','23 routeA'),('out/map23b.npz','23 routeB')]:
    run(f,fw23,.187,(-.5,-1.9),l); run(f,fw23,.187,(-.5,-1.9),l+' g1',np.arange(11)); run(f,fw23,.187,(-.5,-1.9),l+' g2+3',np.arange(11,27))
print('sub-epochs 2016'); z=np.load('out/map16.npz'); mj=z['mjd']; 
for lab,s in [('a',[0,1,2]),('b',[3,4]),('c',[5,6,7,8,9])]:
    s=np.array(s); w=1/np.nanmedian(z['SS'][s].reshape(len(s),-1),1)**2; print(lab,'weighted mjd %.1f'%((mj[s]*w).sum()/w.sum())); run('out/map16.npz',fw16,.186,(-3.1,.65),'2016'+lab,s)
print('2018'); fw18=np.load('out/map18.npz')['fw']; run('out/map18.npz',fw18,.263,(-2.8,.1),'2018 all')
print('2015'); fw15=np.load('out/map15.npz')['fw']; run('out/map15.npz',fw15,.187,(-3.1,1.0),'2015 all')
