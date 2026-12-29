# Original ambient lullaby, synthesised from scratch (no samples)
import numpy as np, wave, sys
SEED=int(sys.argv[1]) if len(sys.argv)>1 else 7
TR=[0,2,-2,3,-3,5][SEED%6]
sr=48000; D=30; N=sr*D; t=np.arange(N)/sr
rng=np.random.default_rng(SEED)
L=np.zeros(N+sr*4); R=np.zeros(N+sr*4)
f=lambda m:440*2**((m+TR-69)/12)
def add(sig,at,pan):
    i=int(at*sr); n=min(len(sig),len(L)-i); L[i:i+n]+=sig[:n]*np.cos(pan*np.pi/2); R[i:i+n]+=sig[:n]*np.sin(pan*np.pi/2)
def pad(m,at,d,a):
    x=np.arange(int(d*sr))/sr; e=np.clip(x/1.4,0,1)*np.clip((d-x)/1.6,0,1); e=e*e*(3-2*e)
    for c,p in((-.05,.25),(.05,.75)):
        g=f(m+c); add(a*e*(np.sin(2*np.pi*g*x)+.28*np.sin(4*np.pi*g*x)+.08*np.sin(6*np.pi*g*x)),at,p)
def key(m,at,a,p):
    x=np.arange(int(3.2*sr))/sr; g=f(m); e=np.minimum(x/.008,1)*np.exp(-x*1.7)
    s=a*e*(np.sin(2*np.pi*g*x)+.35*np.exp(-x*3)*np.sin(4*np.pi*g*x)+.12*np.exp(-x*7)*np.sin(2*np.pi*3.01*g*x)); add(s,at,p); add(s*.28,at+.5625,1-p); add(s*.12,at+1.125,p)
ch=[(45,[57,60,64,71]),(41,[57,60,64,67]),(48,[55,59,64,67]),(43,[55,59,62,69]),(45,[57,60,64,71]),(41,[57,60,64,69]),(48,[55,60,64,67])]
mel=[[(0,76),(1.5,71),(3,72)],[(0,69),(2,72),(3,67)],[(.5,71),(2,67),(3.25,64)],[(0,69),(1.5,74),(3,71)],[(0,72),(2,71),(3,64)],[(0,69),(1.5,72),(3,76)],[(0,79),(1.5,76),(2.5,72)]]
for i,(b,c) in enumerate(ch):
    at=i*4.4
    if at>=D: break
    pad(b,at,5.4,.10); [pad(m,at,5.4,.045) for m in c]
    for q,m in mel[i]: key(m,at+q*1.1,.15,.35+.3*rng.random())
L=L[:N];R=R[:N]; env=np.clip(t/.25,0,1)*np.clip((D-t)/2.2,0,1)
s=np.stack([L,R],1)*env[:,None]; s=np.tanh(s*1.1); s*=.7/np.abs(s).max()
with wave.open('public/raw.wav','wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((s*32767).astype('<i2').tobytes())
