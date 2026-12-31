"""All music and sfx are synthesised here from scratch. Original compositions."""
import numpy as np, os, subprocess, sys
from scipy.signal import fftconvolve, butter, sosfilt
SR=32000; OUT=os.path.join(os.path.dirname(__file__),'../assets/audio'); os.makedirs(OUT,exist_ok=True); rng=np.random.default_rng(17)
f=lambda m:440*2**((m-69)/12)
def filt(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'highpass',fs=SR,output='sos'),x)
    if hi: x=sosfilt(butter(o,hi,'lowpass',fs=SR,output='sos'),x)
    return x
def env(n,a,d,s=0,r=0): t=np.arange(n)/SR; return np.minimum(t/max(a,1e-4),1)*np.exp(-t/d)
def pluck(m,dur=2.5,bright=.5,dec=.996):
    n=int(dur*SR); p=max(2,int(SR/f(m))); b=filt(rng.uniform(-1,1,p),None,1500+6000*bright,1) ; b-=b.mean(); out=np.zeros(n+p); out[:p]=b/np.abs(b).max()
    k=p
    while k<n:   # block Karplus-Strong
        a=out[k-p:k]; q=np.concatenate(([out[k-p-1] if k-p-1>=0 else 0],a[:-1])); e=min(n+p,k+p); out[k:e]=(dec*.5*(a+q))[:e-k]; k+=p
    return out[:n]*np.minimum(1,(n-np.arange(n))/(SR*.1))
def pluck12(m,dur=2.5,b=.5): x=pluck(m,dur,b); y=pluck(m+12+.06,dur,b)*.5; z=pluck(m+.07,dur,b)*.6; return x+y+z
def pad(m,dur,cut=900,det=.12): 
    n=int(dur*SR); t=np.arange(n)/SR; x=sum(((f(m+d)*t+rng.random())%1*2-1) for d in(-det,0,det,12+det/2)); x=filt(x,None,cut); a=min(1.2,dur*.35); return x*np.minimum(1,t/a)*np.minimum(1,(dur-t)/a)*.25
def choir(m,dur,v=0):
    n=int(dur*SR); t=np.arange(n)/SR; vib=1+.004*np.sin(2*np.pi*5.1*t+rng.random()*6); ph=2*np.pi*np.cumsum(f(m)*vib)/SR; x=sum(np.sin(k*ph)/k**1.1 for k in range(1,14)); F=[(700,1150,2600),(400,800,2500),(320,1900,2700)][v]
    y=sum(sosfilt(butter(1,[c*.88,c*1.12],'bandpass',fs=SR,output='sos'),x)*g for c,g in zip(F,(1,.6,.25))); a=min(.7,dur*.3); return y*np.minimum(1,t/a)*np.minimum(1,(dur-t)/a)*.8
def bell(m,dur=3): n=int(dur*SR); t=np.arange(n)/SR; return sum(np.sin(2*np.pi*f(m)*r*t)*a*np.exp(-t/(dur*d)) for r,a,d in((1,1,.35),(2.76,.5,.2),(5.4,.25,.1),(8.9,.12,.05)))*.5
def ep(m,dur=1.5): n=int(dur*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*f(m)*t+1.6*np.exp(-t*4)*np.sin(2*np.pi*f(m)*2*t))*np.exp(-t*2.2)*np.minimum(1,t*300)
def bass(m,dur=.4,cut=500): n=int(dur*SR); t=np.arange(n)/SR; x=(f(m)*t%1*2-1)+.6*np.sign(np.sin(2*np.pi*f(m)*t)); return filt(x,None,cut)*np.exp(-t/dur*1.8)*np.minimum(1,(dur-t)*60)
def kick(d=.35): t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(48*t+18*(1-np.exp(-t*28))/1.6))*np.exp(-t*9)
def hat(d=.06,o=0): n=int((.25 if o else d)*SR); return filt(rng.standard_normal(n),7000)*np.exp(-np.arange(n)/SR/(.09 if o else .02))*.4
def snare(): n=int(.25*SR); t=np.arange(n)/SR; return filt(rng.standard_normal(n),900,8000)*np.exp(-t*20)*.6+np.sin(2*np.pi*185*t)*np.exp(-t*25)*.5
def tom(m=43,d=.8): t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f(m)*t+3*(1-np.exp(-t*14))))*np.exp(-t*4.5)+filt(rng.standard_normal(len(t)),None,500)*np.exp(-t*30)*.4
def ir(d,cut=4500): n=int(d*SR); t=np.arange(n)/SR; return np.stack([filt(rng.standard_normal(n),200,cut)*np.exp(-t*6.5/d) for _ in(0,1)])
class Mix:
    def __init__(s,dur): s.n=int(dur*SR); s.d=np.zeros((2,s.n+SR*8)); s.w=np.zeros((2,s.n+SR*8))
    def add(s,t,x,g=1,pan=0,wet=.3):
        i=int(t*SR); e=min(i+len(x),s.d.shape[1]); x=x[:e-i]*g; L=np.cos((pan+1)*np.pi/4);R=np.sin((pan+1)*np.pi/4); s.d[0,i:e]+=x*L; s.d[1,i:e]+=x*R; s.w[0,i:e]+=x*L*wet; s.w[1,i:e]+=x*R*wet
    def out(s,name,rev=3.5,cut=4500,br=72):
        h=ir(rev,cut); y=s.d+np.stack([fftconvolve(s.w[c],h[c])[:s.w.shape[1]] for c in(0,1)])*.09
        y[:,:SR*8]+=y[:,s.n:s.n+SR*8]; y=y[:,:s.n]   # wrap tail => seamless loop
        y/=np.abs(y).max()/.98; y=np.tanh(y*1.5)/np.tanh(1.5)*.82; save(name,y,br)
