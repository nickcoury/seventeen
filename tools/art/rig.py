"""Rigs: every rig returns (meshes{bone:mesh}, pose(anim,t)->{bone:Matrix})"""
from lib import *
def RX(a): return Matrix.Rotation(a,4,'X')
def RY(a): return Matrix.Rotation(a,4,'Y')
def RZ(a): return Matrix.Rotation(a,4,'Z')
def T(x,y,z): return Matrix.Translation((x,y,z))
def lerp(a,b,t): return a+(b-a)*t
def keys(t,ks):
    for (t0,v0),(t1,v1) in zip(ks,ks[1:]):
        if t<=t1: u=(t-t0)/(t1-t0) if t1>t0 else 1; u=u*u*(3-2*u); return lerp(v0,v1,u)
    return ks[-1][1]

SK=(.72,.48,.36)
class Humanoid:
    """parametric biped. see DEF for options"""
    DEF=dict(h=1,bulk=1,skin=SK,cloth=(.3,.3,.5),pants=None,boots=(.1,.07,.05),trim=(.8,.6,.2),flare=1,hair=None,hairlen=.0,beard=None,
      armor=0,helm=None,cape=None,skirt=None,bone=False,horns=None,eyes=None,claws=False,belly=0,hunch=0,wings=None,tail=None,kind='noise',
      shoulders=0,hat=None,weapon=None,shield=False,bow=False,staff=False,mask=None,wraps=False,legs='human',float_=False,arms=1,head=1,crest=None,glow=None,sleeve=1,collar=None,extra=None)
    def __init__(s,**k):
        s.o=o=dict(s.DEF); o.update(k); s.build()
    def build(s):
        o=s.o; b=o['bulk']; P={}; f=lambda n:P.setdefault(n,M())
        cl=mat(o['cloth'],.55,.0 if o['kind']!='sequin' else .75,0,60 if o['kind']=='sequin' else 18,.25,o['kind'])
        sk=mat(o['skin'],.6,0,0,20,.15); bo=mat(o['boots'],.45); tr=mat(o['trim'],.28,.9,0,9,.2)
        pa=mat(o['pants'],.6,0,0,20,.25) if o['pants'] else cl
        iron=mat(o['trim'] if o['armor']>1 else (.34,.35,.38),.32,.92,0,12,.3)
        bone=o['bone']; bn=mat(o['skin'],.55,0,0,16,.3)
        # pelvis + torso
        if bone:
            f('pel').ball((0,0,0),(.07,.1,.055),bn).ball((0,.07,.0),.045,bn).ball((0,-.07,0),.045,bn)
            t=f('tor'); t.tube([(0,0,0),(-.02,0,.18),(0,0,.36)],.024,bn)
            for i in range(5):
                z=.13+i*.045; w=.085+.028*S(i/4*PI*.8+.4)
                t.torus((.025,0,z),w*b,.0115,bn,rot=(0,.25,0),n=14,seg=5)
            t.limb((0,-.17*b,.34),(0,.17*b,.34),.022,.022,bn)
        else:
            f('pel').ball((0,0,.0),(.1*b,.125*b,.09),pa)
            t=f('tor'); t.tube([(0,0,-.02),(0,0,.12),(.01,0,.25),(0,0,.36)],[.105*b,.108*b,.135*b,.07*b],cl,14,True,.0+1.22)
            t.ball((0,0,.3),(.09*b,.18*b,.075),cl)
            if o['belly']: t.ball((.05,0,.08),(.16*o['belly'],.17*o['belly'],.15*o['belly']),sk if o['belly']>1 else cl)
            f('pel').torus((0,0,.045),.118*b,.018,tr,n=18,seg=6)
            if o['collar']: 
                cm=mat(o['collar'],.4,.4,0,40,.3)
                t.poly([(-.02,.3),(-.12,.36),(-.17,.52),(-.09,.47),(-.03,.40)],.26,cm)
        if o['wraps']:
            wm=mat([c*1.15 for c in o['skin']],.95,0,0,30,.35)
            for i in range(6): f('tor').torus((0,0,.02+i*.055),.118*b+.01*S(i),.016,wm,rot=(.2*S(i*2),.15*C(i*3),0),n=16,seg=5)
        # armor
        if o['armor']>=1:
            t=f('tor'); t.tube([(0,0,.02),(.012,0,.16),(.018,0,.27),(0,0,.355)],[.116*b,.122*b,.15*b,.085*b],iron if o['armor']>1 else mat([c*.6 for c in o['cloth']],.5,.1),14,True,1.2)
            t.poly([(.13*b,.30),(.17*b,.24),(.15*b,.12),(.12*b,.05)],.03,tr)
        sh=max(o['shoulders'],[0,0,.8,1.15][o['armor']])
        if sh:
            for y,n in((1,'uaL'),(-1,'uaR')):
                f(n).ball((0,y*.025,.005),(.075*sh*b,.075*sh*b,.065*sh),iron); f(n).torus((0,y*.03,-.03),.066*sh*b,.012,tr,n=14,seg=5)
                if sh>1: f(n).tube([(0,y*.05,.04),(0,y*.11,.12),(0,y*.10,.2)],[.03,.018,.002],tr,8)
        # head
        hd=f('hea'); hs=o['head']
        if bone:
            hd.ball((.01,0,.13),(.085,.072,.085),bn).box((.045,0,.055),(.07,.075,.05),bn,bev=.015)
            dk=mat((.01,.01,.01),.9,0,0,1,0); 
            e=mat(o['eyes'],.5,0,6,1,0) if o['eyes'] else dk
            for y in(-.03,.03): hd.ball((.078,y,.13),(.02,.019,.02),dk); 
            if o['eyes']:
                for y in(-.03,.03): hd.ball((.092,y,.13),.011,e)
        else:
            hd.tube([(0,0,-.03),(0,0,.07)],.042*b**.5,sk,8); hd.ball((.012,0,.125),(.082*hs,.074*hs,.095*hs),sk); hd.ball((.095*hs,0,.115),(.018,.012,.018),sk)
            if o['eyes']:
                e=mat(o['eyes'],.5,0,7,1,0)
                for y in(-.03,.03): hd.ball((.086*hs,y*hs,.14),.0135*hs,e)
            else:
                e=mat((.03,.03,.05),.3,0,0,1,0)
                for y in(-.03,.03): hd.ball((.085,y,.138),.011,e)
        if o['mask']: 
            mk=mat(o['mask'],.15,.9,0,1,0); hd.ball((.03,0,.125),(.078,.07,.09),mk)
        if o['hair']:
            hm=mat(o['hair'],.5,0,0,45,.35); hd.ball((-.02,0,.155),(.092,.088,.088),hm)
            if o['hairlen']:
                l=o['hairlen']; hd.tube([(-.055,0,.17),(-.09,0,.05),(-.10,0,-.08*l),(-.08,0,-.2*l)],[.07,.085,.075,.02],hm,10,True,.6)
                for y in(-1,1): hd.tube([(.0,y*.075,.17),(.01,y*.092,.05),(.02,y*.09,-.06*l)],[.035,.034,.01],hm,8)
        if o['beard']: 
            hm=mat(o['beard'],.7,0,0,45,.35); hd.ball((.06,0,.07),(.05,.062,.06),hm); hd.tube([(.075,0,.06),(.09,0,-.02),(.08,0,-.07)],[.05,.035,.006],hm,8)
        hk=o['helm']
        if hk:
            hm=mat(hk if hasattr(hk,'__len__') else (.4,.4,.42),.3,.92,0,10,.25)
            hd.ball((-.005,0,.155),(.1,.094,.085),hm); hd.torus((-.002,0,.15),.092,.012,tr,n=18,seg=6); hd.box((.095,0,.115),(.014,.02,.08),hm)
        if o['hat']:
            hm=mat(o['hat'],.5,0,0,30,.2); hd.lathe([(.15,.0),(.15,.012),(.085,.014),(.08,.09),(.092,.17),(.02,.172)],hm,18,(-.01,0,.19)); hd.torus((-.01,0,.215),.086,.01,tr,n=16,seg=5)
        if o['horns']:
            hm=mat((.75,.68,.5) if o['horns'] is True else o['horns'],.5,0,0,20,.35)
            for y in(-1,1): hd.tube([(0,y*.06,.19),(-.02,y*.14,.24),(.01,y*.19,.32),(.06,y*.17,.4)],[.034,.028,.018,.003],hm,8)
        if o['crest']:
            cm=mat(o['crest'],.6,0,0,30,.3)
            for i in range(5): hd.tube([(.05-.035*i,0,.21),(.02-.05*i,0,.33-.018*i)],[.022,.004],cm,6)
        if o['wings']=='helm':
            wm=mat((.9,.88,.8),.6,0,0,30,.2)
            for y in(-1,1):
                for i in range(3): hd.tube([(0,y*.09,.17),(-.07-.02*i,y*(.14+.01*i),.26-.05*i)],[.022,.004],wm,6,True,.4)
        # arms
        for sd,y in(('L',1),('R',-1)):
            if bone:
                f('ua'+sd).limb((0,0,0),(0,0,-.25),.022,.018,bn); f('la'+sd).limb((0,0,0),(0,0,-.22),.018,.015,bn); f('la'+sd).ball((0,0,-.25),(.026,.018,.034),bn)
            else:
                am=sk if o['sleeve']==0 else cl
                f('ua'+sd).limb((0,0,0),(0,0,-.25),.054*b,.042*b,am); la=f('la'+sd); la.limb((0,0,0),(0,0,-.2),.042*b,.032*b,sk if o['sleeve']<2 else cl)
                la.ball((.005,0,-.24),(.04*b,.034*b,.048*b),sk)
                if o['flare'] and o['sleeve']: la.lathe([(.044*b,0),(.05*b,-.08),(.085*o['flare']*b,-.19),(.08*o['flare']*b,-.195)],cl,12)
                if o['armor']>=2: la.tube([(0,0,-.03),(0,0,-.17)],[.052*b,.044*b],iron,10)
            if o['claws']:
                km=mat((.12,.1,.09),.4); 
                for i in(-1,0,1): f('la'+sd).tube([(.02,i*.02,-.26),(.045,i*.028,-.32),(.02,i*.03,-.37)],[.012,.009,.001],km,6)
        # legs
        goat=o['legs']=='goat'
        for sd in 'LR':
            if o['float_']: continue
            if bone:
                f('ul'+sd).limb((0,0,0),(0,0,-.32),.028,.021,bn); f('ll'+sd).limb((0,0,0),(0,0,-.3),.021,.016,bn); f('ll'+sd).ball((.035,0,-.325),(.062,.026,.02),bn)
            else:
                f('ul'+sd).limb((0,0,0),(0,0,-.32),.078*b,.056*b,pa); l=f('ll'+sd); l.limb((0,0,0),(0,0,-.27),.056*b,.036*b,pa)
                if goat: l.ball((.02,0,-.315),(.045,.035,.035),mat((.08,.06,.05),.4))
                else:
                    l.ball((.035,0,-.31),(.09*b**.5,.042*b**.5,.036),bo); l.box((.03,0,-.335),(.15*b**.5,.072*b**.5,.035),bo,bev=.008)
                    if o['armor']>=2: l.tube([(.005,0,-.02),(0,0,-.24)],[.066*b,.05*b],iron,10)
                    elif o['flare']: l.lathe([(.056*b,-.06),(.062*b,-.14),(.105*o['flare'],-.29),(.1*o['flare'],-.3)],pa,12)
        if o['skirt']:
            km=mat(o['skirt'],.6,0,0,20,.3); w=.3 if o['float_'] else .2; d=-.62 if o['float_'] else -.36
            f('pel').lathe([(.11*b,.05),(.14*b,-.08),(w*b*.85,d*.8),(w*b*.8,d)],km,18)
            f('pel').torus((0,0,d+.01),w*b*.8,.013,tr,n=22,seg=5)
        if o['cape']:
            cm=mat(o['cape'],.55,0,0,14,.3)
            f('ca1').tube([(-.10,0,.0),(-.125,0,-.18),(-.13,0,-.3)],[.12*b,.17*b,.2*b],cm,14,True,.14); f('ca2').tube([(0,0,0),(-.01,0,-.17),(0,0,-.32)],[.2*b,.24*b,.26*b],cm,14,True,.12)
        if o['tail']:
            f('pel').tube([(-.08,0,0),(-.25,0,-.12),(-.4,0,-.05),(-.5,0,.1)],[.035,.028,.018,.004],sk,8)
        if o['wings'] and o['wings']!='helm':
            wm=mat(o['wings'],.6,0,0,14,.35)
            for sd,y in(('L',1),('R',-1)):
                w=f('wi'+sd); pts=[(0,0),(.12,.30),(.45,.46),(.62,.18),(.50,.12),(.46,-.10),(.33,.0),(.26,-.22),(.13,-.06)]
                w.poly(pts,.012,wm,RZ(PI/2 if y>0 else -PI/2)@RY(0)); w.tube([(0,0,0),(0,y*.12,.3),(0,y*.45,.46),(0,y*.62,.18)],[.02,.018,.014,.004],bo,6)
        w=o['weapon']
        if w: weapon_mesh(f('wpn'),w,o)
        if o['shield']: shield_mesh(f('laL'),o)
        if o['glow']:
            f('laL').ball((0,0,-.27),.05,mat(o['glow'],.5,0,8,1,0)); f('laR').ball((0,0,-.27),.05,mat(o['glow'],.5,0,8,1,0))
        if o['extra']: o['extra'](f)
        s.meshes={k:v.mesh() for k,v in P.items()}
    def pose(s,an,t):
        o=s.o; b=o['bulk']; p=dict(z=0,lean=.06+o['hunch'],tw=0,hL=0,hR=0,kL=.12,kR=.12,sL=.15,sR=.15,oL=.14,oR=.14,eL=.55,eR=.75,hp=-o['hunch']*.8,fall=0,w=0,cape=.08,roll=0,x=0,spread=.07,wing=.2)
        s2=S(2*PI*t); c2=C(2*PI*t)
        bow=o['bow']; z=o['claws'] and not o['weapon']
        if z: p.update(sL=.7,sR=.75,eL=.7,eR=.6,oL=.25,oR=.25)
        if an=='idle': p['z']=-.006+.006*s2; p['sL']+=.03*s2; p['sR']+=.03*s2; p['cape']+=.03*s2; p['tw']=.1; p['hL']=.12; p['hR']=-.1; p['wing']=.2+.2*s2
        elif an=='walk':
            A=.62 if not z else .4
            p.update(hL=A*s2,hR=-A*s2,kL=.18+.75*max(0,-C(2*PI*t+.5)) if False else .18+.8*max(0,c2),kR=.18+.8*max(0,-c2),lean=p['lean']+.13,tw=-.16*s2,z=-.02+.025*abs(c2),cape=.42+.09*S(4*PI*t),wing=.2+.5*s2)
            if not z: p['sL']=.1-.6*s2; p['sR']=.15+.45*s2; p['eL']=.8; p['eR']=.9
        elif an=='attack':
            if bow:
                k=keys(t,[(0,0),(.45,1),(.62,1),(.7,.2),(1,0)]); p.update(sL=lerp(.4,1.5,min(1,k*1.6)),eL=lerp(.6,.05,k),sR=lerp(.3,1.35,k),eR=lerp(.7,2.2,k),oR=lerp(.1,.55,k),tw=-.75*k,hL=.25*k,hR=-.25*k,lean=.03)
            else:
                a=keys(t,[(0,.4),(.38,2.7),(.62,.75),(.8,.35),(1,.3)]); tw=keys(t,[(0,0),(.38,-.55),(.62,.6),(1,.1)])
                p.update(sR=a,eR=keys(t,[(0,.8),(.38,1.35),(.62,.15),(1,.7)]),tw=tw,lean=keys(t,[(0,.05),(.38,-.1),(.62,.36),(1,.1)])+o['hunch'],hL=keys(t,[(0,0),(.38,.1),(.62,.5),(1,.1)]),hR=keys(t,[(0,0),(.62,-.42),(1,-.05)]),kL=keys(t,[(0,.1),(.62,.45),(1,.1)]),w=keys(t,[(0,0),(.38,-.3),(.62,.55),(1,0)]),cape=.2)
                if z: p['sL']=a*.7; p['eL']=.4
        elif an=='cast':
            k=keys(t,[(0,0),(.4,1),(.6,1),(1,0)]); q=keys(t,[(0,0),(.4,0),(.6,1),(1,0)])
            p.update(sL=lerp(.2,2.5,k)-1.1*q,sR=lerp(.2,2.4,k)-1.0*q,oL=.14+.45*k,oR=.14+.35*k,eL=.7-.3*k,eR=.75-.3*k,lean=.04-.14*k+.32*q,hp=-.2*k,z=.01*k,cape=.08+.35*k,w=-.4*k)
        elif an=='hit': p.update(lean=-.3,hp=.3,sL=.7,sR=.6,oL=.6,oR=.6,kL=.4,kR=.4,z=-.03,tw=.3)
        elif an=='die':
            k=keys(t,[(0,.12),(.75,.96),(1,1)]); p.update(fall=k,lean=-.25*S(k*PI),sL=.4+1.2*k,sR=.5+1.6*k,oL=.3+.6*k,oR=.3+.7*k,eL=.4,eR=.4,kL=.15+.6*S(k*PI*.9),kR=.15+.9*S(k*PI*.8),hL=.3*k,hR=.15,hp=.3*k,cape=0,wing=.9,spread=.07+.15*k)
        h=o['h']; hipz=.71
        if o['float_']: hipz=.78+.03*s2; 
        rt=Matrix.Scale(h,4)
        if p['fall']:
            f=p['fall']; rt=rt@T(-.25*f,0,.12*f)@RY(-PI/2*f)@T(0,0,-.0*f); hipz=lerp(.71,.35,f)
        else: hipz+=p['z']-(1-C((abs(p['hL'])+abs(p['hR']))*.45))*.35
        Mx={}
        pel=rt@T(0,0,hipz)@RZ(p['tw']*-.3); Mx['pel']=pel
        tor=pel@T(0,0,.05)@RZ(p['tw'])@RY(p['lean']); Mx['tor']=tor
        Mx['hea']=tor@T(.0,0,.37)@RZ(-p['tw']*.7)@RY(p['hp'])
        for sd,y in(('L',1),('R',-1)):
            u=tor@T(0,y*.19*b,.31)@RY(-p['s'+sd])@RX(y*p['o'+sd]); Mx['ua'+sd]=u; l=u@T(0,0,-.26)@RY(-p['e'+sd]); Mx['la'+sd]=l
            ul=pel@T(0,y*.075*b,-.02)@RY(-p['h'+sd])@RX(y*p['spread']); Mx['ul'+sd]=ul
            Mx['ll'+sd]=ul@T(0,0,-.33)@RY(p['k'+sd]*(1.0))
            if o['legs']=='goat': Mx['ul'+sd]=ul@RY(-.45); Mx['ll'+sd]=Mx['ul'+sd]@T(0,0,-.33)@RY(.8+p['k'+sd]*.5)
            Mx['wi'+sd]=tor@T(-.1,y*.05,.27)@RZ(y*(.5-p['wing']*.9))@RX(y*p['wing']*.5)
        hand='laL' if bow else 'laR'
        Mx['wpn']=Mx[hand]@T(0,0,-.245)@RY(p['w']+ (0 if not o['staff'] else -.35))
        Mx['ca1']=tor@T(0,0,.34)@RY(p['cape']); Mx['ca2']=Mx['ca1']@T(-.13,0,-.3)@RY(p['cape']*.7)
        return Mx

