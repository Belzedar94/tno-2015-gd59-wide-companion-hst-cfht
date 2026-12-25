import sys; sys.path.insert(0,'code'); from maps import *
import warnings; warnings.filterwarnings('ignore')
z=np.load('data/cfht2016.npz'); m=json.loads(str(z['meta'])); g=np.arange(-38,38.01,.1); use=[0,1,2,3,4,6,7,8,9,10]; FF=[];SS=[];mjd=[]; FR=[]
ref=[]
for i in use:
    q=np.load('out/d16_%02d.npz'%i); D,var=q['D'].copy(),q['var']; fw=float(q['fw']); c=q['c']; J=q['J']
    # subtract the TNO itself
    yy,xx=np.mgrid[:D.shape[0],:D.shape[1]]; D-= float(q['f'])*moffat(xx-c[0],yy-c[1],fw)
    D[q['M']>12*float(q['sd'])]=np.nan
    F,S=fluxmap(D,var,fw); r=10**(.4*(m[i]['zp']-27.35)); f,s=grid(F,S,c,J,g); FF.append(f/r); SS.append(s/r); ref.append(float(q['f'])/r); mjd.append(m[i]['mjd'])
FF=np.array(FF); SS=np.array(SS); ref=np.array(ref); er=[float(np.load('out/d16_%02d.npz'%i)['ef']) for i in use]; w=1/np.array(er)**2; T=(ref*w).sum()/w.sum(); print('TNO ref flux',T,np.round(ref))
FF/=T; SS/=T
# rescale each frame's noise empirically
E,N=np.meshgrid(g,g); R=np.hypot(E,N)
for k in range(len(use)):
    q=np.isfinite(FF[k])&(R>6); sc=mad((FF[k]/SS[k])[q]); SS[k]*=max(sc,.9); print(m[use[k]]['img'],'noise scale %.2f ratio sigma per frame %.3f'%(sc,np.nanmedian(SS[k][R<5])),'cover r<5 %.2f'%np.isfinite(FF[k][R<5]).mean())
med,e,nk=combine(FF,SS); sn=med/e; q=(R>6)&np.isfinite(sn); print('stack S/N scale %.2f'%mad(sn[q]),'sigma ratio r<5 %.3f'%np.nanmedian(e[R<5])); sn/=mad(sn[q]); sn[nk<5]=np.nan
np.savez('out/map16.npz',sn=sn,med=med,e=e,nk=nk,g=g,FF=FF,SS=SS,mjd=mjd)
for a,b in peaks(sn,g,th=2.7)[:12]:
    print(' E %5.1f N %5.1f r %.2f S/N %.2f ratio %.3f+-%.3f nk %d frames S/N'%(g[b],g[a],R[a,b],sn[a,b],med[a,b],e[a,b],nk[a,b]),np.round(FF[:,a,b]/SS[:,a,b],1))
o=far(sn,g); print('empty annuli',len(o),'max distribution: median %.2f 90%% %.2f 95%% %.2f max'%tuple(np.percentile(o,[50,90,95])),np.round(np.sort(o)[-8:],2)); mx=np.nanmax(np.where((R>1.2)&(R<5),sn,np.nan)); print('zone max %.2f FAP (count) %d/%d'%(mx,(o>=mx).sum(),len(o)))
