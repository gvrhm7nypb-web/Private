import numpy as np,json,cv2
from scipy.ndimage import median_filter,maximum_filter1d,minimum_filter1d,uniform_filter1d
d=np.load('masks.npz');K,Sx,M=d['k'],d['s'],d['m'].astype(np.float32)/255;F=json.load(open('face.json'));out=np.zeros_like(d['m'])
M=np.clip((M-.10)*1.8,0,1);b=[0]+[i for i in range(1,len(K)) if K[i]!=K[i-1]+1 or (Sx[i-1]<12.7<=Sx[i])]+[len(K)]
yy=np.arange(640,dtype=np.float32)[:,None]*3;before=[];after=[]
for a,e in zip(b,b[1:]):
    m=M[a:e];med=median_filter(m,size=(5,1,1),mode='nearest')
    cl=uniform_filter1d(maximum_filter1d(m,23,axis=0,mode='nearest'),13,axis=0,mode='nearest')
    for i in range(e-a):
        s=Sx[a+i];q=[f for f in F if f['a']-.06<=s<=f['b']+.06]
        if q:
            q=q[0];j=int(np.clip((s-q['a'])/.1,0,len(q['f'])-1));_,x,y,w=q['f'][j];z=np.clip((yy-(y+1.75*w))/(.5*w),0,1)
        else:z=np.zeros_like(yy)
        o=med[i]*(1-z)+np.maximum(med[i],cl[i])*z;out[a+i]=(o*255).astype(np.uint8)
    before.append(np.abs(np.diff(m,axis=0)).mean((1,2)));after.append(np.abs(np.diff(out[a:e].astype(np.float32)/255,axis=0)).mean((1,2)))
B,A=map(np.concatenate,(before,after));print('shots',len(b)-1,'mean',B.mean(),A.mean(),'p99',np.percentile(B,99),np.percentile(A,99),'max',B.max(),A.max())
np.savez('masks2.npz',k=K,s=Sx,m=out)
