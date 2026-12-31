import sys,time; sys.path.insert(0,'tools/art')
from rig import *
reset(12); t=time.time()
rigs=[Humanoid(cloth=(.8,.8,.9),kind='sequin',hair=(.9,.7,.35),hairlen=1.4,cape=(.1,.25,.7),flare=1.2,weapon='staff',staff=True),
 Humanoid(bulk=1.3,cloth=(.4,.08,.05),hair=(.35,.17,.06),beard=(.35,.17,.06),armor=2,weapon='axe',shield=True),
 Humanoid(bone=True,skin=(.75,.7,.55),weapon='sword',eyes=(1,.2,.1)),Beast('wolf',spikes=True),Beast('spider',col=(.4,.1,.3)),Beast('bat'),Beast('boa',col=(.7,.1,.4),col2=(1,.6,.8)),Beast('frog',col=(.2,.5,.2))]
cells=[]
for r in rigs:
    for an,tt in(('idle',0),('walk',.0),('walk',.3),('attack',.4),('attack',.62),('cast',.5) if isinstance(r,Humanoid) else ('hit',0),('die',.4),('die',1)):
        d=1; yaw=RZ(math.radians(135-45*d)); Mx=r.pose(an,tt); cells.append([(me,yaw@Mx[b],False) for b,me in r.meshes.items()])
fr=render_cells(cells,170,170,85,130)
W=np.vstack([np.hstack(fr[i*8:i*8+8]) for i in range(len(rigs))]); bg=np.full(W.shape[:2]+(3,),70.); a=W[...,3:]/255.
Image.fromarray((bg*(1-a)+W[...,:3]*a).astype(np.uint8)).save('/tmp/t.png'); print(time.time()-t)
