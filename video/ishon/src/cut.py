import soundfile as sf,numpy as np,subprocess,json
subprocess.run('ffmpeg -v error -y -i v48.wav -af highpass=f=75,afftdn=nr=14:nf=-58:tn=1 den.wav',shell=True,check=True)
x,sr=sf.read('den.wav')
# (start,end,pause after)
seg=[(2.86,3.56,.20),(3.66,7.26,.38),(7.95,9.46,.22),(9.80,11.22,.28),(11.56,13.64,.22),(14.03,17.05,.42),(17.68,19.56,.16),(19.76,20.46,.22),(20.76,22.50,.20),(22.82,23.95,.5)]
o=[np.zeros(int(.12*sr))];m=[];n=len(o[0])
for a,b,g in seg:
    y=x[int(a*sr):int(b*sr)].copy();f=int(.018*sr);e=int(.05*sr);y[:f]*=np.linspace(0,1,f);y[-e:]*=np.linspace(1,0,e)
    m.append([a,b,round(n/sr,3),round((n+len(y))/sr,3)]);o+=[y,np.zeros(int(g*sr))];n+=len(y)+int(g*sr)
sf.write('cut.wav',np.concatenate(o),sr);json.dump(m,open('map.json','w'));print(m,n/sr)
