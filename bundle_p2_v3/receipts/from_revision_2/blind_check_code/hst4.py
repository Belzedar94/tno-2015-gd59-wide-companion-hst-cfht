# per-frame test of the co-moving HST candidate: free position fits, motion model comparison, PSF shape, neighbours
import numpy as np, json
from scipy.optimize import least_squares
import runpy,sys,io,contextlib
z=np.load('data/hst2020.npz'); m=json.loads(str(z['meta'])); dq=z['dq']; sci=z['sci']
c=np.load('out/hst_cen.npz'); cen,fl,sd=c['cen'],c['fl'],c['sd']; n=8
from scipy import ndimage as nd
CD=np.array([np.array(e['cd']).reshape(2,2)*3600 for e in m]); bad=(dq&(4|16|32|1))!=0
S=[.976]*4+[.854]*4
im=[]
for i in range(n):
    s=sci[i]; g=~bad[i]; im.append(s-nd.median_filter(np.where(g,s,np.median(s[g])),41))
def gp(dx,dy,s): return np.exp(-(dx**2+dy**2)/2/s**2)/(2*np.pi*s**2)
c0=np.array([-2.22,-1.02])
np.set_printoptions(linewidth=200,precision=0,suppress=True)
ra=np.array([e['ra'] for e in m]); de=np.array([e['dec'] for e in m]); mot=np.c_[(ra-ra.mean())*np.cos(np.radians(de.mean())),de-de.mean()]*3600
det=np.array([[e['x0'],e['y0']] for e in m]); dc=cen+det; ddet=np.array([CD[i]@(dc[i]-dc.mean(0)) for i in range(n)])
rows=[]
for i in range(n):
    p=cen[i]+np.linalg.solve(CD[i],c0); X,Y=np.rint(p).astype(int); r=4
    st=im[i][Y-r:Y+r+1,X-r:X+r+1]; b=bad[i][Y-r:Y+r+1,X-r:X+r+1]
    print(m[i]['obs'],m[i]['filt'],'pix',np.array2string(p,precision=2),'(E/W cols)'); print(np.where(b,np.nan,st)[::-1])
    r=3; yy,xx=np.mgrid[Y-r:Y+r+1,X-r:X+r+1]; d=im[i][Y-r:Y+r+1,X-r:X+r+1]; g=~bad[i][Y-r:Y+r+1,X-r:X+r+1]; w=1/np.sqrt(sd[i]**2+np.clip(d,0,None))
    f=lambda q:((q[0]*gp(xx-q[1],yy-q[2],S[i])-d)*w)[g]
    q=least_squares(f,[80,p[0],p[1]],loss='soft_l1')
    J=np.linalg.inv(q.jac.T@q.jac); off=CD[i]@(q.x[1:]-cen[i]); eo=np.sqrt(np.diag(CD[i]@J[1:,1:]@CD[i].T))
    rows.append([*off,*eo,q.x[0],np.sqrt(J[0,0]),q.x[0]/fl[i]])
    print('   fit off E,N %.3f %.3f +- %.3f %.3f flux %.0f+-%.0f ratio %.3f'%tuple(rows[-1]))
R=np.array(rows); use=np.array([0,1,2,3,4,5,6,7])
def chi(model,sel):
    t=R[sel,:2]-model[sel]; w=1/(R[sel,2:4]**2+.006**2); mu=(t*w).sum(0)/w.sum(0); return ((t-mu)**2*w).sum(),mu,1/np.sqrt(w.sum(0))
for sel in [use,use[1:]]:
    print('frames',sel)
    for nm,md in [('TNO',np.zeros((n,2))),('sky',-mot),('detector',-ddet)]:
        x,mu,e=chi(md,sel); print('  fixed in %-8s chi2 %.1f / %d dof  mean'%(nm,x,2*len(sel)-2),np.array2string(mu,precision=3),np.array2string(e,precision=3))
    # free drift
    t=np.array([e['mjd'] for e in m])[sel]; t=(t-t.mean())*24
    for k in (0,1):
        w=1/(R[sel,2+k]**2+.006**2); y=R[sel,k]; tm=(t*w).sum()/w.sum(); s=((t-tm)*y*w).sum()/((t-tm)**2*w).sum(); print('  drift %s %.3f +- %.3f arcsec/h (sky-fixed would be %.3f)'%('EN'[k],s,1/np.sqrt(((t-tm)**2*w).sum()),-np.polyfit(t,mot[sel][:,k],1)[0]))
print('dither E,N',np.array2string(ddet,precision=3))
for a,b in [(0,4),(4,8)]:
    w=1/R[a:b,5]**2; f=(R[a:b,4]*w).sum()/w.sum(); print('flux',f,1/np.sqrt(w.sum()),'TNO',fl[a:b].mean(),'ratio %.3f +- %.3f'%(f/fl[a:b].mean(),1/np.sqrt(w.sum())/fl[a:b].mean()))
