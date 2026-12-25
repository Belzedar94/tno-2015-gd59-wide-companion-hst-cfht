"""Versions, and a short calculation whose last digits show whether this machine rounds like the one that sealed the numbers"""
import hashlib, platform
import numpy as np
import scipy
from scipy.ndimage import map_coordinates, spline_filter
from scipy.signal import fftconvolve


def versions():
    from importlib.metadata import version
    return dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, matplotlib=version('matplotlib'))


def digits():
    r = np.random.default_rng(12345)
    a, x = r.normal(size=(60, 60)), r.uniform(.1, 9, 5000)
    f = a.astype(np.float32)
    L = [a @ a.T, f @ f.T, np.linalg.solve(a, a[0]), np.linalg.eigh(a @ a.T)[0], np.exp(-x), np.log(x), np.sin(x), np.cos(x), np.arctan2(x, x[::-1]), x**2.5, np.cbrt(x), np.sinh(x), np.hypot(x, x[::-1]), np.einsum('ij,jk->ik', a, a), np.exp(-x.astype(np.float32)), np.sin(x.astype(np.float32)),
         fftconvolve(f, f[:9, :9], mode='same'), map_coordinates(spline_filter(f, order=3, output=np.float32), [x * 5, x[::-1] * 5], order=3, prefilter=False), np.array([x.sum(), x.std(), np.median(x), (x * x).mean()])]
    return hashlib.sha256(b''.join(np.ascontiguousarray(q).tobytes() for q in L)).hexdigest()


def here():
    return dict(versions=versions(), digits_sha256=digits())
