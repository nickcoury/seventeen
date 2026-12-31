"""16 seamless 512px ground textures -> 4x4 atlas"""
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates
N=512; r=np.random.default_rng(17)
g=lambda a,s:gf(a,s,mode='wrap')
def fbm(o=6,base=2,seed=0,pers=.55):
    q=np.random.default_rng(seed); f=np.zeros((N,N)); a=1
    for i in range(o): f+=a*(lambda x:(x-x.mean())/x.std())(g(q.standard_normal((N,N)),N/(base*2**i)/3.2)); a*=pers
    return f/f.std()
def vor(n,seed,jit=.9,grid=True):
    q=np.random.default_rng(seed); y,x=np.mgrid[:N,:N]/N*n; d1=np.full((N,N),9.);d2=d1.copy(); idx=np.zeros((N,N))
    p=q.random((n,n,2))*jit+(1-jit)/2; v=q.random((n,n)); cx=x.astype(int);cy=y.astype(int)
    for dy in(-1,0,1):
        for dx in(-1,0,1):
            gx=cx+dx;gy=cy+dy; a=p[gy%n,gx%n]; d=np.hypot(gx+a[...,0]-x,gy+a[...,1]-y); m=d<d1
            d2=np.where(m,d1,np.minimum(d2,d)); idx=np.where(m,v[gy%n,gx%n],idx); d1=np.where(m,d,d1)
    return d1,d2,idx
def shade(h,col,st=1.0,spec=0):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*st; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*st; nz=1/np.sqrt(gx**2+gy**2+1)
    l=np.clip((-gx*-.55+ -gy*-.55+.75)*nz,0,1.6); l=.35+.8*l
    c=col*l[...,None]; 
    if spec: c=c+spec*np.clip(l-1.0,0,1)[...,None]**1.2
    return c
C=lambda *c:np.array(c,float)
def ramp(t,*cs): t=np.clip(t,0,1)*(len(cs)-1); i=np.minimum(t.astype(int),len(cs)-2); f=(t-i)[...,None]; cs=np.array(cs,float); return cs[i]*(1-f)+cs[i+1]*f
n01=lambda f:np.clip(f*.2+.5,0,1)
def slab(n,seed,c0,c1,gap=.045,rough=.5,offset=True,spec=0):
    y,x=np.mgrid[:N,:N]/N*n; x=x+(.5*(y.astype(int)%2) if offset else 0); q=np.random.default_rng(seed).random((n+1,n+1)); fx=x%1;fy=y%1
    e=np.minimum(np.minimum(fx,1-fx),np.minimum(fy,1-fy))+.012*fbm(5,8,seed); m=np.clip((e-gap*.5)/gap,0,1); v=q[y.astype(int)%n,x.astype(int)%n]
    f=fbm(6,4,seed+1); h=m*7+f*rough+v*1.2; col=ramp(n01(f)*.5+v*.5,c0,c1); return shade(h,col*(.25+.75*m)[...,None],.5,spec)
def grass():
    f=fbm(5,2,1); b=np.zeros((N,N)); col=ramp(n01(f),(44,46,22),(66,68,30),(96,84,42)); h=np.zeros((N,N))
    for k in range(5): 
        s=r.standard_normal((N,N)); a=g(s,(3.2,.7)) if k%2 else g(s,(2.4,1.0)); h+=a/a.std()
    c=shade(h*.5,col,.55); lv=(g(r.standard_normal((N,N)),1.6)); lv=lv>lv.std()*2.7; c[lv]=c[lv]*.4+C(130,62,20)*.6; return c
def dirt(c0=(52,38,26),c1=(98,76,52),peb=.3):
    f=fbm(7,3,2); d1,d2,v=vor(40,5); p=np.clip(.22+.16*v-d1,0,1)*(np.random.default_rng(8).random(v.shape)>0)*(v>1-peb*.35); h=f*.8+p*7; return shade(h,ramp(n01(f)+p*.8,c0,c1),.45)
