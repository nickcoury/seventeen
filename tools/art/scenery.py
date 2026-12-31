"""Static props, wall blocks and item icons. Two atlases: props, icons."""
import sys; sys.path.insert(0,'tools/art')
from rig import *
I=Matrix.Identity(4)
P={}   # name -> fn(m)
def prop(n):
    def d(fn): P[n]=fn; return fn
    return d
wood=lambda c=(.3,.18,.1):mat(c,.75,0,0,18,.4)
stone=lambda c=(.36,.35,.36):mat(c,.85,0,0,15,.24,bump=.6)
gold=lambda:mat((.85,.6,.18),.25,.95,0,9,.2)
iron=lambda:mat((.3,.31,.35),.35,.9,0,9,.3)
glow=lambda c,e=6:mat(c,.5,0,e,1,0)
rnd=random.Random(17)
def tree_conifer(m,snow=False,s=1):
    m.tube([(0,0,0),(0,0,2.9*s)],[.12*s,.02],wood((.2,.12,.08)),8); lf=mat((.06,.16,.09) if not snow else (.09,.2,.17),.9,0,0,20,.5,bump=1); sn=mat((.85,.9,1),.7,0,0,9,.1)
    for i in range(8):
        z=.55*s+i*.31*s; r=(.85-.092*i)*s
        for k in range(9): 
            a=k*2*PI/9+i*.5; q=r*rnd.uniform(.8,1.1); m.tube([(0,0,z+.24*s),(q*.55*C(a),q*.55*S(a),z+.08*s),(q*C(a),q*S(a),z-.12*s)],[.07*s,.14*s,.01],lf,6,True,.45)
            if snow and k%2==0: m.tube([(q*.2*C(a),q*.2*S(a),z+.25*s),(q*.75*C(a),q*.75*S(a),z+.07*s)],[.05,.07*s],sn,6,True,.4)
def branches(m,p,d,r,n,mt,leaf=None,ln=.55):
    p=Vector(p); d=Vector(d); q=p+d*ln; m.tube([p,p+d*ln*.5+Vector((rnd.uniform(-.04,.04),rnd.uniform(-.04,.04),0)),q],[r,r*.8,r*.62],mt,7)
    if n==0:
        if leaf: m.rock(q,(.3,.3,.22),leaf,rnd.randint(0,99),.7,2,2.5)
        return
    for _ in range(rnd.choice((2,3))): 
        e=(d+Vector((rnd.uniform(-.8,.8),rnd.uniform(-.8,.8),rnd.uniform(-.1,.45)))).normalized(); branches(m,q,e,r*.6,n-1,mt,leaf,ln*.8)
P['pine']=lambda m:tree_conifer(m); P['pine2']=lambda m:tree_conifer(m,s=.8); P['snowpine']=lambda m:tree_conifer(m,True); P['snowpine2']=lambda m:tree_conifer(m,True,.75)
P['deadtree']=lambda m:branches(m,(0,0,0),(0,0,1),.13,3,wood((.2,.16,.14)),None,.75)
P['deadtree2']=lambda m:branches(m,(0,0,0),(.15,.1,1),.11,3,wood((.13,.1,.11)),None,.65)
P['oak']=lambda m:branches(m,(0,0,0),(0,0,1),.14,2,wood((.24,.15,.1)),mat((.45,.2,.05),.9,0,0,26,.5,bump=1),.8)
P['oak2']=lambda m:branches(m,(0,0,0),(.1,0,1),.13,2,wood((.24,.15,.1)),mat((.3,.24,.06),.9,0,0,26,.5,bump=1),.75)
P['jungle']=lambda m:branches(m,(0,0,0),(0,0,1),.2,2,wood((.2,.17,.1)),mat((.05,.2,.06),.8,0,0,26,.5,bump=1),1.0)
P['willow']=lambda m:(branches(m,(0,0,0),(.05,0,1),.18,2,wood((.18,.15,.11)),mat((.1,.22,.12),.8,0,0,26,.5,bump=1),.85),[m.tube([(.7*C(a),.7*S(a),1.9),(.85*C(a),.85*S(a),1.2),(.85*C(a),.85*S(a),.6)],[.03,.05,.004],mat((.12,.26,.12),.8),5) for a in [i*.45 for i in range(14)]])
def palm(m):
    m.tube([(0,0,0),(.08,0,.8),(.25,0,1.6),(.3,0,2.1)],[.12,.09,.08,.07],wood((.4,.28,.17)),9); g=mat((.16,.34,.1),.6,0,0,20,.4)
    for k in range(10): a=k*2*PI/10; m.tube([(.3,0,2.1),(.3+.45*C(a),.45*S(a),2.3),(.3+.85*C(a),.85*S(a),2.05),(.3+1.0*C(a),1.0*S(a),1.7)],[.03,.11,.09,.005],g,5,True,.15)
P['palm']=palm
def fern(m,c=(.1,.28,.1),h=.5,n=12):
    g=mat(c,.7,0,0,20,.4)
    for k in range(n): a=k*2.4; r=rnd.uniform(.25,.45); m.tube([(0,0,0),(r*.5*C(a),r*.5*S(a),h*rnd.uniform(.7,1)),(r*C(a),r*S(a),h*.4)],[.02,.05,.003],g,4,True,.25)
P['fern']=fern; P['grass']=lambda m:fern(m,(.3,.32,.12),.35,16); P['cactus']=lambda m:(m.tube([(0,0,0),(0,0,.6),(0,0,1.15)],[.14,.15,.08],mat((.18,.36,.16),.7,0,0,30,.3),9),m.tube([(0,.1,.45),(0,.32,.5),(0,.34,.85)],[.07,.08,.06],mat((.18,.36,.16),.7,0,0,30,.3),8),m.tube([(0,-.1,.6),(0,-.28,.65),(0,-.3,.9)],[.06,.07,.05],mat((.18,.36,.16),.7,0,0,30,.3),8))
for nm,c,sd in(('rock',(.33,.32,.33),1),('rock2',(.33,.32,.33),4),('sandrock',(.6,.43,.27),2),('mossrock',(.22,.28,.17),3),('ashrock',(.12,.1,.12),5),('snowrock',(.62,.7,.8),6)):
    P[nm]=(lambda c,sd:lambda m:(m.rock((0,0,.18),(.42,.36,.34),stone(c),sd,.5,4,1.5),m.rock((.35,.2,.08),(.18,.2,.16),stone(c),sd+9,.5,3,1.5)))(c,sd)
P['spire']=lambda m:[m.rock((x,y,h*.4),(r,r,h*.62),stone((.1,.08,.11)),i,.4,3,1.5) for i,(x,y,r,h) in enumerate([(0,0,.3,2.2),(.3,.15,.2,1.2),(-.2,.28,.18,.9)])]
P['crystal']=lambda m:[m.tube([(x,y,0),(x+dx,y+dy,h*.8),(x+dx*1.1,y+dy*1.1,h)],[.1*h+.03,.12*h+.03,.004],mat((.35,.7,1),.12,.1,.8,6,.3),6,smooth=False) for x,y,dx,dy,h in [(0,0,.1,0,1.1),(.12,.15,.3,.2,.7),(-.15,.05,-.3,.1,.8),(0,-.18,.05,-.3,.6)]]
P['tomb']=lambda m:(m.box((0,0,.35),(.14,.46,.7),stone()),m.torus((0,0,.7),.2,.07,stone(),rot=(0,PI/2,0)),m.box((0,0,.03),(.34,.62,.08),stone()))
P['tomb2']=lambda m:(m.box((0,0,.4),(.12,.12,.95),stone(),rot=(.1,.05,0)),m.box((0,0,.6),(.12,.5,.12),stone(),rot=(.1,.05,0)),m.box((0,0,.04),(.4,.5,.1),stone()))
P['coffin']=lambda m:(m.box((0,0,.17),(.5,1.1,.32),stone((.4,.38,.36))),m.box((.1,.05,.38),(.56,1.16,.1),stone((.45,.43,.4)),rot=(0,0,.12)),m.poly(star_pts(.18,.08),.04,gold(),T(.1,.05,.44)@RX(PI/2)))
def barrel(m,w=(.32,.19,.1)):
    m.lathe([(.17,0),(.22,.15),(.235,.3),(.22,.45),(.17,.58)],wood(w),14); [m.torus((0,0,z),.222,.014,iron(),n=18,seg=5) for z in(.13,.45)]
