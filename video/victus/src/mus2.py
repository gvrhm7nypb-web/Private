import soundfile as sf,numpy as np
from scipy.signal import stft,istft,butter,sosfiltfilt
from scipy.ndimage import uniform_filter1d as uf
m,r=sf.read('mus.wav');v,_=sf.read('voc.wav');n=min(len(m),len(v));m,v=m[:n],v[:n]
out=np.zeros_like(m);T=dict(nperseg=2048,noverlap=1536)
for c in(0,1):
    _,_,M=stft(m[:,c],r,**T);_,_,V=stft(v[:,c],r,**T)
    for L in(81,25):
        x=M*np.conj(V);C=uf(x.real,L,axis=1)+1j*uf(x.imag,L,axis=1);G=C/(uf(np.abs(V)**2,L,axis=1)+1e-10);M=M-G*V
    _,y=istft(M,r,**T);y=y[:n];out[:len(y),c]=y
s=butter(4,[300/(r/2),3400/(r/2)],'band',output='sos');h=r//50
a=sosfiltfilt(s,out.mean(1))[13*r:68*r];b=sosfiltfilt(s,v.mean(1))[13*r:68*r];e=lambda x:np.array([20*np.log10(x[i:i+h].std()+1e-5) for i in range(0,len(x)-h,h)])
A,B=e(a),e(b);g=B<-50;print('wave corr',np.corrcoef(a,b)[0,1],'env corr',np.corrcoef(A,B)[0,1],'pause/speech',np.median(A[g]),np.median(A[~g]))
sf.write('mus_clean.wav',out,r)
w=e(out.mean(1)[8*r:14*r]);print('8-14s by .1:',[round(w[i:i+5].mean()) for i in range(0,len(w),5)])
