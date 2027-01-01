# original ambient bed: Bb minor, slow pads over a held F. usage: music.py out.wav
import numpy as np,wave,sys
sr=48000;D=23.7;N=int(sr*D);rng=np.random.default_rng(7);O=np.zeros((N+sr*6,2))
f=lambda m:440*2**((m-69)/12)
def add(x,t,p=0,g=1):
    i=int(t*sr);n=min(len(x),len(O)-i);O[i:i+n,0]+=x[:n]*g*np.cos((p+1)*np.pi/4);O[i:i+n,1]+=x[:n]*g*np.sin((p+1)*np.pi/4)
def pad(m,d,p,g):
    t=np.arange(int(d*sr))/sr;e=np.minimum(1,t/1.6)*np.minimum(1,(d-t)/1.8);e=np.clip(e,0,1)**1.3
    for dt,pp in((-.05,-.6),(.04,.6),(0,0)):
        w=2*np.pi*f(m+dt)*t+rng.random()*6+.3*np.sin(2*np.pi*.17*t+pp);x=np.sin(w)+.32*np.sin(2*w)+.14*np.sin(3*w)+.05*np.sin(4*w);add(x*e*(1+.12*np.sin(2*np.pi*.23*t+pp)),d0,p+pp*.6,g)
def piano(m,t0,g,p):
    t=np.arange(int(3.5*sr))/sr;x=sum(np.sin(2*np.pi*f(m)*k*(1+.0004*k*k)*t)*np.exp(-(1.1+.7*k)*t)/k**1.7 for k in range(1,6));add(x*np.minimum(1,t/.008),t0,p,g)
CH=[(34,[53,58,61,65]),(30,[53,58,61,66]),(37,[53,56,61,68]),(32,[53,58,60,68]),(30,[53,58,61,66])]
for i,(b,c) in enumerate(CH):
    d0=max(0,i*4.8-.9) if i else -0.0;d=6.6
    for j,m in enumerate(c):pad(m,d,(-.5,.4,-.2,.5)[j],.055)
    t=np.arange(int(d*sr))/sr;e=np.clip(np.minimum(t/1.2,(d-t)/1.8),0,1);add((np.sin(2*np.pi*f(b)*t)+.35*np.sin(4*np.pi*f(b)*t))*e,d0,0,.13)
for t,m in((.1,77),(1.3,73),(2.7,72),(4.85,70),(6.1,73),(7.3,77),(8.3,80),(9.2,77),(10.7,73),(12.1,75),(14.0,77),(15.2,73),(16.1,82),(17.1,80),(17.7,77),(19.0,73),(20.4,70),(21.3,77)):piano(m,t,.075,rng.uniform(-.4,.4))
def band(n,a,b):
    X=np.fft.rfft(rng.normal(size=n));q=np.fft.rfftfreq(n,1/sr);return np.fft.irfft(X*np.exp(-(np.log((q+1)/np.sqrt(a*b))/np.log(b/a)*1.6)**2),n)
air=band(N,500,3000);O[:N]+=air[:,None]/air.std()*.0045
for T in(1.9,4.85,6.62,8.3,10.62,14.02,16.1,17.68):
    n=int(.8*sr);x=band(n,300,2500);x/=x.std();t=np.arange(n)/sr;add(x*np.where(t<.45,(t/.45)**3,np.exp(-(t-.45)*11)),T-.45,0,.022)
    t=np.arange(int(1.4*sr))/sr;add(np.sin(2*np.pi*(42*t+2.2*(1-np.exp(-14*t))))*np.exp(-3.4*t),T,0,.20)
# tap and chime on the follow button
n=int(.03*sr);x=band(n,1200,5000);add(x/x.std()*np.exp(-np.arange(n)/sr*200),21.8,.2,.05)
piano(82,21.86,.10,.2);piano(89,21.97,.09,.3)
# reverb
L=int(2.8*sr);e=np.exp(-np.arange(L)/sr*2.1);M=len(O)+L;wet=np.zeros((M,2))
for ch in(0,1):
    ir=band(L,250,3500)*e;ir/=np.sqrt((ir**2).sum());wet[:,ch]=np.fft.irfft(np.fft.rfft(O[:,ch],M)*np.fft.rfft(ir,M),M)
x=(O*.75+wet[:len(O)]*.5)[:N];t=np.arange(N)/sr;x*=(np.clip(t/.25,0,1)*np.clip((D-t)/1.3,0,1))[:,None];x*=.8/abs(x).max()
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((x*32767).astype('<i2').tobytes())
