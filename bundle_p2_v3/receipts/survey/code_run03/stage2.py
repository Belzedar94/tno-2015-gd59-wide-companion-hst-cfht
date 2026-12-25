"""two-stage decision rule used for real data, for injections and for the null alike.
stage 1 (fast maps, hwide.search): S/N >= 7, separation >= 0.6 arcsec, sky-fixed S/N <= 0.8 of the co-moving one, lower quartile of single-frame S/N > 0.4
stage 2 (robust drift scan, median-capped): co-moving S/N >= 8, both the sky-fixed and the detector-fixed alternative <= 0.6 of it, sky motion above 4 px, target itself found at S/N 8 or more, at least 5 frames (or 60 per cent) above 2 sigma"""
from hwide import *
def stage1(c):
    s=np.sort(c['s']);return c['sn']>=7 and c['r']>=.6 and c['alt']<=.8*c['sn'] and s[max(1,len(s)//4)]>.4
def weights(L,T):
    fl=[float(place(m,*t)[0][RR<4].sum()*1.12/m['exp']) for m,t in zip(L,T)];r={f:np.median([q for q,m in zip(fl,L) if m['filt']==f]) for f in {m['filt'] for m in L}};return [max(r[m['filt']],1e-3)*m['exp']/m['sg'] for m in L]
def stage2(L,T,S,wt,c):
    rs,_=skyrel(L,T);rd=detrel(L,T);ms,md=[float(np.hypot(*(r-r.mean(0)).T).max()) for r in(rs,rd)];a,o=drift(S,wt,rs,c['dx'],c['dy'],al=[0.,1.]);_,p=drift(S,wt,rd,c['dx'],c['dy'],al=[1.]);x,y=o[0][1],o[0][2];s=np.array([samp(S,j,x,y) for j in range(len(S))]);k=int((s>2).sum())
    ok=o[0][0]>=8 and ms>4 and o[1][0]<=.6*o[0][0] and p[0][0]<=.6*o[0][0] and k>=min(5,.6*len(S));return dict(s0=float(o[0][0]),sky=float(o[1][0]),det=float(p[0][0]),ms=ms,md=md,n2=k,x=float(x),y=float(y),ok=bool(ok))
if __name__=='__main__':
    pr=sys.argv[1];R=json.load(open(f'../data/wide_{pr}.json'));N1={n for n,r in R.items() if r.get('pk',0)>=8 and any(stage1(c) for c in r['cand'])};print(len(R),'objects;',len(N1),'with stage 1 candidates');out={};t0=time.time()
    for n in sorted(N1):
        L=prep(load(pr,{n})[n]);T=[tuple(q) for q in R[n]['T']];S=maps(L,T);wt=weights(L,T);out[n]=[dict(c,**stage2(L,T,S,wt,c)) for c in R[n]['cand'] if stage1(c)][:6]
    json.dump(out,open(f'../data/stage2_{pr}.json','w'),default=float);print(round(time.time()-t0),'s')
    for n,k in sorted(out.items(),key=lambda q:-max([c['s0'] for c in q[1] if c['ok']] or [0])):
        for c in k:
            if c['ok'] or c['s0']>7: print('PASS' if c['ok'] else '    ','*' if R[n]['bin'] else ' ',n,'%.2f"'%c['r'],(c['dx'],c['dy']),'co-moving %.1f sky %.1f (%.0f px) det %.1f (%.0f px) frames>2s %d of %d'%(c['s0'],c['sky'],c['ms'],c['det'],c['md'],c['n2'],R[n]['nf']))
