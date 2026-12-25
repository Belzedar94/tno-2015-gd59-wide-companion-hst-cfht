# CFHT 2015 R band, no static reference available: raw frames, robust combination, same false-alarm test
import sys; sys.path.insert(0,'code'); from maps import *
import warnings; warnings.filterwarnings('ignore')
z=np.load('data/cfht2015.npz'); m=json.loads(str(z['meta'])); g=np.arange(-30,30.01,.1); F=[];S=[];fw=[];mj=[]; FL=[];EF=[]; E,N=np.meshgrid(g,g); R=np.hypot(E,N)
def star_fwhm(o):
    o=o[(o[:,0]>2.)&(o[:,0]<12)&(o[:,4]<30)]; f=np.sort(o[:,0]); cnt=[((f>=a)&(f<a*1.09)).sum() for a in f]; a=f[int(np.argmax(cnt))]; return np.median(f[(f>=a)&(f<a*1.09)])
tmp=[]
for i,e in enumerate(m):
    if e['img'][:7] in ('1815239','1815249','1820120'): continue   # star on top or TNO not seen
    s=bgsub(clean(z['im%02d'%i])); sig=mad(s); f=star_fwhm(seeing(s,sig,e['gain'])); x,y=e['xy']; sm=nd.gaussian_filter(np.nan_to_num(s),f/2.355); X,Y=np.rint([x,y]).astype(int); w=sm[Y-3:Y+4,X-3:X+4]; p=np.unravel_index(np.argmax(w),w.shape); r=fitstar(s,X-3+p[1],Y-3+p[0],sig,e['gain'],fw=f)
    if r is None: print(e['img'],'no fit'); continue
    tmp.append((i,s,sig,f,r)); q=10**(.4*(e['zp']-26.25)); FL.append(r[0][0]/q); EF.append(r[1][0]/q); print(e['img'],round(e['mjd'],2),'FWHM %.2f"'%(f*.187),'off px',np.round(r[0][1:3]-np.array([x,y]),2),'flux %.0f+-%.0f'%(FL[-1],EF[-1]))
FL=np.array(FL);EF=np.array(EF);T=np.median(FL); print('T',T)
for (i,s,sig,f,r) in tmp:
    e=m[i]; q=10**(.4*(e['zp']-26.25)); yy,xx=np.mgrid[:s.shape[0],:s.shape[1]]; d=s-r[0][0]*moffat(xx-r[0][1],yy-r[0][2],f); smo=nd.gaussian_filter(np.nan_to_num(d),f/2.355); ns=sig/np.sqrt(4*np.pi)/(f/2.355); d[nd.binary_dilation(smo>6*ns,iterations=3)]=np.nan   # sources brighter than about half the TNO masked
    a,b=fluxmap(d,np.full(d.shape,sig**2,'f4'),f); a,b=grid(a,b,r[0][1:3],np.array(e['J']),g); a/=T*q;b/=T*q; k=np.isfinite(a)&(R>6); b*=mad((a/b)[k]); F.append(a);S.append(b);fw.append(f);mj.append(e['mjd'])
F=np.array(F);S=np.array(S); med,ee,nk=combine(F,S,ck=3.); sn=med/ee; sc=mad(sn[(R>6)&np.isfinite(sn)]); sn/=sc; sn[nk<6]=np.nan; np.savez('out/map15.npz',FF=F,SS=S,g=g,mjd=mj,fw=fw); print('scale %.2f sigma ratio %.3f'%(sc,np.nanmedian(ee[R<5])*sc)); np.set_printoptions(linewidth=200)
for a,b in peaks(sn,g,th=2.3)[:6]: print(' E %5.1f N %5.1f r %.2f S/N %.2f ratio %.3f nk %d'%(g[b],g[a],R[a,b],sn[a,b],med[a,b],nk[a,b]),np.round(F[:,a,b]/S[:,a,b],1))
o=far(sn,g); print('far median %.2f 95%% %.2f max %.2f n %d'%(*np.percentile(o,[50,95]),o.max(),len(o)))
b=np.hypot(E+2.97,N-1.05)<.5; a=np.nanargmax(np.where(b,sn,np.nan)); print('near predicted (-2.97,1.05): S/N %.2f at %.1f %.1f ratio %.3f nk %d'%(sn.flat[a],E.flat[a],N.flat[a],med.flat[a],nk.flat[a]))
# chance that a random 0.5" circle holds a peak that strong
mx=nd.maximum_filter(np.nan_to_num(sn),footprint=np.hypot(*np.mgrid[-5:6,-5:6])<=5); k=(R>7)&(R<27); print('  chance of >= that in a random 0.5" circle %.3f'%(mx[k]>=sn.flat[a]).mean())
for fn,c,lab in [('out/map18.npz',(-2.92,-.21),'2018')]:
    z=np.load(fn); med,ee,nk=combine(z['FF'],z['SS']); sn=med/ee; sn/=mad(sn[(R>6)&np.isfinite(sn)]); b=np.hypot(E-c[0],N-c[1])<.5; v=np.nanmax(np.where(b,sn,np.nan)); mx=nd.maximum_filter(np.nan_to_num(sn),footprint=np.hypot(*np.mgrid[-5:6,-5:6])<=5); print(lab,'near predicted',c,'S/N %.2f chance %.4f'%(v,(mx[k]>=v).mean()))