P['barrel']=barrel
P['crate']=lambda m:(m.box((0,0,.25),(.5,.5,.5),wood((.38,.25,.14))),[m.box((x,y,.25),(.07,.07,.54),wood((.28,.17,.09))) for x in(-.24,.24) for y in(-.24,.24)],m.box((0,0,.5),(.56,.08,.04),wood((.28,.17,.09))))
P['urn']=lambda m:(m.lathe([(.08,0),(.18,.12),(.21,.28),(.1,.42),(.13,.5)],mat((.55,.28,.15),.5,0,0,14,.3),14),m.torus((0,0,.3),.205,.012,gold(),n=18,seg=5))
def chest(m,op=False,g=False):
    w=wood((.36,.17,.09)) if not g else mat((.55,.08,.2),.3,.6,0,60,.3,'sequin'); b=gold() if g else iron(); s=1.15 if g else 1
    m.box((0,0,.17*s),(.4*s,.62*s,.32*s),w); 
    if op: m.box((-.27*s,0,.42*s),(.1*s,.62*s,.4*s),w,rot=(0,-.35,0)); m.box((0,0,.33*s),(.34*s,.56*s,.02),mat((.02,.02,.02),.9,0,0,1,0)); [m.box((-.27*s,y*s,.42*s),(.12*s,.05,.42*s),b,rot=(0,-.35,0)) for y in(-.24,.24)]
    else:
        m.tube([(0,-.31*s,.33*s),(0,.31*s,.33*s)],.2*s,w,14,True,.7); [m.torus((0,y*s,.33*s),.2*s,.022,b,rot=(PI/2,0,0),n=18,seg=5) for y in(-.24,.24)]; m.box((.21*s,0,.33*s),(.03,.1,.13),gold())
    [m.box((0,y*s,.17*s),(.42*s,.05,.33*s),b) for y in(-.24,.24)]
P['chest']=chest; P['chest_open']=lambda m:chest(m,True); P['gchest']=lambda m:chest(m,False,True); P['gchest_open']=lambda m:chest(m,True,True)
def flame(m,z,s=1): 
    for c,k in(((1,.32,.04),1),((1,.7,.2),.62)): m.lathe([(.0,0),(.1*s*k,.08*s*k),(.07*s*k,.2*s*k),(.001,.42*s*k)],glow(c,4),8,(0.02*k,0.02*k,z))
P['torch']=lambda m:(m.tube([(0,0,0),(0,0,1.1)],[.045,.035],iron(),8),m.lathe([(.03,1.05),(.12,1.2),(.13,1.26)],iron(),10),flame(m,1.2),[m.tube([(0,0,.12),(.2*C(a),.2*S(a),0)],.02,iron(),6) for a in(0,2.1,4.2)])
P['brazier']=lambda m:(m.lathe([(.2,0),(.08,.08),(.07,.42),(.3,.62),(.32,.7)],iron(),14),flame(m,.62,1.7))
P['campfire']=lambda m:([m.tube([(0,0,.12),(.34*C(a),.34*S(a),.03)],.05,wood((.16,.09,.05)),7) for a in [i*PI/3 for i in range(6)]],[m.rock((.42*C(a),.42*S(a),.05),.1,stone(),i,.3,2) for i,a in enumerate([i*PI/4.5 for i in range(9)])],flame(m,.08,1.8))
def lamp(m,c=(1,.75,.4)): m.tube([(0,0,0),(0,0,1.5),(.1,0,1.62),(.22,0,1.58)],[.05,.035,.03,.02],iron(),8); m.ball((.22,0,1.45),.1,glow(c,5)); m.torus((.22,0,1.53),.08,.02,iron(),n=12,seg=5)
P['lamp']=lamp; P['lamp_pink']=lambda m:lamp(m,(1,.25,.6)); P['lamp_blue']=lambda m:lamp(m,(.3,.6,1))
def column(m,c=(.42,.4,.4),h=2.0,br=False): 
    m.box((0,0,.07),(.52,.52,.14),stone(c)); m.lathe([(.2,.14),(.17,.24),(.165,h-.2),(.2,h-.1)] if not br else [(.2,.14),(.17,.24),(.165,h*.4),(.1,h*.46)],stone(c),16)
    if not br: m.box((0,0,h-.04),(.48,.48,.14),stone(c))
P['column']=column; P['brokencolumn']=lambda m:(column(m,br=True),m.tube([(.4,-.3,.16),(.6,.35,.16)],.16,stone((.42,.4,.4)),12)); P['sandcolumn']=lambda m:column(m,(.62,.46,.3)); P['mosscolumn']=lambda m:column(m,(.24,.3,.2)); P['goldcolumn']=lambda m:(column(m,(.35,.05,.09)),m.torus((0,0,.3),.18,.03,gold()),m.torus((0,0,1.7),.18,.03,gold())); P['icecolumn']=lambda m:column(m,(.5,.68,.85))
def statue(m,c=(.4,.4,.42)):
    st=stone(c); m.box((0,0,.2),(.6,.6,.4),st); 
    r=Humanoid(skin=c,cloth=c,pants=c,boots=c,trim=c,flare=1.6,hair=c,hairlen=1); X=r.pose('cast',.45)
    for b,me in r.meshes.items(): 
        bm2=bmesh.new(); bm2.from_mesh(me); bm2.transform(T(0,0,.4)@X[b]); n0=len(m.bm.verts); tmp=bpy.data.meshes.new('t'); bm2.to_mesh(tmp); m.bm.from_mesh(tmp); m.bm.verts.ensure_lookup_table(); i=m._slot(st)
        for v in m.bm.verts[n0:]:
            for f in v.link_faces: f.material_index=i
P['statue']=statue; P['sandstatue']=lambda m:statue(m,(.62,.46,.3)); P['goldstatue']=lambda m:statue(m,(.7,.5,.15))
P['bones']=lambda m:([m.tube([(rnd.uniform(-.3,.3),rnd.uniform(-.3,.3),.03),(rnd.uniform(-.3,.3),rnd.uniform(-.3,.3),.05)],.02,mat((.75,.7,.55),.6),6) for _ in range(8)],m.ball((.1,-.1,.08),(.09,.075,.085),mat((.75,.7,.55),.6)),m.ball((.17,-.13,.09),.02,mat((.01,.01,.01),.9)),m.ball((-.2,.2,.07),(.08,.07,.075),mat((.7,.66,.5),.6)))
P['skulls']=lambda m:[m.ball((.13*l*C(a)+.02,.13*l*S(a),.08+.12*(3-l)),(.085,.07,.08),mat((.7,.65,.5),.6,0,0,20,.3)) for l in range(4) for a in [k*2*PI/max(1,l*5) for k in range(max(1,l*5))]]
def house(m,wc,rc,snow=False,s=1):
    w,d,h=2.2*s,1.8*s,1.15*s; m.box((0,0,h/2),(w,d,h),mat(wc,.85,0,0,8,.25)); wd=wood((.2,.12,.07))
    for x in(-w/2,0,w/2):
        for y in(-d/2,d/2): m.box((x,y,h/2),(.1,.1,h+.02),wd)
    for z in(.06,h*.55,h): [m.box((0,y,z),(w+.05,.07,.09),wd) for y in(-d/2,d/2)]; [m.box((x,0,z),(.07,d+.05,.09),wd) for x in(-w/2,w/2)]
    rf=mat(rc,.8,0,0,14,.45,bump=.8); e=.25; ap=h+.95*s
    for y in(-1,1):
        L=math.hypot(d/2+e,ap-h+.25); an=math.atan2(ap-h+.25,d/2+e)
        m.box((0,y*(d/2+e)/2,(ap+h-.25)/2),(w+.4,L,.1),rf,rot=(-y*an,0,0))
        if snow: m.box((0,y*(d/2+e)/2,(ap+h-.25)/2+.07),(w+.38,L*.96,.07),mat((.85,.9,1),.7,0,0,6,.08),rot=(-y*an,0,0))
        else:
            for q in range(5): u=(q+.5)/5; m.box((0,y*(d/2+e)*(1-u),h-.25+(ap-h+.25)*u+.06),(w+.42,L/5.2,.04),rf,rot=(-y*(an+.08),0,0))
    m.poly([(-d/2,h),(0,ap-.06),(d/2,h)],w-.05,mat(wc,.85,0,0,8,.25),RZ(PI/2)); g=glow((1,.6,.2),2.2)
    m.box((w/2+.01,0,.42*s),(.05,.42*s,.84*s),wood((.28,.15,.08))); m.box((w/2+.02,.55*s,.65*s),(.04,.28,.32),g); m.box((w/2+.02,-.55*s,.65*s),(.04,.28,.32),g); [m.box((x,d/2+.02,.65*s),(.32,.04,.34),g) for x in(-.55*s,.55*s)]
    m.box((-.5*s,.35,ap-.05),(.26,.26,.7),stone())
P['house']=lambda m:house(m,(.55,.12,.08),(.13,.11,.1)); P['house2']=lambda m:house(m,(.62,.5,.32),(.32,.2,.1)); P['snowhouse']=lambda m:house(m,(.5,.1,.08),(.2,.16,.14),True); P['snowhouse2']=lambda m:house(m,(.3,.24,.2),(.2,.16,.14),True)
def adobe(m): 
    a=mat((.74,.55,.36),.9,0,0,6,.2); m.box((0,0,.7),(2.0,1.8,1.4),a,bev=.06,taper=.93); m.box((0,0,1.42),(1.7,1.5,.1),mat((.5,.36,.24),.9)); m.ball((-.3,-.2,1.4),(.6,.6,.55),mat((.1,.42,.5),.25,.3,0,40,.3,'sequin')); m.box((.97,0,.45),(.1,.5,.9),mat((.12,.05,.04),.9)); m.box((1.15,0,1.0),(.6,1.1,.05),mat((.75,.15,.25),.8),rot=(0,.3,0)); [m.box((x,.88,.85),(.3,.08,.35),glow((1,.6,.25),2)) for x in(-.4,.4)]
