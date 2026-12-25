# CFHT 2016: static-sky subtraction frame by frame, writes difference cutouts centred on the TNO
import sys; sys.path.insert(0,'code'); from lib import *
from scipy.spatial import cKDTree
import warnings; warnings.filterwarnings('ignore')
z=np.load('data/cfht2016.npz'); m=json.loads(str(z['meta'])); zs=np.load('data/static2016.npz'); ms=json.loads(str(zs['meta']))
HW=236; D={}; info=[]
def star_fwhm(o):
    o=o[(o[:,0]>2.2)&(o[:,0]<12)&(o[:,4]<30)]; f=np.sort(o[:,0]); 
    # densest window of 0.35 px width weighted
    if len(f)<3: return np.median(f)
    cnt=[((f>=a)&(f<a*1.09)).sum() for a in f]; a=f[int(np.argmax(cnt))]; return np.median(f[(f>=a)&(f<a*1.09)])
for i,e in enumerate(m):
    s=bgsub(clean(z['im%02d'%i])); sig=mad(s); xy=np.array(e['xy']); J=np.array(e['J']); o=seeing(s,sig,e['gain']); fw=star_fwhm(o)
    X,Y=np.rint(xy).astype(int); H,W=s.shape
    gy,gx=np.mgrid[Y-HW:Y+HW+1,X-HW:X+HW+1]
    sc=np.full(gy.shape,np.nan,'f4'); ok=(gx>=0)&(gx<W)&(gy>=0)&(gy<H); sc[ok]=s[gy[ok],gx[ok]]
    P,sn=find(s,sig,fw=fw,th=12); 
    st=[]; 
    for q in [q for q in ms if q['img']==e['img']]:
        a=zs[q['k']]; b=clean(a); 
        if (np.isfinite(b).sum()<20000): print('  skip',q['k']); continue
        b=bgsub(b); sb=mad(b); Jb=np.array(q['J']); xb=np.array(q['xy']); 
        A=Jb@np.linalg.inv(J)   # sci offset px -> static offset px
        Pb,snb=find(b,sb,fw=4,th=12)
        # predicted positions of science sources in static
        pr=(P-xy)@A.T+xb; t=cKDTree(Pb); best=None
        dd=[]; 
        for k in range(len(pr)):
            for l in t.query_ball_point(pr[k],12): dd.append(Pb[l]-pr[k])
        dd=np.array(dd)
        if len(dd)<3: print('  no match',q['k']); continue
        n=[(np.hypot(*(dd-v).T)<1.5).sum() for v in dd]; v=dd[int(np.argmax(n))]; sel=np.hypot(*(dd-v).T)<1.5; sh=dd[sel].mean(0)
        # refine with fits
        pairs=[]
        for k in range(len(pr)):
            r=t.query_ball_point(pr[k]+sh,2.)
            if r and sn[k]>20: 
                f1=fitstar(s,*P[k],sig,e['gain'],fwg=fw); f2=fitstar(b,*Pb[r[0]],sb,1.5)
                if f1 and f2 and 1.5<abs(f1[0][3])<15 and 1.5<abs(f2[0][3])<15 and np.nanmax(s[int(P[k][1])-3:int(P[k][1])+4,int(P[k][0])-3:int(P[k][0])+4])<45000: pairs.append([*(f2[0][1:3]-((f1[0][1:3]-xy)@A.T+xb)),f1[0][0]/f2[0][0],abs(f2[0][3]),*f1[0][1:3]])
        pairs=np.array(pairs)
        if len(pairs)<3: print('  few pairs',q['k'],len(pairs)); fl=1.
        else:
            sh=np.median(pairs[:,:2],0); fl=np.median(pairs[:,2])
        rms=mad(pairs[:,0]) if len(pairs)>2 else np.nan
        off=np.stack([gx-xy[0],gy-xy[1]],-1)@A.T; px=off[...,0]+xb[0]+sh[0]; py=off[...,1]+xb[1]+sh[1]
        if len(pairs)>=7:   # affine refinement (robust)
            G=np.c_[np.ones(len(pairs)),(pairs[:,4]-xy[0])/200,(pairs[:,5]-xy[1])/200]; use=np.hypot(*(pairs[:,:2]-sh).T)<1.5; co=None
            for _ in range(4):
                if use.sum()<6: break
                co=np.linalg.lstsq(G[use],pairs[use,:2],rcond=None)[0]; rr=np.hypot(*(pairs[:,:2]-G@co).T); use=rr<max(.25,2.5*np.median(rr[use]))
            if co is not None:
                g1=(gx-xy[0])/200; g2=(gy-xy[1])/200
                px=off[...,0]+xb[0]+co[0,0]+co[1,0]*g1+co[2,0]*g2; py=off[...,1]+xb[1]+co[0,1]+co[1,1]*g1+co[2,1]*g2; rms=np.median(rr[use]); sh=co[0]
        nanb=~np.isfinite(b); r=nd.map_coordinates(np.nan_to_num(b),[py,px],order=3,cval=0.); mk=nd.map_coordinates(nanb.astype('f4'),[py,px],order=1,cval=1.)>.05
        r=np.where(mk,np.nan,r*fl); st.append(r)
        cov=np.isfinite(r[HW-40:HW+41,HW-40:HW+41]).mean()
        print('  ',q['k'],'shift',np.round(sh,2),'rms %.2f npair %d fluxscale %.3f sig %.1f cover near TNO %.2f'%(rms,len(pairs),fl,sb*fl,cov))
    st=np.array(st); nst=np.isfinite(st).sum(0); R=np.nanmedian(st,0); 
    D[e['img']]=(sc,R,nst); info.append(dict(img=e['img'],fw=float(fw),sig=float(sig)))
    np.savez('out/c16_%02d.npz'%i,sc=sc,R=R,nst=nst,fw=fw,sig=sig,xyc=xy-np.array([X-HW,Y-HW]),J=J)
    print(e['img'],'FWHM %.2f sig %.1f'%(fw,sig),'nst near TNO',np.unique(nst[HW-30:HW+31,HW-30:HW+31]))
