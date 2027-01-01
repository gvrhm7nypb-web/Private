# low-res masks of every person frame -> one array
import cv2,numpy as np,sys
from tl import *
from multiprocessing import Pool
def f(k):
    s=src(k/FPS+1e-4)
    if not any(a<=s<b for a,b in PERSON):return None
    im=cv2.imread(f'fr2/f{k:04d}.webp',-1)
    return None if im is None else (k,s,cv2.resize(im[...,3],(360,640),interpolation=cv2.INTER_AREA))
if __name__=='__main__':
    cv2.setNumThreads(1)
    with Pool(4) as p:r=[x for x in p.map(f,range(N),8) if x]
    np.savez('masks.npz',k=[x[0] for x in r],s=[x[1] for x in r],m=np.stack([x[2] for x in r]));print(len(r))