P['adobe']=adobe
def hut(m): 
    w=wood((.32,.22,.13)); [m.tube([(x,y,0),(x,y,.7)],.06,w,7) for x in(-.7,.7) for y in(-.7,.7)]; m.box((0,0,.72),(1.8,1.8,.1),w); m.box((0,0,1.15),(1.4,1.4,.8),mat((.42,.3,.16),.9,0,0,20,.4)); m.lathe([(1.15,0),(.6,.5),(.02,1.0)],mat((.45,.36,.16),.95,0,0,30,.5,bump=1),12,(0,0,1.5)); m.box((.71,0,1.05),(.05,.45,.65),glow((1,.55,.2),1.6)); [m.box((1.0+.14*i,0,.6-.16*i),(.12,.6,.05),w) for i in range(4)]
P['hut']=hut
def tent(m,c1=(.7,.28,.12),c2=(.8,.7,.45)):
    n=12
    for i in range(n):
        a0,a1=i*2*PI/n,(i+1)*2*PI/n; mt=mat(c1 if i%2 else c2,.85,0,0,10,.25); r=1.05; h=.75
        if i in(1,): continue
        q=[m.bm.verts.new(v) for v in((r*C(a0),r*S(a0),0),(r*C(a1),r*S(a1),0),(r*1.02*C(a1),r*1.02*S(a1),h),(r*1.02*C(a0),r*1.02*S(a0),h))]; m.bm.faces.new(q); m._fin(q,mt,False)
    for i in range(n):
        a0,a1=i*2*PI/n,(i+1)*2*PI/n; mt=mat(c1 if i%2 else c2,.85,0,0,10,.25)
        q=[m.bm.verts.new(v) for v in((1.2*C(a0),1.2*S(a0),.7),(1.2*C(a1),1.2*S(a1),.7),(0,0,1.6))]; m.bm.faces.new(q); m._fin(q,mt,False)
    m.tube([(0,0,1.5),(0,0,2.0)],.025,wood(),6); m.poly([(0,1.95),(.35,1.85),(0,1.75)],.01,mat((.8,.15,.4),.7)); m.ball((0,0,.5),.15,glow((1,.6,.2),3))
P['tent']=tent; P['tent2']=lambda m:tent(m,(.2,.35,.55),(.75,.72,.65))
def stall(m,c=(.7,.15,.2)):
    [m.tube([(x,y,0),(x,y,1.3 if x<0 else 1.05)],.035,wood(),7) for x in(-.35,.45) for y in(-.7,.7)]; m.box((.2,0,.45),(.5,1.4,.08),wood()); m.box((.2,0,.22),(.4,1.3,.4),wood((.24,.14,.08)))
    for i in range(6): m.box((.05,-.62+i*.25,1.22),(1.05,.25,.04),mat(c if i%2 else (.85,.8,.7),.85),rot=(0,.24,0))
    for i in range(7): m.ball((.2+.08*(i%2),-.55+i*.18,.54),.06,mat(rnd.choice([(.8,.2,.1),(.2,.6,.7),(.8,.6,.1),(.5,.2,.6)]),.3))
P['stall']=stall; P['stall2']=lambda m:stall(m,(.15,.35,.55))
P['anvil']=lambda m:(m.tube([(0,0,0),(0,0,.32)],[.22,.18],wood(),10),m.box((0,0,.4),(.2,.42,.16),iron()),m.tube([(0,.2,.43),(0,.44,.45)],[.07,.01],iron(),8),m.tube([(-.55,0,0),(-.55,0,.55)],[.32,.26],stone(),12),m.ball((-.55,0,.55),(.22,.22,.1),glow((1,.35,.05),4)))
P['well']=lambda m:(m.lathe([(.42,0),(.42,.45),(.3,.46),(.3,.2)],stone(),16),[m.tube([(0,y,0),(0,y,1.2)],.05,wood(),7) for y in(-.42,.42)],m.box((.16,0,1.22),(.5,1.1,.05),wood((.35,.1,.07)),rot=(0,.6,0)),m.box((-.16,0,1.22),(.5,1.1,.05),wood((.35,.1,.07)),rot=(0,-.6,0)),m.ball((0,0,.3),(.28,.28,.05),glow((.15,.4,.7),.8)))
def wagon(m):
    c=mat((.75,.35,.08),.35,.2,0,6,.15); w=mat((.85,.8,.68),.4,.1,0,6,.1); m.box((0,0,.5),(2.1,.95,.5),c,bev=.12); m.box((-.05,0,.98),(1.95,.88,.5),w,bev=.16)
    [m.box((x,.45,1.02),(.4,.03,.28),mat((.1,.18,.25),.1,.4)) for x in(-.7,-.2,.3,.75)]; m.box((.93,0,1.02),(.04,.7,.3),mat((.1,.18,.25),.1,.4)); [m.tube([(x,y-.04,.24),(x,y+.04,.24)],.24,mat((.05,.05,.05),.8),14) for x in(-.65,.65) for y in(-.46,.46)]; [m.ball((1.05,y,.5),.09,glow((1,.85,.5),3)) for y in(-.3,.3)]; m.poly(star_pts(.2,.09),.05,gold(),T(-.2,.48,.5)); m.box((-.2,0,1.32),(1.0,.6,.18),wood())
P['wagon']=wagon
def speaker(m): 
    b=mat((.07,.07,.08),.6); [m.box((0,0,.45+i*.9),(.6,.85-.06*i,.88),b,bev=.03) for i in range(2)]
    for z,r in((.3,.24),(.72,.12),(1.18,.22),(1.6,.12)): m.torus((.31,0,z),r,.025,iron(),rot=(0,PI/2,0)); m.ball((.28,0,z),(.05,r*.9,r*.9),mat((.13,.13,.15),.5)); m.ball((.32,0,z),(.03,r*.35,r*.35),gold())
P['speaker']=speaker
def piano(m):
    b=mat((.03,.03,.04),.12,.2,0,1,0); w=mat((.9,.9,.88),.3)
    m.poly([(-.7,-.55),(.75,-.55),(.75,.0),(.3,.35),(-.1,.6),(-.7,.6)],.22,b,T(0,0,.62)@RX(PI/2)); m.box((.0,.68,.6),(1.45,.24,.08),w); [m.box((-.66+i*.1,.63,.65),(.04,.14,.03),b) for i in range(14)]; [m.tube([(x,y,0),(x,y,.55)],[.03,.05],b,8) for x,y in((-.6,.5),(.6,.5),(0,-.4))]; m.poly([(-.7,-.55),(.75,-.55),(.75,.0),(.3,.35),(-.1,.55),(-.7,.55)],.04,b,T(0,-.35,1.05)@RX(PI/2+.75)); m.box((0,1.05,.35),(.6,.3,.08),mat((.4,.05,.1),.5)); [m.tube([(x,1.05,0),(x,1.05,.33)],.03,b,6) for x in(-.22,.22)]
P['piano']=piano
def mball(m,z=1.5,r=.42): 
    m.ball((0,0,z),r,mat((.75,.8,.92),.08,1,0,26,.3,'sequin'),seg=22); m.torus((0,0,z+r),.06,.02,gold(),n=10,seg=5)