def cobble(c0=(58,55,56),c1=(112,104,100)):
    d1,d2,v=vor(12,8,.7); e=np.clip((d2-d1)*3.4,0,1); f=fbm(6,8,3); h=np.sqrt(e)*7+f*.4; return shade(h,ramp(v*.7+n01(f)*.3,c0,c1)*(.2+.8*e)[...,None],.5)
def sand():
    f=fbm(4,2,4); y,x=np.mgrid[:N,:N]/N*2*np.pi; w=np.sin(y*14+x*4+f*1.3+1.5*np.sin(x*3))*1.6; return shade(w+fbm(3,64,5)*.35,ramp(n01(f),(148,106,62),(186,140,86)),.35)
def mosaic():
    n=24; y,x=np.mgrid[:N,:N]/N*n; q=np.random.default_rng(3); a=q.random((n,n)); fx=x%1;fy=y%1; e=np.minimum(np.minimum(fx,1-fx),np.minimum(fy,1-fy)); m=np.clip((e-.05)/.06,0,1); v=a[y.astype(int)%n,x.astype(int)%n]
    pal=np.array([(34,74,84),(46,98,104),(28,52,70),(120,96,48),(60,122,122)],float); c=pal[(v*4.99).astype(int)]; f=fbm(6,4,6); return shade(m*4+f*.4,c*(.2+.8*m)[...,None]*(.75+.35*n01(f))[...,None],.5,40)
def mud(): f=fbm(6,3,9); w=n01(-f*1.6-1.0); c=shade(np.maximum(f,-.7)*2.2,ramp(n01(f),(34,34,24),(74,62,40)),.45,50); return c*(1-w[...,None]*.5)+C(24,40,38)*w[...,None]*.6
def moss(): c=slab(5,11,(48,54,42),(86,90,70),.05,.6); f=n01(fbm(6,4,12)*1.7+.4)[...,None]; mc=shade(fbm(6,24,13)*1.1,ramp(n01(fbm(5,6,14)),(28,48,20),(60,86,34)),.5); return c*(1-f)+mc*f
def plank():
    n=8; y,x=np.mgrid[:N,:N]/N; b=(y*n).astype(int); q=np.random.default_rng(6).random(n); s=np.random.default_rng(7).standard_normal((N,N)); gr=g(s,(1.0,28)); gr/=gr.std(); fy=(y*n)%1; m=np.clip(np.minimum(fy,1-fy)/.05,0,1); jx=(x*2+q[b])%1; m=np.minimum(m,np.clip(np.minimum(jx,1-jx)/.008,0,1)); return shade(m*4+gr*.5,ramp(q[b]*.5+n01(gr)*.5,(58,38,24),(112,78,48))*(.25+.75*m)[...,None],.5)
def ash(): f=fbm(7,3,21); d1,d2,_=vor(7,22,.95); e=np.clip((d2-d1+.02*fbm(5,8,23))*9,0,1); c=shade(e*3+f*.8,ramp(n01(f),(30,27,31),(64,58,62)),.5); return c*(.35+.65*e)[...,None]+C(150,26,14)*((1-e)**3)[...,None]*n01(fbm(3,2,24)*2)[...,None]*.8
def carpet(): 
    y,x=np.mgrid[:N,:N]/N*8; f=fbm(3,64,31); d=np.abs((x%1)-.5)+np.abs((y%1)-.5); s=np.where(d<.14,1,np.where((d>.44)&(d<.5),.8,0)); s=g(s,.8); c=ramp(n01(f),(62,10,18),(92,16,26)); c=c*(1-s[...,None]*.7)+C(150,110,48)*s[...,None]*.7; return shade(f*.5+s,c,.4)
