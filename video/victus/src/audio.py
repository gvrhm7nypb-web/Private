import numpy as np,soundfile as sf,json,subprocess as sp
from scipy.signal import butter,sosfilt,fftconvolve
R=44100;J=json.load(open('ev.json'));EV=J['EV'];LG=J['LG'];END=J['END'];n=int((END)*R);rng=np.random.default_rng(4)
SEG=[(0.04,6.08),(6.34,9.11),(12.60,17.26),(17.50,21.40),(21.64,23.40),(23.68,26.06),(26.40,31.16),(31.42,37.0),(37.28,39.10),(39.30,47.06),(57.94,62.58),(62.84,67.02),(67.14,68.42),(68.70,70.04)]
OS=[(0.04,6.08),(6.34,17.26)]+SEG[3:];SP=1.08
def S(s):
    o=0
    for a,b in OS:
        if s<=b:return o+max(0,s-a)/SP
        o+=(b-a)/SP
filt=lambda x,f,k,o=2:sosfilt(butter(o,np.array(f)/(R/2),k,output='sos'),x,axis=0)
# voice
V=np.zeros((n+R,2))
for i,(a,b) in enumerate(SEG):
    sp.run(['ffmpeg','-v','error','-y','-ss',str(max(0,a-.03)),'-t',str(b-a+.08),'-i','voc.wav','-af',f'atempo={SP}','-ar',str(R),'-ac','2','vp.wav'],check=True);x,_=sf.read('vp.wav');m=int(.012*R);x[:m]*=np.linspace(0,1,m)[:,None];x[-m*2:]*=np.linspace(1,0,m*2)[:,None];p=max(0,int((S(a)-.03/SP)*R));V[p:p+len(x)]+=x[:len(V)-p]
V=V[:n];sf.write('voice_cut.wav',V,R)
# music: original, 21 bars between the montage and the logo
M1=S(9.12);BAR=(LG-M1)/21;B=BAR/4;M=np.zeros((n+4*R,2));D=np.zeros_like(M)
def put(T,x,t,g=1,pan=0):
    p=int(t*R)
    if p<0:x=x[-p:];p=0
    x=x[:max(0,len(T)-p)];T[p:p+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4)*1.3;T[p:p+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)*1.3
tt=lambda d:np.arange(int(d*R))/R;hz=lambda m:440*2**((m-69)/12)
def kick():t=tt(.3);return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*34))))*np.exp(-t*13)
def clap():t=tt(.22);return filt(rng.standard_normal(len(t)),[900,5200],'band')*(np.exp(-t*26)+.6*np.exp(-abs(t-.012)*260))
def hat(d=.05):t=tt(d*3);return filt(rng.standard_normal(len(t)),8000,'high')*np.exp(-t/d)
def pluck(m,d=.5):t=tt(d);f=hz(m);return sum(np.sin(2*np.pi*f*k*t+k)*np.exp(-t*(5+4*k))/k for k in(1,2,3,4,5))*np.minimum(1,t*400)
def bass(m,d):t=tt(d);f=hz(m);return np.tanh(1.5*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)))*np.minimum(1,t*150)*np.minimum(1,(d-t)*40)
def pad(ch,d):
    t=tt(d);o=0
    for m in ch:
        for de in(-.06,.05):f=hz(m+de);o=o+sum(np.sin(2*np.pi*f*k*t+k*m)/k**1.6 for k in range(1,7))
    return o*np.minimum(1,t/.35)*np.minimum(1,(d-t)/.35)
CH=[([57,60,64,71],33),([53,57,60,67],29),([55,59,62,69],31),([52,55,59,64],28)];AR=[0,2,1,3,2,1,3,2]
b0=-5
for b in range(b0,21):
    t0=M1+b*BAR;ch,ro=CH[b%4]
    if t0+BAR<0:continue
    full=b>=0 and b not in(8,);br=b in(7,15)
    put(M,pad(ch,BAR+.2),t0,.020)
    for e in range(8):
        if b>=-2 or e%2==0:put(D,pluck(ch[AR[e]]+12,.45),t0+e*B/2,.045 if full else .03,.45*(-1)**e)
    if b>=-2:
        for q in range(4):
            if full or q%2==0:put(M,kick(),t0+q*B,.34 if full else .2)
    if full:
        for q in(1,3):put(M,clap(),t0+q*B,.13)
        for e in range(8):put(M,hat(.03 if e%2==0 else .055),t0+e*B/2,.035 if e%2 else .02,.2)
        for e,l in((.5,.4),(1.5,.4),(2.5,.9),(3.5,.4)):put(M,bass(ro+(12 if e==3.5 else 0),B*l),t0+e*B,.15)
        if br:
            for e in range(8):put(M,clap(),t0+3*B+e*B/8,.02+.012*e)
# logo: resolving chord and a soft hit
put(M,pad([57,64,69,72,76],END-LG+.4),LG,.030);put(M,kick(),LG,.42);put(M,bass(33,1.6)*np.exp(-tt(1.6)*2),LG,.2)
for i,m in enumerate([69,72,76,81,84,88]):put(D,pluck(m,1.4),LG+.3+i*.09,.06,(-1)**i*.5)
ir=np.stack([filt(rng.standard_normal(int(1.8*R)),[300,7000],'band')*np.exp(-tt(1.8)*3.6) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));wet=np.stack([fftconvolve(D[:,c]+.15*M[:,c],ir[:,c])[:len(M)] for c in(0,1)],1);M=(M+D+.38*wet)[:n]
# effects follow the picture
F=np.zeros((n+3*R,2))
def air(d,top):
    # soft breath of air: dark, slow in and out, no hiss
    x=filt(filt(rng.standard_normal(int(d*R)),[140,top],'band',1),top*1.2,'low',2);e=np.sin(np.pi*np.linspace(0,1,len(x)))**2;x*=e;return x/np.abs(x).max()
def soft(f,d=.35):t=tt(d);return np.sin(2*np.pi*f*t)*np.exp(-t*16)*np.minimum(1,t*120)+.3*np.sin(4*np.pi*f*t)*np.exp(-t*26)*np.minimum(1,t*120)
def sub(d=.5):t=tt(d);return np.sin(2*np.pi*(46*t+1.6*(1-np.exp(-t*14))))*np.exp(-t*7)*np.minimum(1,t*60)
j=0
for t,k,v in EV:
    t=max(t,0);j+=1;pn=.3*(-1)**j
    if k=='trans':put(F,air(1.1,750),t-.5,.045,0)
    elif k=='big':put(F,soft(330),t+.06,.045,pn);put(F,sub(),t+.06,.06)
    elif k=='count':
        for i in range(9):put(F,soft(520+25*i,.1),t+.85*(i/9)**1.6,.022)
        put(F,soft(660),t+.9,.05)
    elif k=='pill':put(F,soft(495),t+.16,.045,pn)
    elif k=='card':put(F,soft(392),t+.1,.04,pn)
    elif k=='logo':
        for i in range(10):put(F,soft(440*2**([0,3,7,10,12][i%5]/12),.4),LG+.42+i*.055,.035,.5*(-1)**i)
        put(F,sub(1.1),LG+.05,.14)
F=F[:n]
for a in(M,F):
    m=int(.45*R);a[-m:]*=np.linspace(1,0,m)[:,None]
sf.write('music.wav',M,R);sf.write('fx.wav',F,R);print('dur',END,'bpm',60/B,[round(float(20*np.log10(np.abs(x).max())),1) for x in(V,M,F)])