P['mirrorball']=lambda m:(mball(m),m.lathe([(.3,0),(.28,.06),(.04,.1),(.04,1.1)],gold(),14))
P['waypoint']=lambda m:(m.lathe([(.98,0),(.98,.09),(.86,.12)],stone((.3,.3,.36)),32,smooth=False),m.torus((0,0,.11),.84,.035,gold(),n=36,seg=6),m.poly(star_pts(.8,.34),.05,mat((.55,.62,.8),.15,.9,0,30,.3,'sequin'),T(0,0,.13)@RX(PI/2)@RZ(.0)),m.torus((0,0,.14),.26,.02,gold()))
P['waypoint_on']=lambda m:(P['waypoint'](m),m.poly(star_pts(.7,.3),.05,glow((.25,.6,1),2.5),T(0,0,.15)@RX(PI/2)),m.ball((0,0,.16),(.2,.2,.05),glow((1,.9,.6),4)))
P['shrine']=lambda m:(m.lathe([(.4,0),(.36,.12),(.16,.2),(.13,.7),(.3,.85),(.32,.92)],stone((.4,.4,.46)),14),m.poly(star_pts(.26,.12),.08,glow((1,.75,.3),2.5),T(0,0,1.25)@RZ(-PI/4)),m.torus((0,0,.9),.31,.02,gold()))
P['shrine_off']=lambda m:(m.lathe([(.4,0),(.36,.12),(.16,.2),(.13,.7),(.3,.85),(.32,.92)],stone((.4,.4,.46)),14),m.poly(star_pts(.26,.12),.08,stone((.3,.3,.33)),T(0,0,1.25)@RZ(-PI/4)),m.torus((0,0,.9),.31,.02,gold()))
P['stash']=lambda m:(m.box((0,0,.42),(.6,1.0,.8),mat((.09,.09,.11),.5,0,0,30,.2)),[m.box((0,y,.42),(.64,.04,.84),iron()) for y in(-.48,0,.48)],[m.box((0,0,z),(.64,1.04,.04),iron()) for z in(.03,.82)],[m.ball((x,y,z),.05,gold()) for x in(-.3,.3) for y in(-.5,.5) for z in(.03,.82)],m.poly(star_pts(.18,.08),.02,gold(),T(.33,.24,.42)@RZ(PI/2)))
P['stairs']=lambda m:(m.box((0,0,.02),(1.5,1.5,.05),stone()),m.box((0,0,.05),(1.15,1.15,.03),mat((.005,.005,.008),1,0,0,1,0)),[m.box((.42-.2*i,0,.07-.012*i),(.17,1.1,.02),stone((.3*(1-.18*i),)*3)) for i in range(5)],m.box((-.68,0,.4),(.16,1.5,.8),stone()),m.box((0,-.68,.3),(1.5,.16,.6),stone()))
P['stairsup']=lambda m:([m.box((-.5+.22*i-.1,0,.55-.1*i),(.24,1.1,1.1-.2*i),stone()) for i in range(5)],m.box((-.75,0,.7),(.1,1.0,1.4),glow((.9,.8,.55),1.1)),[m.box((-.1,y,.5),(1.4,.12,1.0),stone()) for y in(-.62,.62)])
def cavemouth(m,c=(.3,.29,.3)): m.rock((-.35,0,.7),(1.0,1.25,1.1),stone(c),3,.4,4,1.2); m.tube([(.55,0,.0),(.5,0,.35),(.3,0,.75)],[.5,.52,.2],mat((.004,.004,.006),1,0,0,1,0),14); [m.rock((.55,y,.35),(.28,.24,.6),stone(c),i,.4,3) for i,y in enumerate((-.68,.68))]
P['cave']=cavemouth; P['sandcave']=lambda m:cavemouth(m,(.6,.43,.27)); P['icecave']=lambda m:cavemouth(m,(.55,.68,.82))
def gate(m,c,g): [m.box((0,y,1.0),(.5,.4,2.0),stone(c)) for y in(-.85,.85)]; m.box((0,0,2.1),(.6,2.3,.4),stone(c)); m.box((-.05,0,.95),(.1,1.35,1.9),glow(g,.8)); m.poly(star_pts(.3,.13),.12,gold(),T(.3,0,2.12)@RZ(PI/2))
P['gate']=lambda m:gate(m,(.36,.35,.36),(.03,.03,.06)); P['sandgate']=lambda m:gate(m,(.62,.46,.3),(.04,.02,.02)); P['mossgate']=lambda m:gate(m,(.24,.3,.2),(.02,.05,.03)); P['deadgate']=lambda m:gate(m,(.13,.1,.13),(.6,.05,.05)); P['icegate']=lambda m:gate(m,(.5,.62,.78),(.05,.1,.25))
def banner(m,c): m.tube([(0,0,0),(0,0,1.9)],.035,iron(),8); m.tube([(0,-.3,1.85),(0,.3,1.85)],.02,gold(),6); m.poly([(-.26,1.82),(.26,1.82),(.26,.8),(0,.6),(-.26,.8)],.025,mat(c,.8,0,0,10,.25),RZ(PI/2)); m.poly(star_pts(.15,.065),.04,gold(),T(0,0,1.35)@RZ(PI/2))
P['banner']=lambda m:banner(m,(.6,.06,.12)); P['banner2']=lambda m:banner(m,(.1,.2,.5)); P['banner3']=lambda m:banner(m,(.08,.08,.1))
P['fence']=lambda m:([m.box((0,y,.35),(.07,.09,.75),wood((.3,.21,.14)),rot=(rnd.uniform(-.07,.07),0,0)) for y in(-.45,-.15,.15,.45)],[m.box((.05,0,z),(.04,1.1,.07),wood((.3,.21,.14))) for z in(.25,.52)])
P['fence_r']=lambda m:([m.box((x,0,.35),(.09,.07,.75),wood((.3,.21,.14))) for x in(-.45,-.15,.15,.45)],[m.box((0,.05,z),(1.1,.04,.07),wood((.3,.21,.14))) for z in(.25,.52)])
P['boat']=lambda m:(m.poly([(-1.1,.45),(-.8,.05),(.7,.05),(1.2,.6),(.6,.4),(-.6,.38)],.7,wood((.3,.17,.1))),m.tube([(0,0,.2),(0,0,2.1)],.045,wood(),7),m.poly([(.05,2.0),(.9,.75),(.05,.7)],.02,mat((.8,.75,.65),.9)))
P['mic']=lambda m:(m.lathe([(.2,0),(.18,.04),(.02,.06),(.018,1.15)],gold(),12),m.ball((0,0,1.22),(.06,.06,.08),iron()))
P['mirror']=lambda m:(m.box((0,0,.95),(.1,.9,1.8),gold(),bev=.03),m.box((.05,0,.95),(.04,.74,1.6),mat((.7,.78,.9),.06,1,0,4,.1)))
P['rug']=lambda m:(m.box((0,0,.01),(1.6,1.6,.02),mat((.45,.05,.1),.9,0,0,20,.3)),m.torus((0,0,.025),.55,.03,mat((.8,.6,.2),.8)))
P['curtain']=lambda m:([m.tube([(0,-.6+i*.15,0),(0,-.6+i*.15,1.9)],[.11,.085],mat((.5,.03,.07),.6,0,0,8,.25),8) for i in range(9)],m.tube([(0,-.75,1.95),(0,.75,1.95)],.04,gold(),8))
P['cage']=lambda m:([m.tube([(.4*C(a),.4*S(a),0),(.4*C(a),.4*S(a),1.3)],.022,iron(),5) for a in [i*PI/6 for i in range(12)]],m.torus((0,0,1.3),.4,.03,iron()),m.torus((0,0,.03),.4,.03,iron()),m.lathe([(.4,1.3),(.02,1.65)],iron(),12))
P['shard']=lambda m:(m.poly([(-.12,0),(.1,.05),(.16,.5),(-.02,.75),(-.18,.4)],.07,mat((.75,.85,1),.05,1,1.2,20,.3,'sequin'),RZ(-PI/4)),)
P['altar']=lambda m:(m.box((0,0,.3),(.8,1.4,.6),stone((.3,.28,.33))),m.box((0,0,.64),(.95,1.55,.1),stone((.4,.38,.42))),[m.tube([(x,y,.68),(x,y,.9)],.035,mat((.85,.8,.7),.6),7) for x,y in((.3,.6),(.3,-.6),(-.3,.6))],[m.ball((x,y,.95),(.025,.025,.05),glow((1,.6,.2),7)) for x,y in((.3,.6),(.3,-.6),(-.3,.6))])
P['egg']=lambda m:[m.ball((x,y,.16),(.13,.13,.18),mat((.6,.55,.65),.35,0,0,10,.3)) for x,y in((0,0),(.2,.1),(-.08,.22),(.1,-.2))]
P['stump']=lambda m:(m.tube([(0,0,0),(0,0,.35)],[.28,.2],wood((.25,.17,.1)),10),m.tube([(0,0,.35),(0,0,.36)],.18,wood((.5,.36,.2)),10))
P['shroom']=lambda m:[(m.tube([(x,y,0),(x,y,h)],.04,mat((.8,.75,.65),.6),7),m.lathe([(r,0),(r*.8,r*.5),(.01,r*.8)],mat((.2,.7,.8),.4,0,.8,8,.3),10,(x,y,h))) for x,y,h,r in((0,0,.55,.25),(.25,.12,.3,.16),(-.1,.28,.38,.15))]
P['lily']=lambda m:([m.lathe([(r,.0),(r*.98,.015),(.01,.02)],mat((.12,.34,.13),.4),12,(x,y,0)) for x,y,r in((0,0,.35),(.45,.2,.22),(-.2,.45,.25))],m.ball((0,0,.08),(.1,.1,.07),mat((.9,.5,.7),.5)))
def bulbs(m,pts,cs=((1,.2,.15),(.2,1,.3),(1,.8,.2),(.3,.5,1)),r=.05): [m.ball(p,r,glow(cs[i%len(cs)],3),seg=8) for i,p in enumerate(pts)]
def xtree(m,s=1): tree_conifer(m,False,s); bulbs(m,[((.85-.092*i)*s*.93*C(a),(.85-.092*i)*s*.93*S(a),(.5+i*.31)*s) for i in range(7) for a in [k*2*PI/7+i*.9 for k in range(7)]]); m.poly(star_pts(.2*s,.085*s),.05,glow((1,.8,.3),3),T(0,0,3.0*s)@RZ(-PI/4))
P['xtree']=xtree; P['xtree2']=lambda m:xtree(m,.72)
def gift(m,c,r): m.box((0,0,.2),(.42,.42,.4),mat(c,.5,0,0,14,.15)); [m.box((0,0,.2),d,mat(r,.3,.3)) for d in((.44,.09,.42),(.09,.44,.42))]; [m.torus((x,0,.45),.07,.022,mat(r,.3,.3),rot=(PI/2,0,0),n=12,seg=5) for x in(-.07,.07)]
P['gift']=lambda m:gift(m,(.65,.05,.1),(.9,.7,.25)); P['gift2']=lambda m:gift(m,(.08,.35,.2),(.85,.85,.88)); P['gift3']=lambda m:gift(m,(.12,.2,.6),(.9,.3,.5))
def candycane(m): 
    pts=[(0,0,z) for z in np.linspace(0,1.15,9)]+[(0,.22-.22*C(a),1.15+.22*S(a)) for a in np.linspace(.4,PI*1.05,7)]
    for i in range(len(pts)-1): m.tube([pts[i],pts[i+1]],.065,mat((.75,.04,.07) if i%2 else (.92,.9,.88),.25),9)
