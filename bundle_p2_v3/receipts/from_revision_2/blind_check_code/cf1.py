import numpy as np, json, collections
from scipy import ndimage as nd
z=np.load('data/static2016.npz'); m=json.loads(str(z['meta']))
d=collections.defaultdict(list)
for e in m: d[e['img']].append(e)
for k,v in d.items(): print(k,len(v),[(e['k'],e['o'],round(e['mjd'],1),e['filt'][:3],z[e['k']].shape,np.round(e['xy']).tolist()) for e in v])
c=np.load('data/cfht2016.npz'); cm=json.loads(str(c['meta']))
for i,e in enumerate(cm):
    s=c['im%02d'%i]; print(e['img'],s.shape,'xy',np.round(e['xy'],1),'med %.1f sd %.1f'%(np.nanmedian(s),1.4826*np.nanmedian(np.abs(s-np.nanmedian(s)))),'nan',np.isnan(s).sum(),'min/max',np.nanmin(s),np.nanmax(s))
