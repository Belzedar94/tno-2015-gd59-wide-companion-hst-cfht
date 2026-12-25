import numpy as np
from scipy import ndimage as nd
c=np.load('out/hst_cen.npz'); fl=c['fl']; 
rt=np.array([fl[:4].mean()]*4+[fl[4:].mean()]*4); ref=rt/rt.max()   # TNO colour weights
def comb(F,V,idx,ck=3.5):
    F=F[idx]; V=V[idx]; r=rt[idx][:,None,None]
    f=F/r; v=V/r   # flux ratio to the TNO (mean flux per filter)
    ok=np.isfinite(f)
    med=np.nanmedian(np.where(ok,f,np.nan),0)
    vm=np.nanmedian(np.where(ok,v,np.nan),0)
    # reject high/low vs median. guard with source term
    for _ in range(2):
        ok&=np.abs(f-med)<ck*np.sqrt(v**2+(0.12*np.abs(med))**2)
        w=np.where(ok,1/v**2,0); 
        med=np.where(w.sum(0)>0,np.nansum(np.where(ok,f,0)*w,0)/np.maximum(w.sum(0),1e-12),np.nan)
    return med,1/np.sqrt(np.maximum(w.sum(0),1e-12)),ok.sum(0)
if __name__=='__main__':
  import warnings; warnings.filterwarnings('ignore')
  for mode in ['tno','sky','det']:
    z=np.load('out/hst_map_%s.npz'%mode); F,V,g=z['F'],z['V'],z['g']; GE,GN=np.meshgrid(g,g); R=np.hypot(GE,GN)
    out={}
    for nm,idx in [('606',np.arange(4)),('814',np.arange(4,8)),('all',np.arange(8))]:
        out[nm]=comb(F,V,idx)
    med,e,nk=out['all']; sn=med/e
    # empirical noise scale
    q=(R>0.6)&(R<5.2)&np.isfinite(sn)&(nk>=6)
    k=1.4826*np.median(np.abs(sn[q]-np.median(sn[q]))); 
    sn=np.where((nk>=5),(sn-np.median(sn[q]))/k,0)
    pk=(nd.maximum_filter(np.nan_to_num(sn),9)==sn)&(R<5.2)&(sn>4.0)
    print('==',mode,'robust scale of S/N %.2f'%k,'npeaks>4:',pk.sum())
    j=np.argwhere(pk); j=j[np.argsort(-sn[pk])][:22]
    for a,b in j:
        r6,r8=out['606'][0][a,b]/out['606'][1][a,b]/k,out['814'][0][a,b]/out['814'][1][a,b]/k
        print(' E %6.2f N %6.2f r %4.2f SN %5.1f ratio %.3f+-%.3f nk %d SN606 %5.1f SN814 %5.1f r606 %.3f r814 %.3f | frames S/N'%(g[b],g[a],R[a,b],sn[a,b],med[a,b],e[a,b]*k,nk[a,b],r6,r8,out['606'][0][a,b],out['814'][0][a,b]),np.round(F[:,a,b]/V[:,a,b],1))
    np.savez('out/hst_comb_%s.npz'%mode,sn=sn,med=med,e=e*k,nk=nk,g=g,r6=out['606'][0],r8=out['814'][0])
