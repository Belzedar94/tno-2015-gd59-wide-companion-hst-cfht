import sys; sys.path.insert(0,'code'); from lib import *
for fn in ['cfht2016','cfht2015','cfht2023','decam2018']:
    z=np.load('data/%s.npz'%fn); m=json.loads(str(z['meta'])); print('##',fn)
    for i,e in enumerate(m):
        if fn=='cfht2023' and i%4: continue
        s=bgsub(clean(z['im%02d'%i])); sig=mad(s); o=seeing(s,sig,e['gain'])
        f=np.sort(o[:,0]) if len(o) else np.array([np.nan]); 
        fw=np.median(f[f>2.0][:max(3,len(f)//3)]) if len(o) else np.nan
        x,y=e['xy']; P,sn=find(s,sig,fw=fw if np.isfinite(fw) else 4,th=4); d=np.hypot(P[:,0]-x,P[:,1]-y); j=np.argsort(d)[:4]
        print(e['img'][:18],'sig %.1f nstar %d FWHM px %.2f (%.2f") list'%(sig,len(o),fw,fw*e['scale']),np.round(f[:8],1),'near:',[(round(P[k,0]-x,1),round(P[k,1]-y,1),round(sn[k],1)) for k in j if d[k]<25])