def star_pts(r,ri,n=5,rot=PI/2):
    return [((r if i%2==0 else ri)*C(rot+i*PI/n),(r if i%2==0 else ri)*S(rot+i*PI/n)) for i in range(2*n)]
def weapon_mesh(m,w,o=None,fancy=0):
    st=mat((.72,.74,.8),.2,.95,0,8,.12); wd=mat((.24,.13,.06),.65,0,0,20,.35); gd=mat((.85,.6,.18),.25,.95,0,9,.2); dk=mat((.3,.31,.35),.35,.9,0,9,.3)
    if w=='sword':
        m.poly([(.05,-.028),(.62,-.022),(.72,0),(.62,.022),(.05,.028)],.014,st); m.box((.045,0,0),(.03,.035,.17),gd); m.tube([(-.1,0,0),(.03,0,0)],.015,wd,8); m.ball((-.11,0,0),.025,gd)
    elif w=='bigsword':
        m.poly([(.07,-.05),(.85,-.04),(1.0,0),(.85,.04),(.07,.05)],.02,st); m.box((.06,0,0),(.04,.045,.28),gd); m.tube([(-.2,0,0),(.05,0,0)],.02,wd,8); m.ball((-.21,0,0),.035,gd)
    elif w=='dagger': m.poly([(.03,-.02),(.24,-.014),(.32,0),(.24,.014),(.03,.02)],.012,st); m.box((.025,0,0),(.02,.03,.1),gd); m.tube([(-.08,0,0),(.02,0,0)],.013,wd,8)
    elif w=='axe':   # an axe is a guitar. everybody knows this.
        red=mat((.75,.08,.12) if not fancy else (.85,.86,.95),.15,.3 if not fancy else .85,0,30 if fancy else 8,.2,'sequin' if fancy else 'noise'); blk=mat((.03,.03,.04),.3)
        m.box((-.02,0,0),(.42,.03,.045),mat((.3,.16,.07),.4)); m.box((-.26,0,0),(.12,.03,.075),blk)
        if fancy: m.poly(star_pts(.25,.115,5,0),.05,red,T(.36,0,0))
        else: m.poly([(.14,-.07),(.2,-.15),(.3,-.12),(.36,-.11),(.46,-.17),(.58,-.13),(.62,0),(.58,.13),(.46,.17),(.36,.11),(.3,.12),(.2,.15),(.14,.07)],.05,red)
        m.box((.33,.03,0),(.05,.02,.09),blk); m.box((.43,.03,0),(.05,.02,.09),blk); m.box((.5,.03,0),(.02,.025,.1),gd); [m.tube([(-.3,.022,z),(.5,.045,z)],.003,st,4) for z in(-.012,0,.012)]
    elif w=='mace': m.tube([(-.12,0,0),(.4,0,0)],.017,wd,8); m.ball((.47,0,0),.078,dk); [m.tube([(.47,.0,0),(.47+.13*C(a),.13*S(a)*.0,.13*S(a))],[.03,.002],st,6) for a in [i*PI/4 for i in range(8)]]; [m.tube([(.47,0,0),(.47,y,0)],[.03,.002],st,6) for y in(.13,-.13)]
    elif w=='hammer': m.tube([(-.2,0,0),(.6,0,0)],.02,wd,8); m.box((.6,0,0),(.15,.14,.28),dk,bev=.02); m.box((.6,0,.13),(.17,.16,.03),gd); m.box((.6,0,-.13),(.17,.16,.03),gd)
    elif w=='wand': m.tube([(-.08,0,0),(.12,0,.02),(.27,0,0)],[.014,.013,.017],mat((.78,.72,.58),.5,0,0,18,.3),8); m.ball((.31,0,0),.04,mat((.4,.95,.6),.3,0,4,1,0))
    elif w=='scepter': m.tube([(-.1,0,0),(.34,0,0)],.016,gd,8); m.poly(star_pts(.11,.05),.05,gd,T(.44,0,0)@RY(-PI/2)); m.ball((.44,0,0),.05,mat((.95,.2,.4),.1,.3,1,1,0))
    elif w=='staff': m.tube([(-.5,0,0),(0,0,.01),(.62,0,0)],.019,wd,8); m.tube([(.55,0,0),(.7,0,0)],[.02,.028],dk,10); m.ball((.76,0,0),(.07,.055,.055),mat((.35,.7,1),.2,0,3,1,0)); m.torus((.7,0,0),.045,.012,gd,rot=(0,PI/2,0),n=14,seg=5); m.lathe([(.1,0),(.09,.02),(.02,.03)],dk,12,(0,0,0)) if False else None
    elif w=='spear': m.tube([(-.6,0,0),(.75,0,0)],.016,wd,8); m.poly([(.72,-.05),(.98,0),(.72,.05),(.68,0)],.02,st); m.torus((.7,0,0),.02,.012,gd,rot=(0,PI/2,0),n=10,seg=5)
    elif w=='polearm': m.tube([(-.6,0,0),(.75,0,0)],.018,wd,8); m.poly([(.55,.02),(.5,.2),(.72,.24),(1.0,.05),(.75,.02)],.02,st); m.poly([(.6,-.02),(.62,-.12),(.7,-.02)],.02,st)
    elif w in('bow','xbow'):
        if w=='bow': m.tube([(-.42,0,-.10),(-.3,0,.03),(-.12,0,.05),(0,0,.02),(.12,0,.05),(.3,0,.03),(.42,0,-.10)],[.008,.015,.018,.022,.018,.015,.008],wd,8); m.tube([(-.42,0,-.10),(.42,0,-.10)],.003,mat((.9,.9,.85),.6,0,0,1,0),4)
        else: m.tube([(0,0,.25),(0,0,-.25)],.028,wd,8); m.tube([(-.28,0,.08),(0,0,.2),(.28,0,.08)],[.01,.022,.01],dk,8); m.tube([(-.28,0,.08),(.28,0,.08)],.004,st,4)
