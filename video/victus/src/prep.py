import sys,cv2,numpy as np
from tl import *
from seg1 import run
import onnxruntime as ort
part,parts=int(sys.argv[1]),int(sys.argv[2])
so=ort.SessionOptions();so.intra_op_num_threads=1;S=ort.InferenceSession('isnet.onnx',so);cv2.setNumThreads(1)
cap=cv2.VideoCapture("cfr.mp4");pos=-1
def mask(im):
    m=run(S,im,1024,.5,1.);H,Wd=m.shape
    b=(m>.35).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(b)
    if n>1:k=1+np.argmax(st[1:,4]);keep=cv2.dilate((l==k).astype(np.uint8),np.ones((9,9)));m=m*keep
    return np.clip((m-.08)/.8,0,1)
def read(i):
    global pos,cur
    while pos<i:
        ok,f=cap.read()
        if not ok:break
        cur=f;pos+=1
    return cur
def grade(x):
    x=x.astype(np.float32)/255;l=x.mean(2,keepdims=True);x=l+(x-l)*1.06;x=np.clip(x,0,1);x=x+.10*(x*x*(3-2*x)-x)*2;x*=np.array([1.05,1.0,.97],np.float32);return np.clip(x,0,1)
lo=N*part//parts;hi=N*(part+1)//parts;last=None;lastk=-9;st0=max(0,int(src(lo/FPS)*50)-2);cap.set(cv2.CAP_PROP_POS_FRAMES,st0);pos=st0-1
for k in range(lo,hi):
    s=src(k/FPS+1e-4);im=read(int(s*50))
    p=any(a<=s<b for a,b in PERSON)
    import os
    if os.path.exists(f'fr2/f{k:04d}.webp' if p else f'fr2/v{k:04d}.jpg') and (not p or os.path.exists(f'fr2/b{k:04d}.jpg')):continue
    big=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4);bl=cv2.GaussianBlur(big,(0,0),1.6);big=cv2.addWeighted(big,1.55,bl,-.55,0);g=grade(big)
    if p:
        pk=[i for i,(a,b) in enumerate(PERSON) if a<=s<b][0];shot=(pk,int(s>12.71))
        if last is None or k-lastk>=2 or shot!=lshot:
            m=mask(im);last=m;lastk=k;lshot=shot
        M=cv2.resize(last,(1080,1920),interpolation=cv2.INTER_CUBIC);M=np.clip(cv2.GaussianBlur(M,(0,0),1.2),0,1)
        cv2.imwrite(f'fr2/f{k:04d}.webp',np.dstack([(g*255).astype(np.uint8),(M*255).astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,93])
        b=cv2.GaussianBlur(cv2.resize(g,(540,960),interpolation=cv2.INTER_AREA),(0,0),2.2);l=(b@np.array([.114,.587,.299],np.float32))[...,None]
        duo=np.array([.15,.045,.015])*(1-l)+np.array([.98,.50,.16])*l;y=np.linspace(0,1,960)[:,None,None];k2=.62+.12*np.clip((y-.55)/.3,0,1);b=(duo*.86+b*.14)*k2
        cv2.imwrite(f'fr2/b{k:04d}.jpg',(np.clip(b,0,1)*255).astype(np.uint8),[1,92])
    else:
        l=(g@np.array([.114,.587,.299],np.float32))[...,None];x=g*.72+.28*(np.array([.12,.04,.01])*(1-l)+np.array([1.,.72,.45])*l)
        cv2.imwrite(f'fr2/v{k:04d}.jpg',(np.clip(x,0,1)*255).astype(np.uint8),[1,93])
print('ok',part)
