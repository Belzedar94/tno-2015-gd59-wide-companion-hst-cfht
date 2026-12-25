"""hwide.py <prop> : co-moving companions of tracked TNOs, all exposures aligned on the target. data/wide_<prop>.json"""
from hload import *
import sys,warnings,time;warnings.filterwarnings('ignore')
from scipy.ndimage import gaussian_filter,maximum_filter
from hfast import sh,npct
N=321;C0=160;Yg,Xg=np.mgrid[-C0:C0+1,-C0:C0+1];RR=np.hypot(Xg,Yg)
BAD=4|16|32|256|512|8192|4096
ZP=lambda m:-2.5*np.log10(m['photflam'])-21.10-5*np.log10(m['photplam'])+18.6921
def cent(a,x,y,s=1.6,n=25):
    H,W=a.shape
    for _ in range(n):
        ix,iy=int(round(x)),int(round(y))
        if not(8<=ix<W-8 and 8<=iy<H-8): return x,y
        q=a[iy-7:iy+8,ix-7:ix+8];Y,X=np.mgrid[iy-7:iy+8,ix-7:ix+8];w=np.exp(-((X-x)**2+(Y-y)**2)/(2*s*s))*q;S=w.sum()
        if not S>0: return x,y
        x+=np.clip(2*(w*(X-x)).sum()/S,-1,1);y+=np.clip(2*(w*(Y-y)).sum()/S,-1,1)
    return x,y
def prep(L):
    for m in L:
        a=m['sci'].astype(np.float32);w=(m['dq']&BAD)==0;s=np.median(a[w]) if w.sum()>100 else np.median(a);m['sky']=float(s);g=1.4826*np.median(abs(a[w]-s));m['sg']=float(max(g,1e-3));m['im']=np.where(w,a-s,0).astype(np.float32);m['w']=w
    return L
def place(m,x,y,pad=C0):
    """frame resampled so that (x,y) is the centre of a 321 grid; returns image, weight"""
    H,W=m['im'].shape;ix,iy=int(round(x)),int(round(y));Z=np.zeros((N,N),np.float32);V=np.zeros((N,N),np.float32);x0,y0=ix-C0,iy-C0;a,b=max(0,x0),min(W,x0+N);c,d=max(0,y0),min(H,y0+N)
    if a<b and c<d: Z[c-y0:d-y0,a-x0:b-x0]=m['im'][c:d,a:b];V[c-y0:d-y0,a-x0:b-x0]=m['w'][c:d,a:b]
    s=(iy-y,ix-x);return sh(Z,s,order=1),sh(V,s,order=1)
