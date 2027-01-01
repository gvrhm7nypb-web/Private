import sys;sys.path.insert(0,'cv4')
import cv2,json,numpy as np
from tl import *
c=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml');cap=cv2.VideoCapture('cfr.mp4');i=-1;raw={}
SH=[(0,9.11),(12.71,15.69),(24.53,27.77),(37.63,39.07),(59.05,70.28)]
while True:
    if not cap.grab():break
    i+=1;s=i/50
    k=[j for j,(a,b) in enumerate(SH) if a<=s<=b]
    if not k or i%5:continue
    im=cv2.cvtColor(cap.retrieve()[1],cv2.COLOR_BGR2GRAY);im=cv2.resize(im,(360,640))
    d=c.detectMultiScale(im,1.08,5,minSize=(50,50),maxSize=(150,150))
    d=[q for q in d if 110<q[1]+q[3]/2<330 and 90<q[0]+q[2]/2<270]
    if len(d):q=max(d,key=lambda q:q[2]);raw.setdefault(k[0],[]).append((s,(q[0]+q[2]/2)*3,(q[1]+q[3]/2)*3,q[2]*3.))
out={}
for k,v in raw.items():
    v=np.array(v);T=v[:,0]
    f=[]
    for s in np.arange(SH[k][0],SH[k][1]+.02,.1):
        w=abs(T-s);idx=np.argsort(w)[:9];f.append([float(s)]+[float(np.median(v[idx,j])) for j in(1,2,3)])
    out[k]=dict(a=SH[k][0],b=SH[k][1],f=f);print(k,len(v),[[round(x) for x in q[1:]] for q in f[::12]])
json.dump(list(out.values()),open('face.json','w'))