P['candycane']=candycane
def gbhouse(m): house(m,(.52,.28,.1),(.6,.36,.16),True,.92); [m.ball((1.05,y,.95),.07,mat(c,.2)) for y,c in((-.6,(.8,.1,.1)),(-.2,(.1,.6,.2)),(.2,(.9,.7,.1)),(.6,(.8,.1,.5)))]; [m.ball((x,.86,.95),.07,mat(c,.2)) for x,c in((-.7,(.1,.6,.2)),(-.2,(.8,.1,.1)),(.3,(.9,.7,.1)),(.75,(.8,.1,.5)))]
P['gbhouse']=gbhouse
P['jukebox']=lambda m:(m.box((0,0,.45),(.45,.8,.9),wood((.35,.12,.07)),bev=.04),m.tube([(-.2,0,.88),(.2,0,.88)],.4,wood((.35,.12,.07)),18),[m.torus((.23,0,.88),r,.03,glow(c,3),rot=(0,PI/2,0),n=24,seg=6) for r,c in((.36,(1,.3,.6)),(.28,(1,.75,.2)),(.2,(.3,.8,1)))],m.box((.235,0,.35),(.03,.6,.4),glow((1,.55,.15),1.5)),[m.box((.25,y,.35),(.03,.03,.42),gold()) for y in(-.2,0,.2)])
def neon(m,c): m.box((0,0,.9),(.12,.12,1.8),mat((.05,.05,.07),.4,.5)); [m.box((x,y,.95),(.02,.02,1.6),glow(c,4)) for x in(-.07,.07) for y in(-.07,.07)]; m.box((0,0,.03),(.4,.4,.06),mat((.08,.08,.1),.4,.5))
P['neon_pink']=lambda m:neon(m,(1,.15,.55)); P['neon_cyan']=lambda m:neon(m,(.1,.75,1))
P['flag1']=lambda m:flag(m,(.85,.3,.5),(.12,.1,.3),(.85,.3,.5)); P['flag2']=lambda m:flag(m,(.1,.5,.5),(.95,.75,.2),(.1,.5,.5)); P['flag3']=lambda m:flag(m,(.95,.5,.1),(.4,.15,.5),(.95,.5,.1))
def flag(m,a,b,c): m.tube([(0,0,0),(0,0,2.3)],[.04,.025],mat((.8,.8,.82),.3,.8),8); m.ball((0,0,2.33),.05,gold()); [m.poly([(.02,2.22-i*.22),(.35,2.27-i*.22),(.7,2.18-i*.22),(1.0,2.22-i*.22),(1.0,2.0-i*.22),(.7,1.96-i*.22),(.35,2.05-i*.22),(.02,2.0-i*.22)],.03,mat(q,.8,0,0,8,.15),RZ(-PI/4)) for i,q in enumerate((a,b,c))]
P['podium']=lambda m:([m.box((0,y,h/2),(.7,.62,h),mat((.15,.2,.55),.3,.2,0,40,.3,'sequin')) for y,h in((0,.8),(.64,.5),(-.64,.35))],[m.box((.36,y,h*.55),(.02,.2,.2),gold()) for y,h in((0,.8),(.64,.5),(-.64,.35))])
P['trophy']=lambda m:(m.box((0,0,.25),(.5,.5,.5),stone((.2,.2,.3))),m.tube([(0,0,.5),(0,0,.9),(0,0,1.25)],[.12,.05,.08],mat((.75,.88,1),.05,.3,.5,6,.2),12),m.ball((0,0,1.38),(.14,.14,.19),mat((.75,.88,1),.05,.3,1.2,20,.2,'sequin')))
P['scoreboard']=lambda m:([m.tube([(0,y,0),(0,y,.7)],.05,iron(),7) for y in(-.7,.7)],m.box((0,0,1.35),(.12,1.8,1.3),mat((.04,.04,.09),.4)),[m.box((.07,-.45,1.8-.22*i),(.02,.6,.09),glow((.9,.9,1),1.2)) for i in range(5)],[m.box((.07,.5,1.8-.22*i),(.02,.12+.09*((i*7)%4),.09),glow((1,.75,.2),2.5)) for i in range(5)])
P['softbox']=lambda m:([m.tube([(0,0,.5),(.35*C(a),.35*S(a),0)],.02,iron(),6) for a in(0,2.1,4.2)],m.tube([(0,0,.4),(0,0,1.7)],.025,iron(),7),m.box((.12,0,1.75),(.25,.9,.7),mat((.05,.05,.05),.6),rot=(0,.35,0)),m.box((.255,0,1.7),(.02,.84,.64),glow((1,1,1),2.2),rot=(0,.35,0)))
P['filmcam']=lambda m:([m.tube([(0,0,1.0),(.45*C(a),.45*S(a),0)],.03,iron(),6) for a in(0,2.1,4.2)],m.box((0,0,1.2),(.55,.26,.34),mat((.05,.05,.06),.4,.4),bev=.02),m.tube([(.27,0,1.2),(.5,0,1.2)],[.1,.13],mat((.05,.05,.06),.4,.4),12),[m.tube([(x,-.05,1.52),(x,.05,1.52)],.17,mat((.06,.06,.07),.4),16) for x in(-.17,.17)],m.ball((-.29,.1,1.3),.03,glow((1,.1,.05),6)))
def wpiano(m): piano(m)
P['frame']=lambda m:(m.box((0,0,1.0),(.08,1.3,1.7),gold(),bev=.03),m.box((.05,0,1.0),(.03,1.1,1.5),mat((.9,.9,.93),.5)),m.ball((.08,-.12,1.1),(.03,.28,.38),mat((.72,.72,.78),.6)),m.ball((.10,.2,1.1),(.03,.2,.36),mat((.5,.5,.58),.6)),m.ball((.11,.4,1.08),(.03,.05,.06),mat((.5,.5,.58),.6)))
P['dchair']=lambda m:([m.tube([(-.25,y,0),(.25,y,.55)],.025,wood(),6) for y in(-.3,.3)],[m.tube([(.25,y,0),(-.25,y,.55)],.025,wood(),6) for y in(-.3,.3)],m.box((0,0,.56),(.5,.6,.04),mat((.05,.05,.06),.8)),[m.tube([(-.25,y,.5),(-.27,y,1.15)],.025,wood(),6) for y in(-.3,.3)],m.box((-.27,0,1.02),(.03,.64,.22),mat((.05,.05,.06),.8)),m.poly(star_pts(.08,.035),.02,gold(),T(-.245,0,1.02)@RZ(PI/2)))
P['cube']=lambda m:m.box((0,0,.3),(.6,.6,.6),mat((.93,.93,.95),.6,0,0,1,0),bev=.02)
P['holopad']=lambda m:(m.lathe([(.5,0),(.5,.1),(.4,.14)],mat((.07,.07,.1),.3,.6),24),m.torus((0,0,.13),.4,.025,glow((.1,.8,1),4),n=30,seg=6),m.poly(star_pts(.26,.11),.03,glow((.2,.8,1),3),T(0,0,.9)@RZ(-PI/4)))
P['server']=lambda m:(m.box((0,0,.9),(.6,.7,1.8),mat((.05,.05,.07),.35,.5),bev=.02),[m.box((.305,0,.25+i*.2),(.02,.55,.05),mat((.12,.12,.15),.4,.5)) for i in range(8)],[m.ball((.32,-.22+.07*j,.25+i*.2),.018,glow([(.1,1,.4),(.1,.7,1),(1,.2,.5)][(i*3+j*5)%3],5),seg=6) for i in range(8) for j in range((i*5)%4+2)])
P['ledwall']=lambda m:(m.box((0,0,1.0),(.14,1.7,1.9),mat((.03,.03,.05),.4,.5)),[m.box((.075,-.72+.18*i,1.0),(.02,.12,.25+.35*abs(S(i*1.3+1))*2),glow([(1,.15,.6),(.6,.2,1),(.1,.7,1)][i%3],3)) for i in range(9)])
P['ropepost']=lambda m:([(m.lathe([(.14,0),(.12,.04),(.025,.06),(.025,.8)],gold(),12,(0,y,0)),m.ball((0,y,.84),.05,gold())) for y in(-.45,.45)],m.tube([(0,-.45+.09*i,.76-.24*S(i*PI/10)) for i in range(11)],.035,mat((.6,.03,.1),.7),8))
P['ropepost_r']=lambda m:([(m.lathe([(.14,0),(.12,.04),(.025,.06),(.025,.8)],gold(),12,(x,0,0)),m.ball((x,0,.84),.05,gold())) for x in(-.45,.45)],m.tube([(-.45+.09*i,0,.76-.24*S(i*PI/10)) for i in range(11)],.035,mat((.6,.03,.1),.7),8))
P['snowmanp']=lambda m:(m.ball((0,0,.28),(.34,.34,.3),mat((.86,.9,.98),.8,0,0,9,.08)),m.ball((0,0,.72),.24,mat((.86,.9,.98),.8,0,0,9,.08)),m.ball((0,0,1.06),.17,mat((.86,.9,.98),.8,0,0,9,.08)),m.tube([(.15,0,1.06),(.32,0,1.04)],[.03,.003],mat((1,.38,.05),.5),7),[m.ball((.15,y,1.12),.02,mat((.02,.02,.02),.4)) for y in(-.06,.06)],m.lathe([(.18,1.18),(.18,1.2),(.12,1.205),(.12,1.4),(.01,1.41)],mat((.03,.03,.04),.4),14))
P['strawgoat']=lambda m:(m.tube([(-.5,0,.75),(0,0,.8),(.45,0,.85)],[.2,.24,.2],mat((.75,.55,.22),.95,0,0,40,.5),12),[m.tube([(x,y,.7),(x,y,0)],[.09,.07],mat((.75,.55,.22),.95,0,0,40,.5),8) for x in(-.4,.4) for y in(-.14,.14)],m.tube([(.45,0,.9),(.68,0,1.25),(.95,0,1.12)],[.14,.12,.05],mat((.75,.55,.22),.95,0,0,40,.5),10),[m.tube([(.66,y*.07,1.33),(.5,y*.14,1.6),(.2,y*.2,1.65),(.05,y*.22,1.4)],[.05,.045,.03,.01],mat((.8,.62,.28),.9,0,0,30,.4),8) for y in(-1,1)],[m.torus((x,0,.8),.235,.03,mat((.75,.04,.06),.5),rot=(0,PI/2,0),n=18,seg=6) for x in(-.25,.2)])
P['maypole']=lambda m:(m.tube([(0,0,0),(0,0,2.25)],[.05,.035],mat((.12,.36,.12),.8,0,0,30,.4),9),m.tube([(0,-.62,1.75),(0,.62,1.75)],.04,mat((.12,.36,.12),.8,0,0,30,.4),8),[m.torus((0,y,1.42),.26,.055,mat((.14,.42,.14),.9,0,0,30,.5),rot=(0,PI/2,0),n=22,seg=7) for y in(-.5,.5)],[m.ball((.05,y+.26*C(a),1.42+.26*S(a)),.05,mat(c,.5)) for y in(-.5,.5) for a,c in zip([i*PI/4 for i in range(8)],[(.95,.9,.3),(.9,.3,.5),(.95,.95,.95),(.3,.5,.95)]*2)],[m.ball((0,0,2.3),.09,mat((.95,.8,.2),.4))],[m.tube([(0,0,2.1),(.16*C(a),.16*S(a),1.5),(.3*C(a),.3*S(a),.75)],[.025,.03,.012],mat(c,.6),5,True,.4) for a,c in((.3,(.1,.3,.8)),(1.9,(.95,.8,.15)),(3.6,(.1,.3,.8)),(5,(.95,.8,.15)))])
P['metronome']=lambda m:(m.poly([(-.3,0),(.3,0),(.12,1.2),(-.12,1.2)],.42,wood((.36,.14,.07)),RZ(PI/2)),m.poly([(-.19,.18),(.19,.18),(.08,1.08),(-.08,1.08)],.02,mat((.85,.78,.6),.6),T(.22,0,0)@RZ(PI/2)),m.tube([(.25,0,.2),(.25,.3,1.25)],.016,iron(),6),m.box((.26,.17,.8),(.05,.12,.1),gold(),rot=(-.28,0,0)),m.box((0,0,.04),(.55,.72,.08),wood((.26,.1,.05))))
# walls: unit blocks; variants
def wall(kind,v):
    def f(m):
        h=1.7
        if kind=='stone': b=mat((.36,.34,.35),.9,0,0,2.2,0,'brick'); t=stone((.035,.033,.036))
        elif kind=='brick': b=mat((.33,.17,.13),.9,0,0,3.0,0,'brick'); t=stone((.035,.022,.02))
        elif kind=='sand': b=mat((.62,.45,.28),.9,0,0,1.9,0,'brick'); t=stone((.09,.06,.035))
        elif kind=='mirror': b=mat((.25,.5,.55),.18,.6,0,2.0,0,'tile'); t=stone((.015,.03,.035))
        elif kind=='moss': b=mat((.25,.3,.2),.9,0,0,1.7,0,'brick'); t=stone((.025,.035,.02))
        elif kind=='obsid': b=mat((.13,.1,.14),.35,.3,0,1.8,0,'brick'); t=stone((.012,.01,.014))
        elif kind=='theatre': b=mat((.42,.04,.07),.7,0,0,1.0,0,'tile'); t=stone((.025,.006,.008))
        elif kind=='disco': b=mat((.1,.05,.13),.25,.5,0,2.0,0,'tile'); t=stone((.02,.012,.025))
        elif kind=='neon': b=mat((.05,.06,.1),.25,.6,0,1.4,0,'tile'); t=stone((.012,.014,.022))
        elif kind=='gingerb': b=mat((.42,.21,.08),.85,0,0,1.6,0,'brick'); t=mat((.8,.84,.92),.8,0,0,9,.1)
        elif kind=='white': b=mat((.9,.9,.92),.6,0,0,1,0); t=b
        elif kind=='ice': b=mat((.42,.6,.8),.2,.1,0,1.6,0,'brick'); t=stone((.16,.22,.3))
        m.box((0,0,h/2),(1,1,h),b,bev=0); m.box((0,0,h),(1.0,1.0,.02),t,bev=0)
        g=gold()
        if kind=='theatre': [m.box((0,0,z),(1.03,1.03,.06),g,bev=0) for z in(.1,1.55)]
        if kind in('mirror','obsid'): m.box((0,0,1.5),(1.03,1.03,.05),iron() if kind=='obsid' else g,bev=0)
        if kind=='disco': [m.box((0,0,z),(1.03,1.03,.035),glow(c,3),bev=0) for z,c in((1.5,(1,.15,.55)),)]
        if kind=='neon': [m.box((0,0,z),(1.03,1.03,.03),glow(c,3),bev=0) for z,c in((1.52,(.1,.75,1)),(.12,(1,.1,.6)))]
        if kind=='gingerb': [m.ball((x,y,1.62),(.13,.13,.12),t) for x,y in [(.5,-.4+.2*i) for i in range(5)]+[(-.4+.2*i,.5) for i in range(5)]]
        if v and kind=='disco': [m.torus((.51 if ax else 0,0 if ax else .51,.85),.24,.03,glow([(.2,.7,1),(1,.8,.2)][v-1],3),rot=(0,PI/2,0) if ax else (PI/2,0,0),n=24,seg=6) for ax in(0,1)]
        elif v and kind=='neon': [m.box((.51 if ax else x,x if ax else .51,.85),(.02,.05,.3+.5*abs(S(i*2+v))) if ax else (.05,.02,.3+.5*abs(S(i*2+v))),glow([(1,.15,.6),(.1,.75,1)][i%2],3),bev=0) for ax in(0,1) for i,x in enumerate((-.3,-.15,0,.15,.3))]
        elif v and kind=='gingerb': [m.ball((.5,y,z),.07,mat(c,.2)) for y,z,c in((-.25,.5,(.8,.1,.1)),(.2,.9,(.1,.6,.2)),(-.1,1.2,(.9,.7,.1)))]; [m.ball((x,.5,z),.07,mat(c,.2)) for x,z,c in((-.25,.9,(.8,.1,.5)),(.2,.5,(.9,.7,.1)),(.1,1.25,(.8,.1,.1)))]
        elif kind=='white': pass
        elif v==1:
            if kind in('stone','brick','moss'): [m.tube([(.5,y,1.65),(.53,y+rnd.uniform(-.1,.1),rnd.uniform(.7,1.2))],[.05,.008],mat((.1,.2,.07),.9,0,0,30,.5),5) for y in [rnd.uniform(-.45,.45) for _ in range(7)]]; [m.tube([(x,.5,1.65),(x,.53,rnd.uniform(.7,1.2))],[.05,.008],mat((.1,.2,.07),.9,0,0,30,.5),5) for x in [rnd.uniform(-.45,.45) for _ in range(7)]]
            else: [m.poly(star_pts(.22,.1),.05,g if kind!='obsid' else glow((.8,.08,.05),1.5),T(*p)@RZ(r)) for p,r in(((.52,0,.95),PI/2),((0,.52,.95),0))]
        if v==2 and kind not in('disco','neon','gingerb','white'):
            c={'stone':(.36,.34,.35),'brick':(.33,.17,.13),'sand':(.62,.45,.28),'moss':(.25,.3,.2)}.get(kind)
            if c: [m.box((.5,0,h/2),(.1,.24,h),stone(c)),m.box((0,.5,h/2),(.24,.1,h),stone(c))]
            elif kind=='ice': [m.tube([(.5,y,1.7),(.52,y,1.7-rnd.uniform(.3,.8))],[.05,.003],mat((.7,.85,1),.1),6) for y in(-.4,-.2,0,.25,.4)]; [m.tube([(x,.5,1.7),(x,.52,1.7-rnd.uniform(.3,.8))],[.05,.003],mat((.7,.85,1),.1),6) for x in(-.4,-.2,0,.25,.4)]
            else: [m.box((.5,0,h/2),(.08,.16,h),g if kind!='obsid' else iron()),m.box((0,.5,h/2),(.16,.08,h),g if kind!='obsid' else iron())]
    return f