def find(L,V=None,R=45):
    """target position common to all frames relative to the nominal pixel"""
    G=[]
    for m in L:
        Z,W=place(m,*m['nom']);G.append(gaussian_filter(Z,1.0)/m['sg']/np.sqrt(1/(4*np.pi)))
    b=int(R)+1;G=np.sort(np.array(G)[:,C0-b:C0+b+1,C0-b:C0+b+1],0);k=max(0,(len(L)-1)//3);g=np.where(RR[C0-b:C0+b+1,C0-b:C0+b+1]<R,G[k],0);i=np.unravel_index(g.argmax(),g.shape);pk=float(g[i]);return i[1]-b,i[0]-b,pk
def aim(L):
    dx,dy,pk=find(L)
    if pk<8: dx,dy,pk=find(L,R=140)
    T=[]
    for m in L: T.append(cent(m['im'],m['nom'][0]+dx,m['nom'][1]+dy))
    off=np.array([(t[0]-m['nom'][0],t[1]-m['nom'][1]) for t,m in zip(T,L)]);md=np.median(off,0);bad=np.hypot(*(off-md).T)>2.5
    # expected offset from a linear drift is small; frames hit by a cosmic ray take the median
    return [((m['nom'][0]+md[0],m['nom'][1]+md[1]) if b else t) for t,m,b in zip(T,L,bad)],pk,off,bad
def halo(Z,W):
    r=RR.astype(int);out=Z.copy();pr=[]
    for j in range(0,45):
        k=(r==j)&(W>.9);pr.append(np.median(Z[k]) if k.sum()>4 else 0)
    pr=np.array(pr);pr[30:]=0;return Z-np.interp(RR,np.arange(45)+.5,pr,right=0)
def maps(L,T,sm=.95,inj=None):
    S=[];
    for j,(m,t) in enumerate(zip(L,T)):
        if m['sg']<=0: continue
        Z,W=place(m,*t);Z=halo(Z,W)
        g=gaussian_filter(np.where(W>.99,Z,0),sm);v=gaussian_filter((W>.99).astype(np.float32),sm);g=g/np.maximum(v,.35);q=g[::3,::3][(RR[::3,::3]>40)&(v[::3,::3]>.9)];n=1.4826*np.median(abs(q-np.median(q))) if len(q)>50 else 1e9
        s=(g-np.median(q))/n if len(q)>50 else np.zeros_like(g);s[v<.5]=np.nan;S.append(s.astype(np.float32))
    return np.array(S)
def comb(S,wt):
    """noise-weighted mean of per-frame S/N with one-sided rejection of cosmic rays; wt = expected S/N per frame for a companion of the target colour"""
    wt=np.array(wt)/np.sqrt(np.mean(np.square(wt)));F=S/wt[:,None,None];lo=npct(F,30);k=np.isfinite(S)&(S-wt[:,None,None]*np.maximum(lo,0)<3.2+.35*wt[:,None,None]*np.maximum(lo,0));A=np.where(k,S*wt[:,None,None],0).sum(0);B=np.where(k,wt[:,None,None]**2,0).sum(0);return A/np.sqrt(np.maximum(B,1e-6)),k.sum(0),A/np.maximum(B,1e-6)
def skyrel(L,T):
    """pixel displacement, relative to the target, of a source fixed on the sky"""
    P=[]
    for m,t in zip(L,T):
        cd=np.array(m['cd']).reshape(2,2);d=cd@np.array([t[0]+m['x0']-(m['crp'][0]-1),t[1]+m['y0']-(m['crp'][1]-1)]);P.append((m['crv'][0]+d[0]/np.cos(np.radians(m['crv'][1])),m['crv'][1]+d[1]))
    P=np.array(P);v=(P-P[0]);v[:,0]=((v[:,0]+180)%360-180)*np.cos(np.radians(P[0,1]));return np.array([np.linalg.solve(np.array(m['cd']).reshape(2,2),-q) for m,q in zip(L,v)]),P
def samp(S,j,x,y):
    """bilinear S/N of frame j at offset (x,y) from the target"""
    x=x+C0;y=y+C0;i,k=int(np.floor(x)),int(np.floor(y))
    if not(0<=i<N-1 and 0<=k<N-1): return np.nan
    a,b=x-i,y-k;return (1-a)*(1-b)*S[j,k,i]+a*(1-b)*S[j,k,i+1]+(1-a)*b*S[j,k+1,i]+a*b*S[j,k+1,i+1]
def drift(S,wt,rel,dx,dy,al=np.arange(-1.,2.01,.1),h=2.5):
    """best summed S/N of a source at offset + alpha*(rel - mean rel), robust to single-frame cosmic rays. returns curve over alpha"""
    wt=np.array(wt)/np.sqrt(np.mean(np.square(wt)));R=rel-rel.mean(0);g=np.arange(-h,h+.01,.5);out=[]
    for a in al:
        b=(-9,0,0)
        for u in g:
            for v in g:
                s=np.array([samp(S,j,dx+u+a*R[j,0],dy+v+a*R[j,1]) for j in range(len(S))]);k=np.isfinite(s)
                if k.sum()<max(2,.6*len(S)): continue
                r=s[k]/wt[k];m=np.median(r);q=np.minimum(s[k],m*wt[k]+2.);t=(q*wt[k]).sum()/np.sqrt((wt[k]**2).sum())
                if t>b[0]: b=(t,dx+u,dy+v)
        out.append(b)
    return al,np.array(out)
def detrel(L,T):
    """displacement relative to the target of something fixed on the detector"""
    P=np.array([(t[0]+m['x0'],t[1]+m['y0']) for m,t in zip(L,T)]);return -(P-P[0])
def search(L,thr=5.,rmin=5,shift=None):
    prep(L);T,pk,off,bad=aim(L)
    if shift is not None: T=[(t[0]+u[0],t[1]+u[1]) for t,u in zip(T,shift(L,T))]
    sc=np.sqrt(abs(np.linalg.det(np.array(L[0]['cd']).reshape(2,2))))*3600
    fl=[]
    for m,t in zip(L,T):
        Z,W=place(m,*t);fl.append(float(Z[RR<4].sum()*1.12/m['exp']))
    r={}
    for f in {m['filt'] for m in L}: r[f]=np.median([q for q,m in zip(fl,L) if m['filt']==f])
    wt=[max(r[m['filt']],1e-3)*m['exp']/m['sg'] for m in L];S=maps(L,T);M,n,A=comb(S,wt);rel,P=skyrel(L,T);bgm=float(np.hypot(*(rel-rel.mean(0)).T).max())
    q_=(RR>45)&(RR<150)&(n>=.75*len(S));ns=max(.9,1.4826*np.median(abs(M[q_]-np.median(M[q_]))) if q_.sum()>500 else 9.);q=(M==maximum_filter(M,7))&(RR>rmin)&(RR<150)&(M/ns>thr)&(n>=max(2,.6*len(S)))
    tp=A[C0-1:C0+2,C0-1:C0+2].max()+0;o=[]
    peak=[gaussian_filter(place(m,*t)[0],.95)[C0,C0] for m,t in zip(L,T)]
    c_=np.nanmedian([p/m['sg'] for p,m in zip(peak,L)])
    for y,x in zip(*np.where(q)):
        s=S[:,y,x];dx,dy=int(Xg[y,x]),int(Yg[y,x])
        # fixed-on-sky alternative: same source followed along the background track, best over reference frame
        alt=0
        for ref in range(len(S)):
            v=[];
            for j in range(len(S)):
                p=np.array([dx,dy])-rel[ref]+rel[j];X_,Y_=int(round(p[0]))+C0,int(round(p[1]))+C0
                if 1<=X_<N-1 and 1<=Y_<N-1: v.append(np.nanmax(S[j,Y_-1:Y_+2,X_-1:X_+2]))
            v=np.array(v);v=v[np.isfinite(v)]
            if len(v)>=max(2,.6*len(S)): alt=max(alt,float(np.minimum(v,2.5*np.median(v)+3).sum()/np.sqrt(len(v))))
        dr=detrel(L,T)
        det=0
        for ref in range(len(S)):
            v=[];
            for j in range(len(S)):
                p=np.array([dx,dy])-dr[ref]+dr[j];X_,Y_=int(round(p[0]))+C0,int(round(p[1]))+C0
                if 1<=X_<N-1 and 1<=Y_<N-1: v.append(np.nanmax(S[j,Y_-1:Y_+2,X_-1:X_+2]))
            v=np.array(v);v=v[np.isfinite(v)]
            if len(v)>=max(2,.6*len(S)): det=max(det,float(np.minimum(v,2.5*np.median(v)+3).sum()/np.sqrt(len(v))))
        o.append(dict(det=det,dx=dx,dy=dy,r=float(np.hypot(dx,dy)*sc),sn=float(M[y,x]/ns),alt=alt,s=np.round(np.nan_to_num(s),1).tolist(),n=int(n[y,x])))
    o.sort(key=lambda z:-z['sn']);mag={f:float(ZP([m for m in L if m['filt']==f][0])-2.5*np.log10(max(r[f],1e-3))) for f in r}
    return dict(n=L[0]['n'],nf=len(L),pk=pk,bad=int(bad.sum()),mag=mag,bg=bgm,cand=o,ns=float(ns),off=np.round(np.median(off,0),1).tolist(),T=T),M/ns,S
if __name__=='__main__':
    pr=sys.argv[1];O=json.load(open('../data/samp.json'));D=load(pr);R=[];t=time.time()
    for n,L in D.items():
        r,M,S=search(L);r['bin']=O[n]['bin'];r.pop('T');R.append(r)
    json.dump(R,open(f'../data/wide_{pr}.json','w'),default=float);print(len(R),'objects',round(time.time()-t))
    for r in sorted(R,key=lambda r:-(r['cand'][0]['sn'] if r['cand'] else 0)):
        if r['cand']: print(('* ' if r['bin'] else '  ')+r['n'],{k:round(v,1) for k,v in r['mag'].items()},'pk%.0f bg%.0f'%(r['pk'],r['bg']),[(c['dx'],c['dy'],'%.2f"'%c['r'],'sn%.1f alt%.1f'%(c['sn'],c['alt'])) for c in r['cand'][:3]])
