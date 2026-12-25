import numpy as np, json
from scipy import ndimage as nd
z=np.load('data/hst2020.npz'); m=json.loads(str(z['meta'])); sci=z['sci']; dq=z['dq']
for i,e in enumerate(m):
    s=sci[i]; good=(dq[i]&~(64|2048|1024|8192))==0
    bg=np.nanmedian(s[good]); sd=1.4826*np.nanmedian(np.abs(s[good]-bg))
    x,y=e['nom']; cd=np.array(e['cd']).reshape(2,2)
    X,Y=int(round(x)),int(round(y))
    sub=s[Y-12:Y+13,X-12:X+13]-bg
    sm=nd.uniform_filter(np.where(good,s-bg,0),3)[Y-12:Y+13,X-12:X+13]*9
    p=np.unravel_index(np.argmax(sm),sm.shape)
    print(e['obs'],e['filt'],'bg %.2f sd %.2f'%(bg,sd),'nom %.2f %.2f'%(x,y),'peak3x3 %.0f at dx %d dy %d'%(sm[p],p[1]-12,p[0]-12), 'dqvals',np.unique(dq[i][Y-6:Y+7,X-6:X+7]))
    # sky position pixel of fixed star reference: pixel of the crval+offset
    # TNO sky pos vs crv
    dE=(e['ra']-e['crv'][0])*np.cos(np.radians(e['dec'])); dN=e['dec']-e['crv'][1]
    pix=np.linalg.solve(cd,[dE,dN])+np.array(e['crp'])-1-np.array([e['x0'],e['y0']])
    print('   linear nom',pix, 'scale',np.sqrt(abs(np.linalg.det(cd)))*3600)
print(np.unique(dq,return_counts=True))
