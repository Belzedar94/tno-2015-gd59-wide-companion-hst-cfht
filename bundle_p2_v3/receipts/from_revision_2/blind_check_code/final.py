import sys; sys.path.insert(0,'code'); from maps import *; import json
import warnings; warnings.filterwarnings('ignore')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
# 1 HST false alarms: fake motion tracks (rotated copies of the true sky motion), per-frame coherence statistic = 2nd lowest frame S/N
z=np.load('out/hst_map_tno.npz'); F,V,g=z['F'],z['V'],z['g']; q=np.nan_to_num(F/V,nan=0.); m=json.loads(str(np.load('data/hst2020.npz')['meta'])); ra=np.array([e['ra'] for e in m]);de=np.array([e['dec'] for e in m]); mot=np.c_[(ra-ra.mean())*np.cos(np.radians(de.mean())),de-de.mean()]*3600
E,N=np.meshgrid(g,g); R=np.hypot(E,N); st=np.sort(q,0)[1]; a=np.nanargmax(np.where((R>1.2)&(R<5),st,-9)); print('HST TNO frame: best 2nd-lowest frame S/N %.2f at E %.2f N %.2f'%(st.flat[a],E.flat[a],N.flat[a]))
o=[]
for th in np.arange(30,331,20):
    c,s=np.cos(np.radians(th)),np.sin(np.radians(th)); mr=mot@np.array([[c,s],[-s,c]]); d=np.stack([nd.shift(q[k],(-(mr[k,1]-mot[k,1]*0)/.02,-(mr[k,0])/.02),order=0,cval=0) for k in range(8)]); s2=np.sort(d,0)[1]; w=np.where((R>1.2)&(R<4.6),s2,-9); b=np.argmax(w); o.append((round(float(w.flat[b]),2),round(float(E.flat[b]),2),round(float(N.flat[b]),2)))
print('  same statistic on fake tracks:',[x[0] for x in o]); 
w=np.where((R>1.2)&(R<5)&(np.hypot(E+2.22,N+1.02)>.25),st,-9); b=np.argmax(w); print('  next best in TNO frame %.2f at %.2f %.2f'%(w.flat[b],E.flat[b],N.flat[b]))
# 2 rate errors in 2023, fine, position free
for fn in ['out/map23.npz','out/map23b.npz']:
    z=np.load(fn); F,S,g2,mj=z['FF'],z['SS'],z['g'],z['mjd']; med,e,nk=combine(F,S); sc=mad((med/e)[np.isfinite(med)]); t=(mj-mj.mean())*24; v=np.arange(-.4,.41,.04); p=np.arange(-.3,.31,.1); VE,VN,PE,PN=np.meshgrid(v,v,p,p,indexing='ij'); num=0;den=0
    for k in range(27):
        if k==19: continue
        y=(-1.87+PN+VN*t[k]-g2[0])/.1;x=(-.53+PE+VE*t[k]-g2[0])/.1; f=nd.map_coordinates(np.nan_to_num(F[k]),[y,x],order=1); s_=nd.map_coordinates(np.nan_to_num(S[k],nan=9e9),[y,x],order=1); w=np.where(s_<1,1/s_**2,0); num=num+f*w; den=den+w
    qq=(num/np.sqrt(den)/sc).max((2,3)); a,b=np.unravel_index(np.argmax(qq),qq.shape); h=np.where(qq**2>qq.max()**2-1); print(fn,'best rate E %.2f N %.2f S/N %.2f; 1 sigma E %.2f..%.2f N %.2f..%.2f; at zero %.2f'%(v[a],v[b],qq[a,b],v[h[0]].min(),v[h[0]].max(),v[h[1]].min(),v[h[1]].max(),qq[10,10]))
# 3 2015 leave one out
z=np.load('out/map15.npz'); F,S,g2=z['FF'],z['SS'],z['g']; med,e,nk=combine(F,S,ck=3.); sc=mad((med/e)[np.isfinite(med)]); j,i=int(round((1.0+30)/.1)),int(round((-3.1+30)/.1)); print('2015 leave-one-out S/N',[round(float((lambda r:r[0]/r[1]/sc)(combine(F[np.arange(10)!=k][:,j-1:j+2,i-1:i+2],S[np.arange(10)!=k][:,j-1:j+2,i-1:i+2],ck=3.))[1,1]),2) for k in range(10)])
# 4 picture
fig,ax=plt.subplots(2,3,figsize=(13,9)); h=np.load('out/hst_comb_tno.npz'); hs=np.load('out/hst_comb_sky.npz')
P=[('2015 CFHT R','out/map15.npz',3.),('2016 CFHT','out/map16.npz',3.5),('2018 DECam','out/map18.npz',3.5),('2023 CFHT (B)','out/map23b.npz',3.5)]
for (l,fn,ck),x in zip(P,[ax[0,0],ax[0,1],ax[0,2],ax[1,1]]):
    z=np.load(fn); med,e,nk=combine(z['FF'],z['SS'],ck=ck); sn=med/e; sn/=mad(sn[np.isfinite(sn)]); G=z['g']; x.imshow(sn,origin='lower',extent=[G[0]-.05,G[-1]+.05]*2,vmin=-4,vmax=6,cmap='gray_r'); x.set_title(l+' TNO removed')
for x,d,l in [(ax[1,0],h,'2020 HST TNO frame'),(ax[1,2],hs,'2020 HST sky frame')]: x.imshow(d['sn'],origin='lower',extent=[-5.41,5.41]*2,vmin=-4,vmax=10,cmap='gray_r'); x.set_title(l)
for x in ax.flat:
    x.set_xlim(6,-6); x.set_ylim(-6,6); x.plot(0,0,'r+')
    for rr in (1.2,5): x.add_patch(plt.Circle((0,0),rr,fill=False,color='r',lw=.4))
plt.tight_layout(); plt.savefig('out/stacks.png',dpi=65)