def snow(): f=fbm(5,2,41); return shade(f*2.6+fbm(3,64,42)*.25,ramp(n01(f),(150,164,190),(208,216,230)),.32)
def ice(): f=fbm(5,2,51); d1,d2,_=vor(5,52,1); e=np.clip((d2-d1+.015*fbm(6,8,53))*22,0,1); c=shade(f*1.2,ramp(n01(f),(70,104,142),(128,166,196)),.4,60); return c*(.8+.2*e)[...,None]+(1-e)[...,None]*40
def water(): f=fbm(4,3,61); d1,d2,_=vor(9,62,1); k=np.clip(d1,0,1)**3; return ramp(n01(f),(12,30,40),(22,52,62))+k[...,None]*C(40,70,80)
def stage():
    c=ramp(n01(fbm(5,2,71)),(16,20,58),(30,36,92)); y,x=np.mgrid[:N,:N]/N*4; c=shade(fbm(5,8,72)*.25,c,.4,40); gl=np.zeros((N,N))
    for iy in range(4):
        for ix in range(4):
            dx=(x-ix-.5-(.5*(iy%2))+2)%4-2; dy=y-iy-.5; r=np.hypot(dx,dy); a=np.arctan2(dy,dx)+np.pi/2; k=np.cos(np.arcsin(np.clip(np.sin(a*2.5)*.98,-1,1))/2.5*1.0); q=(np.abs(((a*5/np.pi/2)%1)-.5)*2); rad=.13+.17*(1-q)**1.6; gl=np.maximum(gl,np.clip((rad-r)*30,0,1))
    seam=np.minimum(np.abs((x*2)%1-.5),np.abs((y*2)%1-.5)); return c*(1-gl[...,None]*.75)+C(214,170,84)*gl[...,None]*.75
def checker():
    n=6; y,x=np.mgrid[:N,:N]/N*n; v=(x.astype(int)+y.astype(int))%2; f=fbm(6,3,81); e=np.minimum(np.minimum(x%1,1-x%1),np.minimum(y%1,1-y%1)); m=np.clip(e/.03,0,1); vein=np.clip(1-np.abs(fbm(5,3,82))*9,0,1); c=np.where(v[...,None]>0,C(196,188,176),C(34,30,38)); c=c*(1-.25*vein[...,None])+C(110,100,95)*.25*vein[...,None]; return shade(m*3+f*.2,c*(.35+.65*m)[...,None],.4,60)
def white(): f=fbm(4,2,91); return np.clip(236+f*3.2,215,250)[...,None]*C(.985,.99,1.0)
def candy(): y,x=np.mgrid[:N,:N]/N*6; t=(x+y)%1; k=np.clip((np.abs(t-.5)-.25)*14+.5,0,1)[...,None]; return shade(fbm(5,8,95)*.5,C(158,26,34)*(1-k)+C(212,206,204)*k,.4)
def lit(): n=6; y,x=np.mgrid[:N,:N]/N*n; e=np.minimum(np.minimum(x%1,1-x%1),np.minimum(y%1,1-y%1)); m=np.clip((e-.045)/.05,0,1); r=np.hypot(x%1-.5,y%1-.5); return ((26+ (205-95*r)*m)[...,None])*C(1,1,1)*(.9+.1*n01(fbm(5,8,96)))[...,None]
def grid(): n=6; y,x=np.mgrid[:N,:N]/N*n; e=np.minimum(np.minimum(x%1,1-x%1),np.minimum(y%1,1-y%1)); g1=np.exp(-e*60)+.35*np.exp(-e*12); return (18+210*np.clip(g1,0,1))[...,None]*C(1,1,1)+n01(fbm(5,6,97))[...,None]*8
T=[grass(),dirt(),cobble(),slab(5,7,(60,57,60),(104,98,98)),stage(),checker(),mosaic(),white(),candy(),plank(),lit(),grid(),carpet(),snow(),ice(),water()]
A=np.zeros((2048,2048,3))
for i,t in enumerate(T): A[i//4*512:i//4*512+512,i%4*512:i%4*512+512]=t
Image.fromarray(np.clip(A,0,255).astype(np.uint8)).save(os.path.join(os.path.dirname(__file__),'../assets/ground.webp'),quality=86)
