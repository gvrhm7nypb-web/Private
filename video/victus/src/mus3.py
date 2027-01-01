import soundfile as sf,numpy as np
m,r=sf.read('mus_clean.wav');D=1640/30;n=int(D*r);o=int(.95*r);m=m[o:o+n];t=np.arange(n)/r
g=np.interp(t,[0,.3,8.0,8.1,11.4,11.6,11.9,12.1,51.9,52.5,53.4,D-.05],[0,0,0,-5.5,-5.5,-12,-12,0,0,4,4,4]);f=np.interp(t,[0,.25,D-1.3,D-.03],[0,1,1,0])
sf.write('mus_fit.wav',m*(10**(g/20)*f)[:,None],r)
