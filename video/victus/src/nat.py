import sys,os,cv2,numpy as np
from tl import *
P,Q=int(sys.argv[1]),int(sys.argv[2]);cv2.setNumThreads(1)
s_=open('prep.py').read();exec(s_[s_.index('def grade'):s_.index('lo=N')])
lo,hi=N*P//Q,N*(P+1)//Q;cap=cv2.VideoCapture('cfr.mp4');i0=int(src(lo/FPS+1e-4)*50);cap.set(cv2.CAP_PROP_POS_FRAMES,i0);pos=i0-1;cur=None
for k in range(lo,hi):
    if os.path.exists(f'fr3/g{k:04d}.jpg'):continue
    t=int(src(k/FPS+1e-4)*50)
    while pos<t:
        ok,f=cap.read();pos+=1
        if ok:cur=f
    big=cv2.resize(cur,(1080,1920),interpolation=cv2.INTER_LANCZOS4);bl=cv2.GaussianBlur(big,(0,0),1.6);g=grade(cv2.addWeighted(big,1.55,bl,-.55,0))
    cv2.imwrite(f'fr3/g{k:04d}.jpg',(g*255).astype(np.uint8),[1,94])