def shield_mesh(m,o=None,k=1,at=(0,.07,-.13)):
    st=mat((.25,.28,.4),.4,.6,0,9,.25); gd=mat((.85,.6,.18),.25,.95,0,9,.2)
    x,y,z=at; m.ball((x,y,z),(.19*k,.035,.22*k),st); m.torus((x,y,z),.195*k,.016,gd,rot=(PI/2,0,0),n=22,seg=6); m.poly(star_pts(.12*k,.05*k),.03,gd,T(x,y+.03,z))

class Beast:
    """quadruped / arachnid / flyer / serpent, chosen by form"""
    def __init__(s,form,**k): s.f=form; s.k=dict(h=1,col=(.3,.25,.2),col2=(.1,.08,.07),eyes=(1,.3,.1),spikes=False); s.k.update(k); getattr(s,'b_'+form)()
    def fin(s,P): s.meshes={a:b.mesh() for a,b in P.items()}
    def b_wolf(s):
        k=s.k; P={}; f=lambda n:P.setdefault(n,M()); fur=mat(k['col'],.85,0,0,40,.4); dk=mat(k['col2'],.5); ey=mat(k['eyes'],.5,0,7,1,0); th=mat((.85,.8,.7),.4)
        f('body').tube([(-.36,0,.0),(-.2,0,.02),(.05,0,.02),(.25,0,.05),(.36,0,.1)],[.07,.12,.13,.17,.11],fur,14)
        if k['spikes']:
            for i in range(7): f('body').tube([(-.3+i*.095,0,.1+.02*i),(-.38+i*.095,0,.24+.03*i)],[.03,.002],dk,6)
        h=f('hea'); h.ball((.06,0,.03),(.12,.09,.095),fur); h.tube([(.12,0,.01),(.27,0,-.02)],[.06,.038],fur,10); h.ball((.28,0,.0),.02,dk); h.tube([(.1,0,-.05),(.23,0,-.08)],[.035,.02],dk,8)
        for y in(-1,1):
            h.ball((.13,y*.05,.06),.016,ey); h.tube([(0,y*.05,.1),(-.03,y*.075,.2)],[.035,.003],fur,6); h.tube([(.23,y*.025,-.04),(.235,y*.025,-.085)],[.009,.001],th,5)
        f('tail').tube([(0,0,0),(-.15,0,-.02),(-.3,0,-.08)],[.04,.06,.008],fur,8)
        for n in('FL','FR','BL','BR'):
            f('u'+n).limb((0,0,0),(0,0,-.22),.062,.04,fur); f('l'+n).limb((0,0,0),(0,0,-.2),.036,.026,fur); f('l'+n).ball((.03,0,-.21),(.05,.035,.025),dk)
        s.fin(P)
    def b_spider(s):
        k=s.k; P={}; f=lambda n:P.setdefault(n,M()); c=mat(k['col'],.35,.1,0,20,.4); d=mat(k['col2'],.3,.2); ey=mat(k['eyes'],.5,0,7,1,0)
        if k.get('shell'):
            f('body').ball((-.08,0,.07),(.34,.26,.2),mat(k['col'],.15,.85,0,30,.4,'sequin' if k.get('seq') else 'noise')); f('body').tube([(-.4,0,.12),(.18,0,.26)],[.01,.014],d,6); f('hea').ball((.3,0,0),(.13,.13,.1),d)
            for y in(-1,1): f('hea').tube([(.38,y*.05,0),(.52,y*.12,.02),(.6,y*.04,.03)],[.03,.024,.003],d,8)
        else:
            f('body').ball((-.26,0,.09),(.25,.2,.19),c); f('body').ball((.06,0,0),(.16,.13,.09),d); f('hea').ball((.2,0,0),(.09,.08,.07),d)
            for y in(-1,1): f('hea').tube([(.26,y*.03,-.01),(.32,y*.04,-.08)],[.02,.003],d,6)
        for y in(-1,1):
            for q in(.03,.06): f('hea').ball((.27 if not k.get('shell') else .4,y*q,.045),.014,ey)
        for i in range(8): f('u%d'%i).limb((0,0,0),(.3,0,.16),.026,.018,d,7); f('l%d'%i).tube([(0,0,0),(.13,0,-.18),(.18,0,-.40)],[.018,.014,.003],d,6)
        s.fin(P)
    def b_bat(s):
        k=s.k; P={}; f=lambda n:P.setdefault(n,M()); fur=mat(k['col'],.8,0,0,40,.4); w=mat(k['col2'],.55,0,0,16,.35); ey=mat(k['eyes'],.5,0,7,1,0); fe=k.get('feather')
        b=f('body'); b.ball((0,0,0),(.17,.11,.11),fur); b.ball((.17,0,.07),.085,fur); b.tube([(.24,0,.06),(.33,0,.02)],[.035,.004],mat((.8,.6,.2),.4) if fe else fur,8)
        for y in(-1,1):
            b.ball((.235,y*.04,.09),.015,ey); b.tube([(.15,y*.04,.13),(.13,y*.07,.23)],[.03,.003],fur,6); b.tube([(-.05,y*.05,-.08),(-.02,y*.05,-.2)],[.018,.005],w,6)
        b.tube([(-.13,0,0),(-.32,0,-.03)],[.05,.09 if fe else .01],w,8,True,.3)
        for sd,y in(('L',1),('R',-1)):
            m=f('w'+sd); m.poly([(.12,0),(.16,.32),(-.02,.34),(-.16,.27),(-.14,0)],.012,w,Matrix(((1,0,0,0),(0,0,y,0),(0,1,0,0),(0,0,0,1)))); m.tube([(.12,0,0),(.16,y*.32,.0)],[.02,.014],fur,6)
            m=f('v'+sd); m.poly([(.16,0),(.04,.36),(-.10,.30),(-.12,.16),(-.22,.12),(-.16,-.04)],.012,w,Matrix(((1,0,0,0),(0,0,y,0),(0,1,0,0),(0,0,0,1)))); m.tube([(.16,0,0),(.04,y*.36,0)],[.014,.004],fur,6)
        s.fin(P)
    def b_boa(s):
        k=s.k; P={}; f=lambda n:P.setdefault(n,M()); c=mat(k['col'],.6,0,0,24,.4); d=mat(k['col2'],.7,0,0,30,.3); ey=mat(k['eyes'],.5,0,7,1,0); s.n=11
        for i in range(s.n):
            r=.105*(1-.0*i)*(1 if i<7 else 1-(i-6)*.17); m=f('s%d'%i); m.ball((0,0,0),(.12,r,r),c)
            for j in range(10): a=j*2*PI/10+i*.4; m.tube([(0,r*.7*C(a),r*.7*S(a)),(-.10,r*1.75*C(a),r*1.75*S(a))],[.035,.004],d if (i+j)%2 else c,5,True,.4)
        h=f('hea'); h.ball((.06,0,0),(.15,.09,.075),c); h.tube([(.12,0,-.04),(.24,0,-.07)],[.05,.02],d,8)
        for y in(-1,1): h.ball((.13,y*.05,.045),.018,ey); h.tube([(.18,y*.03,-.02),(.19,y*.03,-.09)],[.011,.001],mat((.9,.88,.8),.4),5)
        for i in range(6): h.tube([(-.03,(i-2.5)*.03,.05),(-.12,(i-2.5)*.08,.2)],[.025,.004],d,5)
        s.fin(P)
    def b_frog(s):
        k=s.k; P={}; f=lambda n:P.setdefault(n,M()); c=mat(k['col'],.25,0,0,14,.45); d=mat(k['col2'],.35); ey=mat(k['eyes'],.3,0,4,1,0)
        b=f('body'); b.ball((-.03,0,.0),(.27,.23,.18),c); b.ball((.19,0,.05),(.17,.2,.12),c); b.ball((.2,0,-.03),(.17,.17,.09),d)
        for y in(-1,1): b.ball((.2,y*.11,.15),.055,c); b.ball((.235,y*.125,.165),.034,ey)
        for i in range(5): b.ball((-.2+.06*i,.08*S(i*2),.15),.03,d)
        for n in('FL','FR','BL','BR'):
            q=1.25 if n[0]=='B' else 1
            f('u'+n).limb((0,0,0),(0,0,-.16*q),.065*q,.04,c); f('l'+n).limb((0,0,0),(0,0,-.15*q),.035,.024,c); f('l'+n).ball((.05,0,-.16*q),(.08,.06,.015),d)
        s.fin(P)
    def pose(s,an,t):
        k=s.k; f=s.f; rt=Matrix.Scale(k['h'],4); s2=S(2*PI*t); c2=C(2*PI*t); Mx={}
        d=keys(t,[(0,.15),(.6,1),(1,1)]) if an=='die' else 0; a=keys(t,[(0,0),(.35,-.5),(.6,1),(1,0)]) if an=='attack' else 0
        hit=1 if an=='hit' else 0
        if f in('wolf','frog'):
            z0=.43 if f=='wolf' else .27; rt=rt@T(.22*a-.08*hit,0,0)
            hop=(.12*abs(s2) if f=='frog' and an=='walk' else 0)
            bd=rt@T(0,0,lerp(z0,.13,d)+hop+(.02*c2 if an=='walk' else .008*s2)+.06*max(0,a))@RX(1.45*d)@RY(-.25*a+(.1*s2 if an=='walk' else 0)); Mx['body']=bd
            Mx['hea']=bd@T(.36,0,.15)@RY(.12+.2*hit-.5*min(0,a)*1+ -.3*max(0,a)); Mx['tail']=bd@T(-.36,0,.03)@RZ(.3*s2)@RY(.3)
            for n in('FL','FR','BL','BR'):
                fr=n[0]=='F'; y=1 if n[1]=='L' else -1; ph={'FL':0,'BR':.15,'FR':.5,'BL':.6}[n]
                w=S(2*PI*(t+ph)) if an=='walk' else 0; wk=max(0,C(2*PI*(t+ph))) if an=='walk' else 0
                x=(.24 if fr else -.26) if f=='wolf' else (.14 if fr else -.12); yy=.1 if f=='wolf' else .19
                sw=.65*w+(.9*a if fr else -.3*a)+.6*d; base=(-.25 if fr else .35) if f=='wolf' else (.2 if fr else .9)
                kn=(.45 if not fr else -.45+.0)*1; 
                if f=='frog': kn=(-.5 if fr else 1.9)
                L=.22 if f=='wolf' else (.16 if fr else .2)
                u=bd@T(x,y*yy,-.02)@RX(y*(.05 if f=='wolf' else .45))@RY(-(sw+base*(1 if f=='frog' else .6))); Mx['u'+n]=u
                Mx['l'+n]=u@T(0,0,-L)@RY((kn if f=='frog' else (.75 if not fr else .3))+.6*wk)
        elif f=='spider':
            bd=rt@T(.16*a,0,lerp(.32,.1,d)+.012*s2)@RX(PI*.85*d)@RY(-.3*max(0,a)); Mx['body']=bd; Mx['hea']=bd
            for i in range(8):
                y=1 if i<4 else -1; j=i%4; an0=(.95-.62*j); w=S(2*PI*(t+(.5 if (j+(y>0))%2 else 0))) if an=='walk' else 0; lift=max(0,C(2*PI*(t+(.5 if (j+(y>0))%2 else 0)))) if an=='walk' else 0
                if j==0 and a>0: lift+=1.4*a
                u=bd@T(.12-.09*j,y*.08,0)@RZ(y*(an0+.28*w+ (PI/2-.0 if False else .0)) if False else (y*(PI/2-an0*.95)+ -y*.3*w))@RY(-.35*lift+.5*d); Mx['u%d'%i]=u; Mx['l%d'%i]=u@T(.3,0,.16)@RY(-1.0*d-.3*lift)
        elif f=='bat':
            fl=S(2*PI*t*(1 if an!='attack' else 2)); z=lerp(.95,.1,d)+.05*fl*(1-d); bd=rt@T(.2*a,0,z-.18*max(0,a))@RY(.15+.5*a*.5+.3*d)@RX(.8*d); Mx['body']=bd
            for sd,y in(('L',1),('R',-1)): w=bd@T(0,y*.07,.04)@RX(y*(.7*fl*(1-d)-.5*d)); Mx['w'+sd]=w; Mx['v'+sd]=w@T(0,y*.33,0)@RX(y*(.45*S(2*PI*t-.9)*(1-d)-.4*d))
        elif f=='boa':
            up=lerp(1,0,d); pts=[]
            for i in range(s.n+1):
                # head raised, body snaking behind
                q=i/(s.n); x=.30-.9*q; yy=.13*S(q*7+ (2*PI*t if an in('walk','idle') else 0))*min(1,q*2.5); z=.11+max(0,.75*(1-q*2.6))*up*(1+.12*a); 
                x+=(.33*a)*(1-min(1,q*2.4))+(.12*S(q*4) if q<.4 else 0)*up
                pts.append(Vector((x,yy,z)))
            for i in range(s.n):
                e=(pts[i]-pts[i+1]).normalized(); Mx['s%d'%i]=rt@Matrix.Translation(pts[i])@e.to_track_quat('X','Z').to_matrix().to_4x4()
            Mx['hea']=rt@Matrix.Translation(pts[0]+Vector((.05,0,.06)))@RY(.25*a+.3*d+.1)
        return Mx