def save(name,y,br=72):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac',str(1 if y.ndim==1 else 2),'-i','-','-b:a',f'{br}k',os.path.join(OUT,name+'.mp3')],stdin=subprocess.PIPE); p.communicate((y if y.ndim==1 else y.T.reshape(-1)).astype(np.float32).tobytes()); print(name,flush=True)
def arp(mx,t,ch,pat,step,g=.5,b=.45,wet=.45): 
    for i,k in enumerate(pat):
        if k is None: continue
        mx.add(t+i*step+rng.uniform(0,.012),pluck12(ch[k%len(ch)]+12*(k//len(ch)),2.4,b),g*rng.uniform(.75,1),-.25+.12*(k%4),wet)
def camp():   # act I town: lonely 12-string in 7/8, D dorian
    st=.27; bar=7*st; ch=[[38,50,57,62,65],[38,50,57,60,64],[36,48,55,60,64],[43,50,55,59,65],[38,50,57,62,65],[41,48,57,60,65],[45,52,57,61,64],[45,52,57,60,64]]*3
    mx=Mix(bar*len(ch)*1.0); pt=[[0,2,3,4,3,2,1],[0,2,4,3,2,3,1],[0,3,2,4,3,1,2]]
    for i,c in enumerate(ch): arp(mx,i*bar,c,pt[(i//2)%3],st); 
    mel=[(8,74,3),(9,72,2),(9.6,69,2),(10,67,4),(11,65,3),(12,69,3),(13,72,2),(13.6,74,2),(14,73,5),(16,77,3),(17,76,2),(17.6,72,2),(18,74,4),(19,71,3),(20,69,3),(21,65,3),(22,64,6)]
    for b,m,d in mel: mx.add(b*bar,ep(m,d*st*2.4),.22,.3,.9)
    for i in range(0,len(ch),2): mx.add(i*bar,pad(ch[i][0]+12,bar*2.2,500),.16,-.3,.6)
    mx.out('town1')
def port():   # act II town: hijaz-flavoured oud and frame drum
    b=.42; S=[50,51,54,55,57,58,60,62,63,66,67,69]; mx=Mix(b*8*16)
    for i in range(16):
        t=i*8*b; r=[38,38,43,38][i//4%4]
        for k,g in((0,1),(3,.5),(4,.8),(6,.6),(7,.4)): mx.add(t+k*b,tom(41 if g>.7 else 48,.5),.33*g,-.2,.25)
        mx.add(t,pad(r+12,8*b*1.1,420),.18,0,.5); mx.add(t,pluck12(r,3,.3),.5,0,.3)
        q=np.random.default_rng(40+i%6); p=5
        for k in range(16):
            if q.random()<.62: p=int(np.clip(p+q.choice([-2,-1,-1,1,1,2]),0,11)); mx.add(t+k*b/2+rng.uniform(0,.01),pluck(S[p]+(0 if i%4<3 else 12),1.2,.8,.994),.42,.25,.35)
    mx.out('town2',2.5)
def pier():   # act III: marimba-like bells over drones, 6/8
    b=.24; mx=Mix(b*12*14); sc=[45,48,52,55,57,60,64,67,69,72]
    for i in range(14):
        t=i*12*b; r=[33,33,41,36,33,38,40][i%7]; mx.add(t,pad(r+12,12*b*1.15,480),.22,0,.6)
        for k,n in enumerate([0,4,2,5,3,6,1,4,2,7,5,3]): mx.add(t+k*b,bell(sc[(n+i)%10]+12*(k%5==0),.8),.16,-.4+.07*k,.5)
        for k in(0,5,7,10): mx.add(t+k*b,tom(38+5*(k%2),.6),.3,.2,.35)
        if i%2: mx.add(t+3*b,choir([57,60,64,62,57,59,64][i%7],8*b,1),.35,.2,.9)
    mx.out('town3',4)
def green():  # act IV safe room: slow electric piano
    b=.8; mx=Mix(b*4*12); P=[[33,57,60,64,71],[29,57,60,64,67],[31,55,58,62,69],[28,56,59,62,65]]
    for i in range(12):
        c=P[i%4]; t=i*4*b; mx.add(t,bass(c[0]+12,b*3,260),.4,0,.2)
        for k,n in enumerate(c[1:]): mx.add(t+k*.05+(0 if i%2 else .0),ep(n,4),.25,-.3+.2*k,.8)
        mx.add(t+2.5*b,ep(c[4]+12,3),.18,.4,1); mx.add(t,choir(c[1],4*b,1),.18,0,1)
    mx.out('town4',5)
def fjell():  # act V town: nyckelharpa-like fiddle in 3, G minor
    b=.46; mx=Mix(b*3*24); pr=[[43,50,55,58],[43,50,55,58],[39,51,55,58],[41,48,53,57],[43,50,55,58],[46,50,53,58],[38,50,54,57],[43,50,55,58]]
    ml=[67,70,69,67,65,67,63,62,None,65,69,72,70,69,67,70,74,72,70,69,66,67,None,None]
    for i in range(24):
        c=pr[i%8]; t=i*3*b; mx.add(t,pluck12(c[0],2.5,.35),.55,0,.4); [mx.add(t+(k+1)*b,pluck12(n,1.5,.4),.32,.3*(k-.5),.4) for k,n in enumerate((c[2],c[3]))]; mx.add(t+b*1.5,pluck12(c[1],1.5,.4),.25,-.3,.4)
        if i>=8:
            for k in range(3):
                n=ml[((i-8)*3+k)%24]
                if n: x=pad(n,b*1.25,2600,.05)+pad(n-12,b*1.25,900,.03)*.6; mx.add(t+k*b,x,.34,.15,.7)
    mx.out('town5',3.5)
def wild(name,root,sc,seed,bright=.3,tribal=0,cold=0,dur=72):
    mx=Mix(dur); q=np.random.default_rng(seed); t=0
    while t<dur-1: d=q.uniform(7,11); n=root+q.choice(sc); mx.add(t,pad(n+12,d,350+300*bright),.3,q.uniform(-.5,.5),.7); mx.add(t,pad(n+19,d,300),.12,.3,.8); t+=d*.7
    t=3
    while t<dur-4:
        k=q.integers(3)
        if k==0: 
            for j in range(q.integers(3,6)): mx.add(t+j*.36,pluck12(root+24+q.choice(sc),3,bright),.3,q.uniform(-.6,.6),.8)
        elif k==1: mx.add(t,choir(root+36+q.choice(sc),q.uniform(3,5),int(q.integers(3))),.28,q.uniform(-.6,.6),1.2)
        else: mx.add(t,bell(root+(60 if cold else 48)+q.choice(sc),4),.12,q.uniform(-.7,.7),1.2)
        t+=q.uniform(3,6)
    w=filt(rng.standard_normal(int(dur*SR)),180,700,1); tt=np.arange(len(w))/SR; w*=(.5+.5*np.sin(2*np.pi*tt*3/dur))*(.5+.3*np.sin(2*np.pi*tt*7/dur+1)); mx.add(0,w,.10 if not cold else .2,0,.3)
    if tribal:
        b=60/76; 
        for i in range(int(dur/b)):
            if i%8 in(0,3,6) or (i%16==14): mx.add(i*b,tom(36,.9),.42,-.2,.7)
            if i%8 in(2,5): mx.add(i*b+b/2,tom(43,.5),.2,.3,.7)
    mx.out(name,5.5,3500,64)
def boss():   # original minor-key disco: four on the floor, octave bass, strings
    bp=60/124; P=[[45,57,60,64],[41,57,60,65],[38,57,62,65],[40,56,59,64]]; mx=Mix(bp*4*24)
    for i in range(24):
        c=P[i//2%4]; t=i*4*bp; full=i>=4
        for k in range(4):
            mx.add(t+k*bp,kick(),.95,0,.05)
            if full and k%2: mx.add(t+k*bp,snare(),.5,.05,.3)
            mx.add(t+(k+.5)*bp,hat(o=1),.4,.3,.1); [mx.add(t+(k+q/4)*bp,hat(),.22,-.3,.1) for q in(0,1,3)]
            mx.add(t+k*bp,bass(c[0],bp*.45),.55,0,.05); mx.add(t+(k+.5)*bp,bass(c[0]+12,bp*.4),.5,0,.05)
        if full:
            for k,h in enumerate((0,3,6,11)): [mx.add(t+h*bp/4,filt(ep(n+12,.35),400),.16,.4,.3) for n in c[1:]]
        for n in c[1:]: mx.add(t,pad(n+12,4*bp*1.05,1900),.17,-.3,.5)
        if i>=8 and i%2==0:
            for k,(o,l) in enumerate(((0,1.5),(2,.5),(1,1),(3,1),(2,2),(0,2))): 
                tt=t+[0,1.5,2,3,4,6][k]*bp; n=(c[1:]+[c[1]+12])[o]+24; mx.add(tt,pad(n,l*bp*1.1,3800,.08),.24,.2,.6)
        if i>=16: mx.add(t,choir(c[3]+12,4*bp,0),.4,0,.8)
    mx.out('boss',1.8,6000,88)
def finalb():  # 7/4-ish heavier boss theme
    bp=60/132; mx=Mix(bp*7*16); R=[36,36,39,35]
    for i in range(16):
        r=R[i//2%4]; t=i*7*bp
        for k in(0,1.5,3,4,5.5): mx.add(t+k*bp,kick(),1,0,.1)
        for k in(2,6): mx.add(t+k*bp,snare(),.7,0,.4)
        for k in range(14): mx.add(t+k*bp/2,bass(r+(12 if k%4==3 else 0),bp*.45,700),.55,0,.1); mx.add(t+k*bp/2,hat(),.3,.3,.1)
        [mx.add(t,pad(r+n,7*bp*1.05,1500),.2,(n-20)/20,.6) for n in(12,24,27,31)]; mx.add(t,tom(31,1.2),.7,0,.6)
        if i>=4: mx.add(t,choir(r+[24,27,31,30][i%4]+12,3.5*bp,0),.5,-.3,1); mx.add(t+3.5*bp,choir(r+[31,30,27,24][i%4]+12,3.5*bp,2),.5,.3,1)
        if i>=8: [mx.add(t+k*bp/2,ep(r+36+[0,3,7,6,12,7,3][k%7],.5),.2,.4*(-1)**k,.4) for k in range(14)]
    mx.out('boss2',2.5,5000,88)
def title():
    b=.62; mx=Mix(b*4*20); P=[[38,57,62,65],[34,58,62,65],[41,57,60,65],[36,55,60,64],[38,57,62,65],[31,58,62,67],[33,57,61,64],[33,57,61,64]]
    for i in range(20):
        c=P[i%8]; t=i*4*b; [mx.add(t,choir(n,4.3*b,0 if i%2 else 1),.3,-.4+.4*k,1) for k,n in enumerate(c[1:])]; mx.add(t,pad(c[0]+12,4.3*b,600),.35,0,.6); arp(mx,t,[c[0]+12]+c[1:],[0,1,2,3,4,3,2,1],b/2,.34)
        if i>=8: mx.add(t,kick(),.6,0,.4); mx.add(t+2.5*b,kick(),.4,0,.4)
        if i>=8: mx.add(t+b*2,bell(c[3]+24,3),.14,.4,1)
    mx.out('title',4.5,5000,80)
def lead(m,d,cut=3200): n=int(d*SR); t=np.arange(n)/SR; v=1+.004*np.sin(2*np.pi*5.5*t)*np.minimum(1,t*3); ph=np.cumsum(f(m)*v)/SR; x=(ph%1*2-1)+.6*((ph*1.006)%1*2-1); return filt(x,None,cut)*np.minimum(1,t*50)*np.minimum(1,(d-t)*20)*.35
def sleigh(): n=int(.18*SR); return filt(rng.standard_normal(n),5200)*np.exp(-np.arange(n)/SR*22)*.5+sum(np.sin(2*np.pi*q*np.arange(n)/SR) for q in(5230,6120,7310))*np.exp(-np.arange(n)/SR*26)*.12
def disco(name,bp,P,bars,soft=0,mel=None,br=72,rev=1.8):
    bp=60/bp; mx=Mix(bp*4*bars)
    for i in range(bars):
        c=P[i%len(P)]; t=i*4*bp; br_=i%8==7
        for k in range(4):
            if not(br_ and k>1): mx.add(t+k*bp,kick(),.85 if not soft else .5,0,.05)
            if k%2 and i>=2: mx.add(t+k*bp,snare(),.4 if not soft else .2,.05,.35)
            mx.add(t+(k+.5)*bp,hat(o=1),.32,.3,.1); [mx.add(t+(k+q/4)*bp,hat(),.16,-.3,.1) for q in(1,3)]
            for h,o,g in((0,0,.55),(.5,12,.42),(.75,7 if k==3 else 0,.3)): mx.add(t+(k+h)*bp,bass(c[0]+o,bp*.42,420 if soft else 560),g,0,.05)
        for h in((1,4,7,10,14) if i%2 else (2,5,8,11)): [mx.add(t+h*bp/4,filt(pluck(n+12,.16,.8,.95),500),.16,.45,.25) for n in c[1:]]
        for n in c[1:]: mx.add(t,pad(n+(12 if not soft else 0),4*bp*1.05,1500 if not soft else 800),.12,-.35,.6)
        if soft: [mx.add(t+bp*q,ep(n+12,2),.14,.2,.6) for q in(0,2.5) for n in c[1:]]
    if mel:
        for b,m,l in mel: mx.add(b*bp,(ep(m,l*bp*1.6) if soft else lead(m,l*bp*.95)),.3,.15,.6)
    mx.out(name,rev,5500,br)
def contest(name,bpm,bars,town=0):   # original schlager with the obligatory key change
    bp=60/bpm; P=[[43,55,59,62],[40,55,59,64],[36,55,60,64],[38,54,57,62]]; M=[(0,67,1.5),(1.5,69,.5),(2,71,1),(3,74,1),(4,76,1.5),(5.5,74,.5),(6,71,2),(8,72,1.5),(9.5,71,.5),(10,69,1),(11,67,1),(12,69,1),(13,66,1),(14,62,2),(16,67,1.5),(17.5,69,.5),(18,71,1),(19,74,1),(20,79,1.5),(21.5,76,.5),(22,74,2),(24,72,1),(25,76,1),(26,74,1),(27,69,1),(28,71,1),(29,69,1),(30,67,2)]
    mx=Mix(bp*4*bars)
    for i in range(bars):
        up=2 if i>=bars*3//4 else 0; c=[n+up for n in P[i%4]]; t=i*4*bp
        for k in range(4):
            mx.add(t+k*bp,kick() if k%2==0 else snare(),.6 if k%2==0 else .32,0,.2); mx.add(t+k*bp,bass(c[0]+(0 if k%2==0 else 7)-(12 if k==2 and 0 else 0),bp*.7,500),.5,0,.05); [mx.add(t+(k+.5)*bp,filt(ep(n,.25),300),.2,.3,.25) for n in c[1:]]; mx.add(t+(k+.5)*bp,hat(),.25,.3,.1)
        if not town: [mx.add(t,pad(n+12,4.1*bp,1700),.13,-.3,.6) for n in c[1:]]
        if i>=bars*3//4-1 and i==bars*3//4-1: [mx.add(t+3*bp+j*bp/4,snare(),.3+.1*j,0,.3) for j in range(4)]
    for r in range(bars//8):
        up=2 if r*8>=bars*3//4 else 0
        if r==0 and not town: continue
        for b,m,l in M: x=(ep(m+12+up,l*bp*1.5) if town else lead(m+up,l*bp*.95)); mx.add((r*32+b)*bp,x,.32,.15,.6); 
        if r>=2: [mx.add((r*32+b)*bp,lead(m+up-(3 if m%12 in(7,2,0) else 4),l*bp*.95,2200),.16,-.3,.6) for b,m,l in M if l>=1]
    mx.out(name,2.2,5500,72)
def yule(name,town=0):   # original minor-key carol: music box, sleigh bells, low choir
    b=.36 if town else .3; P=[[38,57,62,65],[36,55,60,64],[34,58,62,65],[33,57,61,64],[38,57,62,65],[43,58,62,67],[45,57,61,64],[38,57,62,65]]; M=[(0,74,2),(2,77,1),(3,76,2),(5,72,1),(6,70,2),(8,74,1),(9,73,3),(12,74,2),(14,81,1),(15,79,2),(17,74,1),(18,76,1),(19,77,1),(20,76,1),(21,74,3)]
    bars=32; mx=Mix(b*3*bars)
    for i in range(bars):
        c=P[i%8]; t=i*3*b
        for k in range(3): mx.add(t+k*b,sleigh(),.5 if k==0 else .28,.35,.3)
        if not town: mx.add(t,tom(36,.8),.5,-.1,.5); mx.add(t+2*b,tom(43,.4),.2,.1,.5)
        [mx.add(t+k*b,bell(c[1+k%3]+12,1.1),.16,-.3+.3*k,.6) for k in range(3)]; mx.add(t,pluck12(c[0]+12,2,.35),.4,0,.4)
        if (i//8)%2 or not town: [mx.add(t,choir(n,3.2*b,1),.2,0,1) for n in c[1:]]
    for r in range(bars//8):
        if r==0 and not town: continue
        for q,m,l in M: mx.add((r*24+q)*b,bell(m+12,1.6),.34,.15,.8)
    mx.out(name,3.5,5000,72)
def void(name):   # one piano in a very large room
    mx=Mix(76); q=np.random.default_rng(4); t=.5; sc=[57,60,62,64,67,69,72,74,76]
    while t<72:
        r=[33,29,36,31][int(t/9.5)%4]
        if q.random()<.35: mx.add(t,ep(r+12,5),.4,0,1.4)
        for j in range(q.integers(1,4)): mx.add(t+j*q.choice([.32,.48,.64]),ep(sc[q.integers(9)],4),.34*q.uniform(.6,1),q.uniform(-.4,.4),1.5)
        t+=q.uniform(1.6,4.2)
    for k in range(4): mx.add(k*19,pad([57,53,60,55][k],20,700),.13,0,1)
    w=np.sin(2*np.pi*60*np.arange(76*SR)/SR)*.02; mx.add(0,w,1,0,0); mx.out(name,7,6500,64)
def synth(name,bpm,P,bars,drums=1):
    bp=60/bpm; mx=Mix(bp*4*bars)
    for i in range(bars):
        c=P[i//2%len(P)]; t=i*4*bp
        for k in range(16): mx.add(t+k*bp/4,filt(bass(c[0]+(12 if k%4==2 else 0),bp*.22,700),60),.42,0,.1); 
        if i>=2: [mx.add(t+k*bp/4,filt(lead(c[1+(k*2+i)%3]+12+12*((k//3)%2),bp*.22,2600),400),.2,.5*S_(k),.6) for k in range(16)]
        if drums:
            for k in range(4): mx.add(t+k*bp,kick() if k%2==0 else snare(),.75 if k%2==0 else .6,0,.1 if k%2==0 else .7); mx.add(t+(k+.5)*bp,hat(),.25,.3,.1)
        [mx.add(t,pad(n+12,4.1*bp,1300),.15,-.2,.7) for n in c[1:]]
        if i>=bars//2 and i%2==0: [mx.add(t+a*bp,lead(n,l*bp,2400),.26,.1,.8) for a,n,l in((0,c[3]+12,3),(3,c[2]+12,1),(4,c[1]+24,3.5))]
    mx.out(name,2.8,5500,72)
S_=lambda k:np.sin(k*1.7)
def tavern(name):   # original 7/8 island dance for two bouzoukis
    b=.165; mx=Mix(b*7*48); P=[[38,50,57,62],[38,50,57,62],[43,50,55,58],[45,52,57,61]]; S=[62,64,65,67,69,70,73,74,76,77]
    for i in range(48):
        c=P[i//2%4]; t=i*7*b; [mx.add(t+k*b,tom(43,.4),g,-.2,.2) for k,g in((0,.5),(3,.3),(5,.35))]; mx.add(t,pluck(c[0],1,.5),.6,0,.2); [mx.add(t+k*b,pluck12(n+12,.35,.7),.2,.35,.25) for k in(3,5) for n in c[1:]]
        q=np.random.default_rng(70+i%8 if i%16<12 else 90+i%4); p=int(q.integers(3,7))
        for k in range(7):
            if q.random()<.85: p=int(np.clip(p+q.choice([-2,-1,1,1,2]),0,9)); mx.add(t+k*b,pluck(S[p]+12,.5,.85,.992),.5,-.2,.3); (k%2==0 and i>=16) and mx.add(t+k*b,pluck(S[max(0,p-2)]+12,.5,.8,.992),.3,.3,.3)
    mx.out(name,1.8,6000,72)
def T(d): return np.arange(int(d*SR))/SR
def nz(d): return rng.standard_normal(int(d*SR))
def sfx():
    S={}
    sweep=lambda a,b,d,p=1:np.sin(2*np.pi*np.cumsum(a+(b-a)*(T(d)/d)**p)/SR)
    S['swing']=filt(nz(.22),500,3000)*np.sin(np.pi*T(.22)/.22)**2*.7; S['swing2']=filt(nz(.28),250,1800)*np.sin(np.pi*T(.28)/.28)**2*.8
    S['hit']=filt(nz(.16),None,1800)*np.exp(-T(.16)*30)+np.sin(2*np.pi*90*T(.16))*np.exp(-T(.16)*28); S['hit2']=filt(nz(.2),None,1100)*np.exp(-T(.2)*24)*1.3+np.sin(2*np.pi*70*T(.2))*np.exp(-T(.2)*20); S['crit']=S['hit2'].copy(); S['crit'][:len(T(.2))]+=filt(nz(.2),2500)*np.exp(-T(.2)*40)*.7
    S['block']=sum(np.sin(2*np.pi*q*T(.35))*np.exp(-T(.35)*k) for q,k in((740,14),(1210,18),(1990,25),(3100,33)))*.35+filt(nz(.35),2000)*np.exp(-T(.35)*50)*.4
    S['bow']=pluck(50,.25,.9,.97)*.8; S['throw']=S['swing'][::-1]*.7
    S['fire']=filt(nz(.6),120,1400)*np.exp(-T(.6)*6)*np.minimum(1,T(.6)*20)*1.2; S['explode']=filt(nz(.9),None,900)*np.exp(-T(.9)*5)*1.6+np.sin(2*np.pi*np.cumsum(90*np.exp(-T(.9)*4)+30)/SR)*np.exp(-T(.9)*5)
    S['cold']=(filt(nz(.6),3500)*.35+sum(np.sin(2*np.pi*q*T(.6)) for q in(2100,2790,3530))*.12)*np.exp(-T(.6)*7); S['shatter']=sum(np.concatenate([np.zeros(int(o*SR)),(np.sin(2*np.pi*q*T(.4))*np.exp(-T(.4)*22))])[:int(.6*SR)] if True else 0 for o,q in [(0.0,3200),(.03,4100),(.05,2700),(.09,5200),(.14,3700),(.2,4600)] if False) if False else filt(nz(.4),3000)*np.exp(-T(.4)*12)*.7
    z=nz(.5)*(rng.random(int(.5*SR))>.9)*2; S['light']=(filt(z,800)*np.exp(-T(.5)*7)+np.sign(np.sin(2*np.pi*58*T(.5)))*.18*np.exp(-T(.5)*8)); S['magic']=(sweep(400,1400,.4)*.4+sweep(603,2100,.4)*.25)*np.exp(-T(.4)*7)
    S['poison']=filt(nz(.6),300,1600)*np.exp(-T(.6)*5)*(.6+.4*np.sin(2*np.pi*17*T(.6))); S['bone']=sum(np.concatenate([np.zeros(int(o*SR)),tom(66+k*3,.12)*.8,np.zeros(SR)])[:int(.4*SR)] for k,o in enumerate((0,.05,.09,.16)))
    S['summon']=(sweep(70,190,.8)+sweep(105,290,.8)*.6)*np.sin(np.pi*T(.8)/.8)*.7+filt(nz(.8),None,600)*np.sin(np.pi*T(.8)/.8)*.4; S['cry']=np.concatenate([choir(50,.9,0)*1.4]); S['curse']=choir(44,.9,1)*1.5+sweep(300,90,.9)*np.exp(-T(.9)*3)*.25; S['nova']=(sweep(900,120,.6,.5)*.4+filt(nz(.6),1000)*.3)*np.exp(-T(.6)*5); S['teleport']=(sweep(200,2400,.3,2)*.5)*np.sin(np.pi*T(.3)/.3); S['heal']=sum(np.concatenate([np.zeros(int(i*.06*SR)),bell(72+n,.8)*.4,np.zeros(SR)])[:int(1*SR)] for i,n in enumerate((0,4,7,12)))
    S['gold']=sum(np.concatenate([np.zeros(int(o*SR)),bell(n,.35)*.5,np.zeros(SR)])[:int(.5*SR)] for o,n in((0,100),(.04,105),(.09,98),(.13,107))); S['drop']=np.concatenate([tom(55,.15)*.6,bell(86,.4)*.2]); S['pickup']=pluck(62,.2,.7,.98)*.6; S['rare']=sum(np.concatenate([np.zeros(int(i*.09*SR)),bell(n,1.4)*.45,np.zeros(2*SR)])[:int(1.8*SR)] for i,n in enumerate((74,81,86))); S['tone']=sum(np.concatenate([np.zeros(int(i*.13*SR)),bell(n,2)*.45,np.zeros(3*SR)])[:int(2.4*SR)] for i,n in enumerate((69,76,81,85)))
    S['drink']=sum(np.concatenate([np.zeros(int(o*SR)),sweep(260,560,.08)*np.sin(np.pi*T(.08)/.08),np.zeros(SR)])[:int(.45*SR)] for o in(0,.12,.24))*.7; S['level']=sum(np.concatenate([np.zeros(int(i*.11*SR)),(choir(n,1.6,0)*.7+bell(n+12,1.6)*.4),np.zeros(3*SR)])[:int(2.4*SR)] for i,n in enumerate((62,66,69,74))); S['quest']=sum(np.concatenate([np.zeros(int(i*.16*SR)),(ep(n,2)*.4+choir(n,2,1)*.5),np.zeros(3*SR)])[:int(2.6*SR)] for i,n in enumerate((57,64,69,73,76)))
    S['portal']=(sweep(110,330,1.2)*.4+choir(57,1.2,0))*np.sin(np.pi*T(1.2)/1.2); S['door']=filt(nz(.7),None,500)*np.exp(-T(.7)*5)*1.4+tom(33,.7)*.6; S['chest']=filt(nz(.4),200,1500)*np.sin(np.pi*T(.4)/.4)*.5+np.concatenate([np.zeros(int(.25*SR)),tom(45,.15)])[:int(.4*SR)]; S['barrel']=filt(nz(.4),200,2400)*np.exp(-T(.4)*14)*1.2; S['shrine']=choir(69,1.4,0)*.8+np.pad(bell(81,1.4)*.4,(0,max(0,int(1.4*SR)-len(bell(81,1.4)))))[:int(1.4*SR)]
    S['click']=pluck(74,.07,.8,.95)*.5; S['error']=tom(40,.2)*.6; S['equip']=np.concatenate([filt(nz(.08),1200)*np.exp(-T(.08)*40),bell(79,.3)*.3]); S['identify']=S['magic'][::-1]*.7+0; S['step']=filt(nz(.07),None,500)*np.exp(-T(.07)*50)*.8
    def growl(a,b,d,g=1): t=T(d); p=2*np.pi*np.cumsum(a+(b-a)*t/d+12*np.sin(2*np.pi*23*t))/SR; x=np.sign(np.sin(p))*.4+np.sin(p*.5); return filt(x+nz(d)*.35,90,1300)*np.sin(np.pi*np.minimum(1,t/d))**.6*g
    S['die1']=growl(170,60,.55); S['die2']=growl(420,130,.4)*.8; S['die3']=S['bone']*1.2; S['die4']=growl(110,38,.95); S['die5']=choir(76,.7,2)*np.exp(-T(.7)*2)*1.2; S['growl']=growl(100,140,.5)*.8; S['screech']=filt(growl(700,1100,.35),600)*.7; S['bossroar']=growl(62,34,1.9)*1.3+np.pad(choir(38,1.9,0)*.8,(0,0)); S['playerhit']=growl(180,120,.2)*.7; S['playerdie']=choir(50,1.6,1)*1.2+growl(120,45,1.6)*.7
    order=list(S); cur=0; m={}; buf=[]
    for k in order: x=np.asarray(S[k],float); x=x/np.abs(x).max()*.8; n=len(x); x[-min(n,400):]*=np.linspace(1,0,min(n,400)); m[k]=[round(cur/SR,4),round(n/SR,4)]; buf+= [x,np.zeros(int(.12*SR))]; cur+=n+int(.12*SR)
    save('sfx',np.concatenate(buf),80); import json; json.dump(m,open(os.path.join(OUT,'sfx.json'),'w'))
if __name__=='__main__':
    Dm=[[38,57,60,65],[38,57,60,65],[43,58,62,65],[45,57,60,64]]; sel=sys.argv[1:]
    todo=dict(sfx=sfx,title=title,boss=boss,boss2=finalb,crypt=lambda:wild('crypt',34,[0,1,3,6,8],6,.15),
     town1=lambda:disco('town1',104,[[41,57,60,64],[38,57,60,65],[43,58,62,65],[36,55,58,64]],24,1,[(16,72,2),(18,74,1),(19,77,3),(24,76,2),(26,72,1),(27,69,3),(48,72,1),(49,74,1),(50,77,2),(52,81,3),(56,79,2),(58,77,1),(59,74,4)]),
     wild1=lambda:disco('wild1',112,Dm,28,1,None,64,3), club=lambda:disco('club',122,[[33,57,60,64],[38,57,62,65],[31,55,59,62],[36,55,60,64]],32,0,[(32,76,1.5),(33.5,74,.5),(34,72,1),(35,69,2),(40,74,1.5),(41.5,72,.5),(42,71,1),(43,67,2),(64,76,1),(65,81,2),(67,79,1),(68,76,3),(72,74,1),(73,77,2),(75,76,1),(76,72,3)]),
     town2=lambda:contest('town2',104,16,1), wild2=lambda:contest('wild2',126,32), town3=lambda:yule('town3',1), wild3=lambda:yule('wild3'), town4=green, wild4=lambda:void('wild4'),
     town5=lambda:synth('town5',92,[[33,57,60,64],[29,57,60,65],[36,55,60,64],[31,55,59,62]],20,0), wild5=lambda:synth('wild5',108,[[38,57,62,65],[34,58,62,65],[41,57,60,65],[36,55,60,64]],28), taverna=lambda:tavern('taverna'))
    for k in todo:
        if not sel or k in sel: todo[k]()
