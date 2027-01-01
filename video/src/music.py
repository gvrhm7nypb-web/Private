import numpy as np, wave
sr=48000;N=sr*10;rng=np.random.default_rng(4);L=np.zeros(N+sr*3);R=L.copy()
def add(x,t,g=1,pan=0):
    i=int(t*sr);n=min(len(x),len(L)-i);L[i:i+n]+=x[:n]*g*(1-max(0,pan));R[i:i+n]+=x[:n]*g*(1+min(0,pan))
def tt(d):return np.arange(int(d*sr))/sr
def f(m):return 440*2**((m-69)/12)
def lp(x,fc):
    X=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/sr);return np.fft.irfft(X/(1+(q/fc)**4),len(x))
def hp(x,fc):return x-lp(x,fc)
def ep(m,d):
    t=tt(d);w=f(m);return np.sin(2*np.pi*w*t+1.3*np.exp(-5*t)*np.sin(2*np.pi*w*2*t))*np.exp(-1.6*t)*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.05)
def kick():
    t=tt(.35);return np.sin(2*np.pi*(48*t+ (90/28)*(1-np.exp(-28*t))))*np.exp(-9*t)
def snare():
    t=tt(.25);return .6*hp(rng.normal(size=len(t)),1500)*np.exp(-20*t)+.5*np.sin(2*np.pi*190*t)*np.exp(-25*t)
def hat():
    t=tt(.07);return hp(rng.normal(size=len(t)),7000)*np.exp(-60*t)
b=.625
ch=[([53,57,60,64],41),([52,55,59,62],40),([50,57,60,65],38),([48,55,59,64],36)]
for i,(c,ba) in enumerate(ch):
    T=i*2.5
    for st,d in ((0,1.5),(1.5*b,.9),(2.5*b,1.0)):
        for j,m in enumerate(c): add(ep(m+12,d),T+st+j*.008,.085,(-.35,.35,-.15,.15)[j])
    for st,d in ((0,.8),(1.5*b,.35),(2.5*b,.7)):
        t=tt(d);add(np.tanh(1.6*np.sin(2*np.pi*f(ba)*t))*np.exp(-2*t)*np.minimum(1,(d-t)/.03),T+st,.2)
    if i>0:
        for k in (0,1.5,2.5) : add(kick(),T+k*b,.55)
        for k in (1,3): add(snare(),T+k*b,.17)
        for k in range(8): add(hat(),T+k*b/2+(.03 if k%2 else 0),.05 if k%2 else .08,.3)
for k,m in enumerate((76,79,81,84,83,79)): add(ep(m,.6),5+k*b*.5,.07,.2)
for k,m in enumerate((76,79,84)): add(ep(m,1.2),7.5+k*b*.5,.07,-.2)
# milk pour, whooshes, ceramic clinks, typing, send chime
t=tt(2.3);add(lp(hp(rng.normal(size=len(t)),350),1500)*np.sin(np.pi*t/2.3)*(1+.3*np.sin(2*np.pi*9*t)),.05,.12)
def whoosh(T):
    t=tt(.6);add(lp(hp(rng.normal(size=len(t)),500),3500)*np.sin(np.pi*t/.6)**2,T,.16)
for T in (1.7,4.65,7.2): whoosh(T)
t=tt(.7);cl=sum(np.sin(2*np.pi*q*t)*np.exp(-d*t) for q,d in((2350,9),(3810,13),(5630,18)));add(cl,5.02,.07);add(cl,7.55,.045)
for i in range(13): add(hp(rng.normal(size=900),2500)*np.exp(-np.arange(900)/150),8.4+i*.05,.05)
for k,m in enumerate((84,91)): add(ep(m,.6),9.14+k*.08,.13)
x=np.stack([L[:N],R[:N]],1);fd=int(.45*sr);x[-fd:]*=np.linspace(1,0,fd)[:,None]**1.3
x=np.tanh(x*1.5);x*=.85/abs(x).max()
w=wave.open('m.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((x*32767).astype('<i2').tobytes())
