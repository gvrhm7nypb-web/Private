SP=1.08;FPS=30
SEG=[(0.04,6.08),(6.34,17.26),(17.50,21.40),(21.64,23.40),(23.68,26.06),(26.40,31.16),(31.42,37.0),(37.28,39.10),(39.30,47.06),(57.94,62.58),(62.84,67.02),(67.14,68.42),(68.70,70.04)]
TAIL=2.5
O=[];t=0
for a,b in SEG:O.append((t,a,b));t+=(b-a)/SP
VOICE=t;DUR=t+TAIL;N=int(DUR*FPS)
def src(t):
    for o,a,b in O:
        if t<o+(b-a)/SP:return a+(t-o)*SP
    return min(SEG[-1][1]+(t-VOICE)*SP,70.2)
def out(s):
    for o,a,b in O:
        if s<=b:return o+max(0,s-a)/SP
    return VOICE
PERSON=[(0,9.11),(12.70,15.70),(24.52,27.78),(37.62,39.08),(59.03,70.29)]
if __name__=='__main__':print('dur',DUR,'N',N,'voice',VOICE);print([round(o,2) for o,_,_ in O])
