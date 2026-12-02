import numpy as np, wave
SR=44100; D=15.0; N=int(SR*D)
out=np.zeros(N); rng=np.random.default_rng(7)
def add(sig,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(sig)); out[i:j]+=sig[:j-i]*g
def env(n,a=0.002,d=0.2):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def kick(g=1):
    n=int(0.35*SR); t=np.arange(n)/SR; f=45+110*np.exp(-t*30)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.001,0.12)*g
def thud():  # machine press: low kick + metallic clank
    n=int(0.6*SR); t=np.arange(n)/SR
    k=np.sin(2*np.pi*np.cumsum(38+140*np.exp(-t*25))/SR)*env(n,0.001,0.22)
    m=sum(np.sin(2*np.pi*f*t+rng.random()*6) for f in (523,811,1247,1733))*env(n,0.001,0.08)*0.18
    nz=rng.standard_normal(n)*env(n,0.0005,0.02)*0.35
    return k+m+nz
def tap():  # cardboard tap: band noise
    n=int(0.12*SR); x=rng.standard_normal(n); x=np.convolve(x,np.ones(6)/6,'same')
    return x*env(n,0.0005,0.025)*0.6
def hat():
    n=int(0.05*SR); x=rng.standard_normal(n); x=x-np.convolve(x,np.ones(3)/3,'same')
    return x*env(n,0.0003,0.012)*0.25
def whoosh(dur=0.35):
    n=int(dur*SR); x=rng.standard_normal(n); out_=np.zeros(n); a=0.0
    cut=np.linspace(0.02,0.35,n)
    for i in range(n): a+= cut[i]*(x[i]-a); out_[i]=a
    shape=np.sin(np.linspace(0,np.pi,n))**2
    return out_*shape*1.6
def pop():
    n=int(0.09*SR); t=np.arange(n)/SR; f=900*np.exp(-t*25)+300
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.001,0.03)*0.55
def tick(f=2400):
    n=int(0.03*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*f*t)*env(n,0.0005,0.008)*0.3
def ding():
    n=int(1.2*SR); t=np.arange(n)/SR
    return sum(a*np.sin(2*np.pi*f*t) for f,a in ((1568,.5),(2093,.35),(3136,.2)))*env(n,0.002,0.35)*0.5
def riser(dur):
    n=int(dur*SR); t=np.arange(n)/SR; f=200+1200*(t/dur)**2
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*0.08*(t/dur); x=rng.standard_normal(n)*0.05*(t/dur)**2
    return s+x
# Hook: tension (ticking clock + riser)
for b in np.arange(0,1.5,0.25): add(tick(1800),b,0.8)
add(riser(1.45),0.05)
# Beat from 1.5 to 12.0
bt=0.5
for b in np.arange(1.5,12.0,bt):
    add(kick(),b,0.9)
    add(tap(),b+bt/2,0.9)
    for h in (b+bt/4,b+3*bt/4): add(hat(),h)
# Cuts: whoosh lands on the cut, then machine thud
for c in (1.5,3.0,4.5,6.0,7.5,9.5,12.0):
    w=whoosh(); add(w,c-len(w)/SR+0.02,0.7); add(thud(),c,1.0)
for c in (3.0,4.5,6.0,7.5): add(pop(),c+0.14,1.0)
add(pop(),1.62,0.8)
# counter ticks then ding
for i,tt in enumerate(np.linspace(9.6,11.0,22)): add(tick(1500+i*60),tt,0.9)
add(ding(),11.1,0.9)
# end card
add(pop(),12.62,1.0); add(ding(),12.62,0.4)
for b in np.arange(12.0,14.5,1.0): add(kick(0.6),b,0.7)
# master
out=np.tanh(out*1.4)
fade=np.ones(N); fade[-int(0.6*SR):]=np.linspace(1,0,int(0.6*SR)); out*=fade
out/=np.max(np.abs(out))*1.05
st=np.stack([out,out],1)
w=wave.open('sfx.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st*32767).astype(np.int16).tobytes()); w.close()
