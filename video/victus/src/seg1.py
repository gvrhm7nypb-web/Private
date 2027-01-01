import onnxruntime as o,cv2,numpy as np,time
def mk(p):
    so=o.SessionOptions();so.intra_op_num_threads=4;return o.InferenceSession(p,so)
def run(s,im,n,mean,std):
    x=cv2.resize(im[...,::-1],(n,n),interpolation=cv2.INTER_AREA).astype(np.float32);x/=max(x.max(),1e-6);x=((x-mean)/std).transpose(2,0,1)[None].astype(np.float32)
    y=s.run(None,{s.get_inputs()[0].name:x})[0][0,0];y=(y-y.min())/(y.max()-y.min()+1e-6);return cv2.resize(y,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_LINEAR)
if __name__=='__main__':
    a,b=mk('u2net_human_seg.onnx'),mk('isnet.onnx');R=[]
    for i in range(6):
        im=cv2.imread(f's{i}.png');t=time.time();m=run(a,im,320,np.array([.485,.456,.406]),np.array([.229,.224,.225]));t1=time.time();n=run(b,im,1024,.5,1.);t2=time.time();print(round(t1-t,2),round(t2-t1,2))
        bg=np.array([200,60,20.]);f=lambda q:(im*q[...,None]+bg*(1-q[...,None])).astype(np.uint8);R.append(np.vstack([cv2.resize(z,(300,533)) for z in(im,f(m),f(n))]))
    cv2.imwrite('segt.jpg',np.hstack(R))
