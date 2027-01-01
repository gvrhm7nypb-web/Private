import sys,cv2,numpy as np,re
P,Q=int(sys.argv[1]),int(sys.argv[2]);d=np.load('masks2.npz');K,Sx,M=d['k'],d['s'],d['m'];lo,hi=len(K)*P//Q,len(K)*(P+1)//Q;cv2.setNumThreads(1)
src_=open('prep.py').read();exec(src_[src_.index('def grade'):src_.index('lo=N')])
cap=cv2.VideoCapture('cfr.mp4');i0=int(Sx[lo]*50);cap.set(cv2.CAP_PROP_POS_FRAMES,i0);pos=i0-1;cur=None
for i in range(lo,hi):
    t=int(Sx[i]*50)
    while pos<t:cur=cap.read()[1];pos+=1
    big=cv2.resize(cur,(1080,1920),interpolation=cv2.INTER_LANCZOS4);bl=cv2.GaussianBlur(big,(0,0),1.6);g=grade(cv2.addWeighted(big,1.55,bl,-.55,0))
    k=K[i];cv2.imwrite(f'fr3/g{k:04d}.jpg',(g*255).astype(np.uint8),[1,94])
    fine=cv2.imread(f'fr2/f{k:04d}.webp',-1)[...,3].astype(np.float32)/255;fine=np.clip((fine-.10)*1.8,0,1);low=cv2.resize(cv2.resize(fine,(360,640),interpolation=cv2.INTER_AREA),(1080,1920),interpolation=cv2.INTER_LINEAR)
    a=np.clip(fine+cv2.resize(M[i].astype(np.float32)/255,(1080,1920),interpolation=cv2.INTER_LINEAR)-low,0,1);a=cv2.resize(a,(720,1280),interpolation=cv2.INTER_AREA)
    o=np.full((1280,720,4),255,np.uint8);o[...,3]=(a*255).astype(np.uint8);cv2.imwrite(f'fr3/m{k:04d}.png',o,[cv2.IMWRITE_PNG_COMPRESSION,3])
print('ok',P)