WK=['stone','brick','mirror','theatre','ice','disco','neon','gingerb','white']
for k in WK:
    for v in range(3): P[f'w_{k}{v}']=wall(k,v)
for k,c in(('moor',(.3,.3,.3)),('desert',(.62,.44,.28)),('fen',(.2,.26,.17)),('ash',(.12,.1,.13)),('snow',(.6,.7,.82))):
    for v in range(3):
        P[f'w_{k}{v}']=(lambda c,v,k:lambda m:(m.rock((0,0,.45),(.72,.72,.95),stone(c),v*5+len(k),.32,4,1.3),k=='snow' and m.rock((0,0,1.0),(.55,.55,.5),mat((.88,.92,1),.8,0,0,6,.08),v*5+len(k),.3,3,1.3)))(c,v,k)

# ---------- icons: modelled facing camera; built in XZ plane, rotated to view ----------
IC={}
def ic(n,fn): IC[n]=fn
def wp(w,ang=PI/4,fancy=0,dx=-.3): return lambda m:(weapon_mesh(m,w,None,fancy))
ICW=dict(sword=.42,bigsword=.5,dagger=.24,axe=.46,mace=.3,hammer=.35,wand=.2,scepter=.3,staff=.62,spear=.72,polearm=.72,bow=.42,xbow=.32)
def armor(c,k=0,metal=True):
    def f(m):
        a=mat(c,.3,.9,0,9,.25) if metal else mat(c,.7,0,0,14,.35); g=gold()
        m.tube([(0,0,-.3),(0,0,-.05),(0,0,.18),(0,0,.3)],[.2,.21,.27,.15],a,18,True,.6); [m.ball((x,0,.2),(.13,.11,.11),a) for x in(-.27,.27)]; m.torus((0,0,.3),.14,.03,g); m.torus((0,0,-.28),.2,.025,g)
        if k: m.poly(star_pts(.13,.055),.05,g,T(0,-.17,.05))
        if k>1: [m.tube([(x*.28,0,.28),(x*.42,0,.42)],[.05,.004],g,7) for x in(-1,1)]
    return f