class Snowman:
    def __init__(s,**k):
        s.k=k; P={}; f=lambda n:P.setdefault(n,M()); w=mat((.86,.9,.98),.8,0,0,9,.08); b=mat((.03,.03,.04),.4); c=mat((1,.38,.05),.5); r=mat((.7,.05,.08),.8); wd=mat((.2,.12,.07),.8); e=mat((1,.3,.1),.5,0,7,1,0)
        f('a').ball((0,0,.3),(.36,.36,.32),w); f('b').ball((0,0,.22),(.27,.27,.25),w); f('c').ball((0,0,.16),(.19,.19,.18),w); f('b').torus((0,0,.42),.17,.045,r,n=18,seg=7); f('b').tube([(.13,.09,.42),(.2,.1,.3),(.2,.11,.15)],.035,r,6)
        [f('b').ball((.26,0,.1+i*.12),.025,b) for i in range(3)]; f('c').tube([(.17,0,.16),(.36,0,.14)],[.035,.003],c,7); [f('c').ball((.165,y,.22),.024,e) for y in(-.07,.07)]; [f('c').ball((.17,y,.08+abs(y)*.35),.013,b) for y in(-.08,-.04,0,.04,.08)]
        f('c').lathe([(.2,.3),(.2,.32),(.13,.325),(.13,.52),(.01,.53)],b,16); f('c').torus((0,0,.35),.133,.015,r,n=16,seg=5)
        for sd,y in(('l',1),('r',-1)): f(sd).tube([(0,0,0),(.05,y*.2,.04),(.12,y*.36,.12)],[.022,.018,.01],wd,6); f(sd).tube([(.08,y*.28,.08),(.16,y*.3,.16)],[.012,.004],wd,5); f(sd).ball((.12,y*.37,.12),.045,mat((.1,.35,.15),.8))
        s.meshes={a:m.mesh() for a,m in P.items()}
    def pose(s,an,t):
        h=s.k.get('h',1); s2=S(2*PI*t); hop=abs(S(2*PI*t))*.16 if an=='walk' else 0; d=keys(t,[(0,.1),(1,1)]) if an=='die' else 0; a=keys(t,[(0,0),(.35,-.6),(.6,1),(1,0)]) if an=='attack' else 0; rt=Matrix.Scale(h,4)@T(.12*a,0,0); q=.05*s2 if an=='idle' else .1*s2 if an=='walk' else 0
        A=rt@T(0,0,hop)@RX(q)@Matrix.Diagonal((1+.5*d,1+.5*d,1-.6*d,1)); B=rt@T(-.1*d,.25*d,(.52+hop*1.1)*(1-d)+.02)@RX(q*1.6+1.2*d)@RY(.3*a); H=B@T(.25*d,0,.40)@RX(-q*2); return dict(a=A,b=B,c=H@RY(-.3 if an=='hit' else 0),l=B@T(0,.2,.3)@RY(-.8*max(0,a)),r=B@T(0,-.2,.3)@RY(-1.8*a if a>0 else 1.2*a))
ANIMS=dict(idle=4,walk=8,attack=7,cast=6,hit=1,die=6)
def sheet(rig,anims,dirs=8,holdmesh=None,only=None):
    cells=[]; idx={}
    for an in anims:
        n=anims[an]; idx[an]=[len(cells)//1,n]
        for d in range(dirs):
            yaw=RZ(math.radians(135-45*d))
            for i in range(n):
                t=i/n if an in('idle','walk') else (i/(n-1) if n>1 else 0)
                Mx=rig.pose(an,t); parts=[]
                for b,me in rig.meshes.items():
                    if only and b not in only: parts.append((me,yaw@Mx[b],True)); continue
                    parts.append((me,yaw@Mx[b],False))
                cells.append(parts)
    return cells,idx
