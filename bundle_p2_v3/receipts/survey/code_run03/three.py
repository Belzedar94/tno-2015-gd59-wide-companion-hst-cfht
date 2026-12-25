"""The three archive targets that run 03 missed, through the unchanged search (hwide.search) and the unchanged two-stage rule (stage2)"""
from stage2 import *
D=load('15648'); O={}
for n,L in D.items():
    r,M,S=search(L,thr=5.); T=r['T']; wt=weights(L,T); s1=[c for c in r['cand'] if stage1(c)]
    O[n]=dict(exposures=len(L),target_sn=r['pk'],target_found=r['pk']>=8,mag=r['mag'],sky_motion_px=r['bg'],peaks_above_5=len(r['cand']),top=[{k:c[k] for k in('dx','dy','r','sn','alt','det')} for c in r['cand'][:3]],stage1=len(s1),stage2=[stage2(L,T,S,wt,c) for c in s1])
json.dump(O,open('../data/three.json','w'),indent=1,default=float); print(json.dumps(O,default=float)[:3000])