def helm(c,k=0,metal=True):
    def f(m):
        a=mat(c,.28,.92,0,9,.2) if metal else mat(c,.75,0,0,14,.35); m.ball((0,0,.02),(.25,.24,.26),a); m.torus((0,0,-.03),.25,.03,gold()); m.box((0,-.24,-.12),(.05,.03,.2),a); [m.box((x*.19,-.08,-.17),(.08,.2,.24),a) for x in(-1,1)]
        if k==1: [m.tube([(x*.2,0,.12),(x*.36,0,.2),(x*.36,0,.42)],[.06,.045,.004],mat((.8,.72,.5),.5),8) for x in(-1,1)]
        if k==2: [m.tube([(x*.2,0,.05),(x*(.34+.04*i),0,.34-.12*i)],[.05,.006],mat((.92,.9,.82),.6),6,True,.4) for x in(-1,1) for i in range(3)]
        if k==3: [m.tube([(.2*C(a),.2*S(a),.1),(.26*C(a),.26*S(a),.4)],[.035,.004],gold(),6) for a in [i*PI/5 for i in range(10)]]
    return f
def boots(c,metal=False):
    def f(m):
        a=mat(c,.4,.85 if metal else 0,0,14,.3)
        for x,y in((-.13,.08),(.13,-.08)): m.tube([(x,y,.32),(x,y,.0),(x,y,-.17)],[.1,.075,.085],a,12); m.ball((x+.05,y-.02,-.2),(.16,.085,.08),a); m.box((x+.05,y-.02,-.29),(.32,.17,.09),mat((.75,.55,.2),.3,.8)); m.torus((x,y,.3),.1,.022,gold())
    return f
def gloves(c,metal=False):
    def f(m):
        a=mat(c,.45,.85 if metal else 0,0,14,.3)
        for x in(-.15,.15): m.tube([(x,0,-.3),(x,0,-.05)],[.13,.08],a,12); m.ball((x,0,.06),(.1,.06,.12),a); [m.limb((x-.07+i*.047,0,.12),(x-.075+i*.05,0,.26),.026,.02,a,7) for i in range(4)]; m.limb((x+(.09 if x<0 else -.09),0,.04),(x+(.15 if x<0 else -.15),0,.14),.028,.02,a,7); m.torus((x,0,-.28),.125,.022,gold())
    return f
def belt(c): return lambda m:(m.torus((0,0,0),.3,.06,mat(c,.5,0,0,16,.3),rot=(.5,0,0),n=28),m.poly(star_pts(.15,.065),.06,gold(),T(0,-.3,-.14)))
def ring(c,gem): return lambda m:(m.torus((0,0,-.05),.2,.045,mat(c,.2,1,0,8,.12),rot=(1.15,0,0),n=30,seg=10),m.ball((0,-.03,.17),(.09,.09,.08),mat(gem,.08,.2,.6,3,.2),seg=8))
def amu(c,gem,k=0): return lambda m:(m.torus((0,0,.12),.22,.015,mat(c,.2,1,0,8,.12),rot=(PI/2,0,0),n=30),m.poly(star_pts(.18,.08),.05,mat(c,.2,1,0,8,.12),T(0,0,-.17)) if k==0 else m.torus((0,0,-.17),.11,.03,mat(c,.2,1,0,8,.12),rot=(PI/2,0,0)),m.ball((0,-.04,-.17),.075,mat(gem,.08,.2,.8,3,.2)))
def potion(c,s=1): return lambda m:(m.lathe([(.05,-.28*s),(.19*s,-.22*s),(.22*s,-.05*s),(.12*s,.1*s),(.06*s,.16*s),(.06*s,.24*s)],mat(c,.08,.05,1.1,6,.25),18),m.tube([(0,0,.22*s),(0,0,.32*s)],[.055*s,.065*s],wood((.5,.35,.2)),10),m.ball((-.08*s,-.17*s,-.02),(.025,.02,.06),glow((1,1,1),2)))
def scroll(c): return lambda m:(m.box((0,0,0),(.36,.03,.44),mat((.85,.75,.55),.9,0,0,12,.2)),[m.tube([(-.23,0,z),(.23,0,z)],.05,mat(c,.5,.3),10) for z in(-.23,.23)],m.poly(star_pts(.1,.045),.04,mat(c,.4,.5),T(0,-.02,0)))
def tome(c): return lambda m:(m.box((0,0,0),(.42,.14,.54),mat(c,.6,0,0,14,.3)),m.box((.02,0,0),(.42,.1,.5),mat((.85,.78,.6),.9)),m.box((0,-.065,0),(.44,.03,.56),mat(c,.6,0,0,14,.3)),m.poly(star_pts(.14,.06),.04,gold(),T(0,-.09,0)))
def sequin(c,q): 
    def f(m):
        r=.12+.03*q; mt=mat(c,.06,.35,.25+.12*q,5,.2); n=5+q
        m.tube([(0,0,-r*1.1),(0,0,0),(0,0,r*.35),(0,0,r*.55)],[.004,r,r*.95,r*.6],mt,n if q<4 else 10,smooth=False)
        if q>=3: m.torus((0,0,.02),r*1.02,.018,gold())
    return f
def tone(col,i): 
    def f(m):
        s=mat((.33,.31,.35),.7,.1,0,9,.3); g=glow(col,2.2); m.rock((0,0,0),(.25,.1,.25),s,i,.18,3,1.5)
        k=i%6; m.ball((-.07+.02*(k%3),-.12,-.09),(.055,.03,.042),g); m.box((-.02+.02*(k%3),-.12,.03),(.018,.03,.24),g)
        if k>=2: m.box((.04+.02*(k%3),-.12,.13),(.1,.03,.03),g,rot=(0,.35,0))
        if k>=4: m.box((.04+.02*(k%3),-.12,.07),(.1,.03,.03),g,rot=(0,.35,0))
        if k%2: m.ball((.12,-.12,-.1),.022,g)
    return f
import colorsys
for w in ICW:
    ic(w,wp(w)); 
    if w in('axe',): ic('axe2',wp('axe',fancy=1))
