"""fast bilinear shift, numerically the same as scipy.ndimage.shift(order=1) for shifts within one pixel (edges aside)"""
import numpy as np
def sh(Z,s,order=1):
    dy,dx=s;out=Z.astype(np.float32,copy=False)
    for ax,d in((0,dy),(1,dx)):
        if d==0: continue
        o=np.zeros_like(out);k=1 if d>0 else -1;w=abs(d)
        a=[slice(None)]*2;b=[slice(None)]*2
        if k>0: a[ax]=slice(1,None);b[ax]=slice(None,-1)
        else: a[ax]=slice(None,-1);b[ax]=slice(1,None)
        o[tuple(a)]=(1-w)*out[tuple(a)]+w*out[tuple(b)];out=o
    return out
def npct(F,q):
    """nanpercentile along axis 0, linear interpolation, by sorting (NaN last)"""
    S=np.sort(F,0);n=np.isfinite(F).sum(0);p=np.maximum(n-1,0)*q/100.;i=np.floor(p).astype(int);j=np.minimum(i+1,np.maximum(n-1,0));a=np.take_along_axis(S,i[None],0)[0];b=np.take_along_axis(S,j[None],0)[0];return np.where(n>0,a+(b-a)*(p-i),np.nan)
