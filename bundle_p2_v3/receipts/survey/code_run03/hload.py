import json,glob,numpy as np,os
def load(pr,names=None):
    O={}
    for f in sorted(glob.glob(f'../stamps/{pr}/*.npz')):
        z=np.load(f);m=json.loads(str(z['meta']))
        if names and m['n'] not in names: continue
        m['sci']=z['sci'];m['dq']=z['dq'];O.setdefault(m['n'],[]).append(m)
    for v in O.values(): v.sort(key=lambda m:m['mjd'])
    return O