SC=[((.38,.25,.15),False),((.42,.43,.46),True),((.78,.58,.2),True)]
for i,(c,mt) in enumerate(SC): ic(f'armor{i}',armor(c,i,mt)); ic(f'helm{i}',helm(c,[0,1,2][i],mt)); ic(f'boots{i}',boots([(.3,.17,.1),(.4,.41,.45),(.75,.1,.3)][i],i==1)); ic(f'gloves{i}',gloves([(.35,.2,.11),(.42,.43,.47),(.8,.78,.85)][i],i==1)); ic(f'belt{i}',belt([(.3,.17,.09),(.15,.15,.18),(.6,.08,.15)][i])); ic(f'shield{i}',(lambda i:lambda m:(m.ball((0,0,0),(.3,.07,.34),[wood(),iron(),mat((.12,.2,.5),.25,.7,0,50,.3,'sequin')][i],seg=20),m.torus((0,0,0),.31,.03,gold() if i else iron(),rot=(PI/2,0,0),n=28),m.poly(star_pts(.18,.075) if i else star_pts(.1,.09,8),.06,gold() if i else iron(),T(0,-.08,0))))(i))
ic('robe',armor((.3,.14,.45),1,False)); ic('crown',helm((.8,.6,.2),3)); ic('skullshield',lambda m:(m.ball((0,0,.05),(.24,.2,.24),mat((.76,.7,.55),.5,0,0,12,.3)),m.box((0,-.08,-.2),(.2,.15,.14),mat((.76,.7,.55),.5,0,0,12,.3)),[m.ball((x,-.18,.05),(.06,.05,.065),mat((.01,.01,.01),.9)) for x in(-.09,.09)]))
for i,(c,g) in enumerate([((.8,.6,.25),(.9,.1,.15)),((.78,.8,.85),(.2,.5,1)),((.75,.45,.3),(.2,.85,.35)),((.8,.6,.25),(.7,.25,.9))]): ic(f'ring{i}',ring(c,g)); ic(f'amu{i}',amu(c,g,i%2))
for n,c in(('hp',(.85,.04,.04)),('mp',(.06,.18,.9)),('rj',(.6,.1,.75)),('st',(.85,.8,.3)),('ad',(.1,.7,.3))): ic(n,potion(c)); ic(n+'s',potion(c,.72))
ic('scroll_tp',scroll((.15,.3,.8))); ic('scroll_id',scroll((.7,.15,.15))); ic('tome_tp',tome((.1,.2,.55))); ic('tome_id',tome((.5,.08,.1)))
GEMC=dict(ruby=(.9,.05,.1),sapphire=(.08,.25,.95),topaz=(.95,.65,.05),emerald=(.05,.75,.2),amethyst=(.55,.1,.85),diamond=(.85,.92,1),onyx=(.08,.07,.1))
for g,c in GEMC.items():
    for q in range(5): ic(f'{g}{q}',sequin(c,q))
for i in range(17): ic(f'tone{i}',tone(colorsys.hsv_to_rgb(i/17,.65,1),i))
ic('charm0',lambda m:(m.torus((0,0,0),.15,.04,gold(),rot=(PI/2,0,0)),m.poly(star_pts(.12,.05),.05,mat((.9,.3,.5),.3,.4,.4),T(0,-.02,0)))); ic('charm1',lambda m:(m.tube([(0,0,-.3),(0,0,.25)],[.04,.14],mat((.75,.7,.55),.5,0,0,14,.3),10),m.torus((0,0,.2),.13,.02,gold()))); ic('charm2',lambda m:(m.box((0,0,0),(.3,.12,.5),mat((.14,.1,.3),.3,.5,0,30,.4,'sequin')),m.poly(star_pts(.16,.07),.05,gold(),T(0,-.07,0)),m.torus((0,0,.3),.07,.02,gold(),rot=(PI/2,0,0))))
ic('jewel',lambda m:m.rock((0,0,0),(.17,.17,.2),mat((.25,.9,.8),.05,.4,.8,6,.3),7,.3,1,1,True)); ic('key',lambda m:(m.tube([(0,0,-.28),(0,0,.12)],.03,gold(),8),m.poly(star_pts(.14,.06),.05,gold(),T(0,0,.22)),[m.box((.06,0,z),(.1,.04,.04),gold()) for z in(-.25,-.16)]))
ic('gold',lambda m:[m.tube([(x,y,z),(x,y+.01,z+.045)],.1,gold(),12) for x,y,z in((0,0,-.1),(.15,.05,-.12),(-.14,.08,-.12),(.06,-.1,-.12),(.03,.02,-.05),(-.08,-.1,-.11),(.1,.1,-.06))])
ic('arrows',lambda m:[(m.tube([(x,0,-.32),(x*1.6,0,.28)],.012,wood(),6),m.poly([(-.04,0),(.04,0),(0,.1)],.02,iron(),T(x*1.6,0,.28)),m.poly([(-.04,-.02),(.04,-.02),(.03,.1),(-.03,.1)],.01,mat((.8,.1,.2),.8),T(x,0,-.32))) for x in(-.12,-.04,.05,.13)])
ic('mixer',lambda m:(m.box((0,0,0),(.62,.16,.5),wood((.3,.12,.07)),bev=.03),m.box((0,-.08,0),(.54,.03,.42),mat((.75,.72,.68),.3,.8)),[m.tube([(x,-.12,.12),(x,-.17,.12)],.035,mat((.1,.1,.12),.4),10) for x in(-.2,-.07,.06,.19)],[(m.box((x,-.1,-.08),(.012,.01,.18),mat((.02,.02,.02),.9)),m.box((x,-.12,z),(.05,.04,.03),glow(c,1.2))) for x,z,c in((-.2,-.05,(1,.2,.2)),(-.07,-.12,(1,.8,.1)),(.06,-.02,(.2,1,.3)),(.19,-.1,(.2,.5,1)))]))
ic('shard',lambda m:m.poly([(-.12,-.35),(.1,-.3),(.18,.1),(-.02,.36),(-.18,.05)],.07,mat((.75,.85,1),.05,1,.5,20,.3,'sequin')))
ic('quest_scroll',scroll((.75,.6,.15))); ic('heart',lambda m:(m.ball((-.09,0,.06),(.13,.1,.14),mat((.7,.05,.1),.2,.1,.8,8,.3)),m.ball((.09,0,.06),(.13,.1,.14),mat((.7,.05,.1),.2,.1,.8,8,.3)),m.tube([(0,0,.02),(0,0,-.26)],[.19,.01],mat((.7,.05,.1),.2,.1,.8,8,.3),12,True,.6)))
ic('guitar_pick',lambda m:m.poly([(-.2,.2),(.2,.2),(.23,.1),(.05,-.22),(-.05,-.22),(-.23,.1)],.05,mat((.9,.3,.5),.2,.3,.2,8,.2))); ic('sock',lambda m:(m.tube([(-.05,0,.3),(-.05,0,-.05),(.0,0,-.2),(.18,0,-.24)],[.12,.11,.12,.09],mat((.7,.05,.08),.8,0,0,30,.2),12),m.torus((-.05,0,.3),.12,.045,mat((.95,.95,.95),.9)))); ic('orb',lambda m:(m.ball((0,0,.05),.2,mat((.4,.6,1),.05,.2,1.2,5,.4)),m.lathe([(.16,-.3),(.1,-.2),(.14,-.1)],gold(),12)))
if __name__=='__main__':
    reset(24); names=[]; cells=[]
    def mk(fn): m=M(); fn(m); return m.mesh()
    big=[n for n in P if n.split('_')[0] in('pine','snowpine','house','house2','snowhouse','snowhouse2','adobe','hut','tent','tent2','jungle','palm','oak','oak2','willow','deadtree','deadtree2','gate','sandgate','mossgate','deadgate','icegate','wagon','boat','statue','sandstatue','goldstatue','cave','sandcave','icecave','spire','maypole','xtree','xtree2','gbhouse','flag1','flag2','flag3','scoreboard','softbox','frame','ledwall','server','strawgoat','stairsup','curtain','banner','banner2','banner3','column')]
    fr={}
    for grp,cw,ch,ax,ay in((big,380,380,190,290),([n for n in P if n not in big],240,300,120,210)):
        for i in range(0,len(grp),24):
            sub=grp[i:i+24]; r=render_cells([[(mk(P[n]),I,False)] for n in sub],cw,ch,ax,ay,'/tmp/props.png',32)
            for n,f in zip(sub,r):
                c=np.zeros((400,400,4),np.uint8); y=295-ay; x=200-ax; c[y:y+ch,x:x+cw]=f; fr[n]=c
    ns=list(fr); rr,sz=pack([fr[n] for n in ns],200,295,OUT+'/props.webp',2048,90); json.dump(dict(zip(ns,rr)),open(OUT+'/props.json','w'),separators=(',',':')); print('props',sz,flush=True)
    # icons: align model XZ plane to camera plane (x->R, z->U, y->-B)
    face=Matrix(((R[0],-B[0],U[0],0),(R[1],-B[1],U[1],0),(R[2],-B[2],U[2],0),(0,0,0,1))); face=face@RZ(0)
    tl=face@RX(.25)@RZ(.35); cs=[]; ns=list(IC)
    for n in ns:
        if n.rstrip('2') in ICW or n in ICW:
            w=n if n in ICW else 'axe'; k=.46/(ICW[w]+.08); cs.append([(mk(IC[n]),face@Matrix.Scale(k,4)@RY(-1.05)@T(-ICW[w]*(.33 if w=='axe' else .9 if w not in('staff','spear','polearm','bow','xbow') else .1),0,0)@(RX(.35)),False)])
        else: cs.append([(mk(IC[n]),tl@Matrix.Scale(1.02,4),False)])
    f=[]
    for i in range(0,len(cs),40): f+=render_cells(cs[i:i+40],96,96,48,48,'/tmp/icons.png',40)
    cols=12; W=np.zeros((-(-len(f)//cols)*96,cols*96,4),np.uint8)
    for i,x in enumerate(f): W[i//cols*96:i//cols*96+96,i%cols*96:i%cols*96+96]=x
    Image.fromarray(W).save(OUT+'/icons.webp',quality=90); json.dump({n:i for i,n in enumerate(ns)},open(OUT+'/icons.json','w')); print('icons',W.shape)
