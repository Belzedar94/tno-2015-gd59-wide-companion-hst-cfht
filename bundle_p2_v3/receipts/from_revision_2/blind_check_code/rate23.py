# 2023: relative-rate scan at the candidate, leave-one-out, and halves; 2016 leave-one-out
import sys; sys.path.insert(0,'code'); from maps import *
import warnings; warnings.filterwarnings('ignore')
for fn,c0,lab in [('out/map23.npz',(-.53,-1.87),'2023 A'),('out/map23b.npz',(-.53,-1.87),'2023 B'),('out/map16.npz',(-3.13,.64),'2016'),('out/map18.npz',(-2.98,.09),'2018')]:
    z=np.load(fn); F,S,g,mj=z['FF'],z['SS'],z['g'],z['mjd']; med,e,nk=combine(F,S); sc=mad((med/e)[np.isfinite(med)]); t=(mj-mj.mean())*24
    def at(F,S,E,N,idx):
        f=[];s=[]
        for k in idx:
            y=(N[k]-g[0])/.1;x=(E[k]-g[0])/.1; f.append(nd.map_coordinates(np.nan_to_num(F[k]),[[y],[x]],order=1)[0]); s.append(nd.map_coordinates(np.nan_to_num(S[k],nan=9e9),[[y],[x]],order=1)[0])
        m,ee,_=combine(np.array(f)[:,None],np.array(s)[:,None]); return m[0],m[0]/ee[0]/sc
    n=len(F); al=np.arange(n); E=np.full(n,c0[0]);N=np.full(n,c0[1]); full=at(F,S,E,N,al); loo=[at(F,S,E,N,np.delete(al,k))[1] for k in al]; print(lab,'ratio %.3f S/N %.2f'%full,'leave-one-out S/N min %.2f max %.2f'%(min(loo),max(loo)))
    if lab.startswith('2023'):
        print('  groups',[tuple(np.round(at(F,S,E,N,np.arange(a,b)),2)) for a,b in ((0,11),(11,22),(22,27))])
        # fast vectorised scan with frame 19 left out (hot event), plain weighted mean
        v=np.arange(-3,3.01,.2); use=np.array([k for k in range(n) if k!=19]); num=np.zeros((len(v),len(v)));den=np.zeros_like(num); VE,VN=np.meshgrid(v,v)
        for k in use:
            y=(c0[1]+VN*t[k]-g[0])/.1; x=(c0[0]+VE*t[k]-g[0])/.1; f=nd.map_coordinates(np.nan_to_num(F[k]),[y,x],order=1); s_=nd.map_coordinates(np.nan_to_num(S[k],nan=9e9),[y,x],order=1); w=np.where((s_<1)&(np.abs(f)<3.5*s_),1/s_**2,0); num+=f*w; den+=w
        q=num/np.sqrt(den)/sc; a,b=np.unravel_index(np.argmax(q),q.shape); h=np.where(q**2>q.max()**2-1); js=np.argmin(abs(v+.86)); ks=np.argmin(abs(v-2.55)); print('  rate scan ("/h): best E %.1f N %.1f S/N %.2f; at zero %.2f; at sky-fixed rate %.2f; 1-sigma range E %.1f..%.1f N %.1f..%.1f'%(v[b],v[a],q[a,b],q[15,15],q[js,ks],v[h[1]].min(),v[h[1]].max(),v[h[0]].min(),v[h[0]].max()))
