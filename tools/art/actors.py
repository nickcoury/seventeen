import sys,time; sys.path.insert(0,'tools/art')
from rig import *
import rig
class Spec(tuple): pass
def H(**k): return (Humanoid,(),k)
_B=rig.Beast
def Beast(f,**k): return (_B,(f,),k)
def tier(base,*ts): return [dict(base,**t) for t in ts]
HEROES=dict(
 mag=tier(dict(cloth=(.62,.66,.85),kind='sequin',hair=(.93,.72,.34),hairlen=1.5,flare=1.25,boots=(.75,.75,.85),trim=(.85,.85,.95),bulk=.92),
   dict(),dict(cloth=(.2,.38,.8),cape=(.75,.8,.95),shoulders=.7),dict(cloth=(.12,.2,.6),armor=2,cape=(.1,.75,.85),trim=(.95,.8,.35),shoulders=.9,helm=(.9,.75,.3))),
 bea=tier(dict(cloth=(.42,.24,.12),pants=(.22,.12,.07),hair=(.42,.2,.07),beard=(.42,.2,.07),hairlen=.7,bulk=1.34,flare=1.1,sleeve=0,skin=(.75,.47,.33)),
   dict(collar=(.3,.17,.08)),dict(armor=1,cloth=(.5,.1,.08),shoulders=1.05,cape=(.28,.15,.07)),dict(armor=2,cloth=(.45,.06,.06),cape=(.5,.05,.08),horns=True,helm=(.8,.6,.2))),
 ben=tier(dict(cloth=(.13,.1,.16),pants=(.08,.07,.1),hair=(.2,.12,.08),beard=(.2,.12,.08),bulk=.98,flare=1.15,skin=(.72,.62,.55),trim=(.75,.7,.55),skirt=(.13,.1,.16)),
   dict(),dict(cloth=(.28,.08,.38),skirt=(.2,.06,.3),collar=(.5,.1,.5),hat=(.07,.05,.09)),dict(cloth=(.1,.1,.13),armor=2,trim=(.8,.76,.6),collar=(.75,.7,.55),cape=(.32,.06,.45),skirt=(.1,.08,.14),horns=(.85,.8,.65),helm=(.8,.76,.62))),
 val=tier(dict(cloth=(.1,.42,.3),pants=(.3,.17,.1),hair=(.55,.14,.05),hairlen=1.1,bulk=.95,flare=1.0,trim=(.85,.5,.25),skirt=(.1,.42,.3)),
   dict(),dict(armor=1,cloth=(.65,.33,.1),skirt=(.5,.1,.12),shoulders=.7),dict(armor=2,trim=(.95,.7,.3),cloth=(.08,.3,.28),skirt=(.85,.85,.8),wings='helm',helm=(.95,.72,.3),cape=(.75,.12,.15))),
)
WEP=['sword','axe','mace','staff','spear','bow','shield']
fur=lambda c:c
MON=dict(
 droner=H(skin=(.42,.5,.36),cloth=(.33,.27,.2),pants=(.2,.18,.15),claws=True,hunch=.35,eyes=(.9,.9,.4),flare=1.15,sleeve=1),
 skel=H(bone=True,skin=(.74,.68,.52),weapon='sword',shield=True,eyes=(1,.2,.08)),
 skelarch=H(bone=True,skin=(.74,.68,.52),weapon='bow',bow=True,eyes=(1,.5,.08)),
 skelmage=H(bone=True,skin=(.62,.6,.6),skirt=(.25,.08,.3),glow=(.3,.7,1),eyes=(.3,.8,1),cape=(.2,.07,.28)),
 imp=H(h=.68,skin=(.68,.16,.1),cloth=(.09,.09,.1),pants=(.09,.09,.1),horns=True,eyes=(1,.8,.1),weapon='dagger',head=1.3,flare=0,tail=1,sleeve=0,hunch=.15),
 shaman=H(h=.86,skin=(.68,.2,.1),cloth=(.75,.55,.1),kind='sequin',horns=True,eyes=(1,.9,.2),weapon='staff',staff=True,head=1.25,flare=1.3,cape=(.75,.1,.1),hunch=.12,collar=(.9,.7,.2)),
 wolf=Beast('wolf',spikes=True,h=1.12,col=(.3,.22,.17)),
 brute=H(h=1.3,bulk=1.55,skin=(.34,.24,.17),cloth=(.3,.2,.14),pants=(.26,.18,.13),sleeve=2,claws=True,hunch=.38,eyes=(1,.5,.1),flare=0,belly=1,beard=(.4,.28,.2),hair=(.3,.2,.14),horns=(.2,.17,.14)),
  wraith=H(h=1.08,skin=(.5,.75,.85),cloth=(.16,.24,.33),skirt=(.14,.22,.32),float_=True,claws=True,eyes=(.4,1,1),flare=1.5,cape=(.12,.18,.28)),
 bat=Beast('bat',h=1.0,col=(.24,.16,.2),col2=(.35,.12,.14)),
 ram=H(h=1.14,bulk=1.2,legs='goat',skin=(.45,.33,.25),cloth=(.4,.28,.2),pants=(.32,.21,.13),sleeve=0,horns=(.7,.6,.42),eyes=(1,.3,.1),weapon='polearm',flare=0,beard=(.55,.45,.35),hunch=.12,armor=1),
 spider=Beast('spider',h=1.05,col=(.36,.08,.3),col2=(.12,.08,.1)),
 scarab=Beast('spider',shell=True,seq=True,h=1.0,col=(.1,.55,.6),col2=(.1,.09,.12),eyes=(.3,.8,1)),
 mummy=H(h=1.05,skin=(.66,.57,.4),cloth=(.6,.52,.36),pants=(.6,.52,.36),wraps=True,flare=0,eyes=(.4,1,.5),claws=True,hunch=.18,sleeve=2),
 boa=Beast('boa',h=1.15,col=(.6,.08,.3),col2=(.95,.45,.65),eyes=(1,.9,.2)),
 frog=Beast('frog',h=1.15,col=(.2,.38,.12),col2=(.6,.55,.25),eyes=(1,.7,.1)),
 harpy=Beast('bat',feather=True,h=1.25,col=(.5,.42,.35),col2=(.2,.13,.12)),
 knight=H(h=1.2,bulk=1.15,skin=(.1,.08,.1),cloth=(.1,.08,.12),armor=2,trim=(.36,.3,.4),shoulders=1.35,helm=(.3,.26,.34),horns=(.15,.13,.17),eyes=(1,.25,.05),weapon='bigsword',cape=(.35,.04,.08),flare=0),
 spewer=H(h=1.12,bulk=1.35,belly=1.9,skin=(.5,.52,.28),cloth=(.42,.44,.25),sleeve=0,pants=(.25,.18,.14),claws=True,eyes=(1,1,.3),flare=0,head=.85,hunch=.1),
 mannequin=H(skin=(.85,.78,.74),cloth=(.85,.35,.1),kind='sequin',mask=(.9,.9,.95),flare=1.5,boots=(.8,.8,.85),weapon='sword',hair=(.05,.05,.06),bulk=.92,head=1.02),
 siren=H(h=1.05,skin=(.45,.55,.7),cloth=(.25,.05,.28),kind='sequin',hair=(.85,.85,.95),hairlen=2,skirt=(.3,.05,.32),eyes=(1,.3,.9),wings=(.3,.05,.15),bulk=.88,flare=1.4,glow=(1,.3,.8),horns=(.2,.1,.15)),
 golem=H(h=1.3,bulk=1.6,skin=(.5,.45,.36),cloth=(.48,.42,.33),pants=(.44,.38,.3),sleeve=2,shoulders=1.2,trim=(.5,.45,.36),eyes=(.4,1,.5),flare=0,head=.8),
 bear=Beast('wolf',h=1.5,col=(.3,.17,.08),eyes=(1,.8,.3)),
)
def camhead(f):
    k=mat((.05,.05,.06),.4,.3); g=mat((.1,.25,.4),.05,.5); r=mat((1,.1,.05),.5,0,8,1,0); h=f('hea'); h.box((0,0,.17),(.3,.2,.2),k,bev=.02); h.tube([(.15,0,.17),(.29,0,.17)],[.075,.09],k,14); h.ball((.28,0,.17),(.03,.075,.075),g); [h.tube([(x,-.03,.36),(x,.03,.36)],.09,k,14) for x in(-.09,.1)]; h.ball((.12,.09,.28),.02,r)
def paddle(f):
    w=f('wpn'); w.tube([(-.1,0,0),(.25,0,0)],.016,mat((.25,.14,.07),.6),7); w.box((.42,0,0),(.36,.03,.36),mat((.92,.9,.85),.6)); w.torus((.42,.02,0),.1,.022,mat((.75,.05,.08),.5),rot=(PI/2,0,0),n=18,seg=6)
def bow_tie(f): m=mat((.75,.05,.08),.5); f('tor').ball((.09,.045,.335),(.02,.045,.03),m); f('tor').ball((.09,-.045,.335),(.02,.045,.03),m)
def icing(f):
    w=mat((.95,.93,.9),.6,0,0,1,0); [f('tor').ball((.135,0,.06+.09*i),.024,mat(c,.3)) for i,c in enumerate([(.8,.1,.1),(.1,.6,.2),(.8,.1,.1)])]
    for n in('laL','laR'): f(n).torus((0,0,-.17),.05,.013,w,n=14,seg=5)
    for n in('llL','llR'): f(n).torus((0,0,-.22),.055,.013,w,n=14,seg=5)
    f('hea').torus((.075,0,.085),.035,.009,w,rot=(0,PI/2,0),n=14,seg=5)
def shako(f): h=f('hea'); h.tube([(0,0,.18),(-.01,0,.42)],[.1,.115],mat((.05,.05,.07),.4),14); h.torus((0,0,.2),.1,.015,mat((.85,.6,.2),.3,.9),n=16,seg=5); h.tube([(.08,0,.38),(.08,0,.52)],[.03,.01],mat((.85,.1,.1),.7),7); h.box((.08,0,.06),(.05,.07,.05),mat((.95,.93,.9),.5))
def ribbons(f):
    r=mat((.75,.04,.06),.55,0,0,8,.2); [f('tor').torus((0,0,z),.17,.03,r,n=22,seg=6) for z in(.06,.24)]
    for n in('uaL','uaR','laL','laR','ulL','ulR','llL','llR'): f(n).torus((0,0,-.12),.095,.02,r,n=16,seg=5)
    e=mat((1,.45,.05),.5,0,7,1,0); [f('hea').ball((.09,y,.15),.02,e) for y in(-.035,.035)]
    s=mat((.75,.55,.2),.95,0,0,40,.5); [f('tor').tube([(-.1,.03*(i-3),.3-.02*abs(i-3)),(-.28,.09*(i-3),.44)],[.02,.004],s,5) for i in range(7)]
    f('hea').tube([(.09,0,.05),(.12,0,-.08),(.1,0,-.2)],[.05,.04,.005],s,7)
MON.update(
 dancer=H(cloth=(.75,.12,.45),kind='sequin',hair=(.07,.04,.03),flare=1.75,skin=(.5,.55,.42),eyes=(1,.9,.4),claws=True,hunch=.14,boots=(.85,.8,.3),collar=(.95,.9,.8),extra=lambda f:(f('hea').ball((-.03,0,.2),(.15,.155,.145),mat((.06,.035,.03),.95,0,0,60,.6,bump=1)))),
 juror=H(bone=True,skin=(.74,.68,.52),eyes=(.3,1,.5),extra=lambda f:(paddle(f),bow_tie(f),f('tor').tube([(0,0,.0),(0,0,.2),(0,0,.35)],[.1,.12,.09],mat((.05,.05,.08),.5),14,True,1.2))),
 camera=H(cloth=(.09,.09,.1),pants=(.09,.09,.1),skin=(.1,.1,.11),flare=.9,extra=camhead,eyes=(1,.1,.1)),
 ginger=H(bulk=1.18,h=.92,skin=(.5,.26,.1),cloth=(.5,.26,.1),pants=(.5,.26,.1),boots=(.5,.26,.1),trim=(.95,.93,.9),flare=0,sleeve=2,head=1.3,claws=False,extra=icing),
 nut=H(h=1.08,bulk=1.05,cloth=(.65,.05,.08),pants=(.92,.9,.88),boots=(.03,.03,.04),trim=(.85,.62,.2),beard=(.95,.95,.95),shoulders=.9,weapon='sword',flare=0,skin=(.85,.6,.45),extra=shako),
 snowman=(rig.Snowman,(),dict(h=1.1)),
)
def amp(f):
    dk=mat((.05,.05,.06),.6); g=mat((.8,.6,.2),.3,.9,0,9,.2)
    for z in(.06,.27): f('tor').ball((-.17,0,z),(.03,.11,.11),dk)
def crown(col,n=9,em=0):
    def g(f):
        m=mat(col,.2,.9 if not em else .2,em,9,.2)
        for i in range(n): a=2*PI*i/n; f('hea').tube([(.08*C(a),.08*S(a),.19),(.13*C(a),.13*S(a),.33+.05*(i%2))],[.018,.002],m,6)
    return g
def nocturne(f):
    crown((.35,.8,1),11,3)(f); m=mat((.55,.8,.95),.12,.3,.4,8,.3)
    for y in(-1,1):
        for i in range(4): f('tor').tube([(-.1,y*.08,.3),(-.3-.03*i,y*(.35+.1*i),.75-.22*i),(-.35,y*(.55+.12*i),.95-.38*i)],[.035,.025,.002],m,6)
def hush(f):
    e=mat((1,.25,.1),.5,0,9,1,0); d=mat((.05,.04,.05),.35,.3,0,12,.4)
    for i in range(7): f('tor').tube([(-.12,0,.02+i*.05),(-.3-.03*S(i),0,.1+i*.075)],[.035,.002],d,6)
    f('tor').ball((.135,0,.24),(.03,.06,.06),e); f('hea').box((.085,0,.07),(.03,.09,.018),e)
    f('pel').tube([(-.08,0,0),(-.3,0,-.25),(-.55,0,-.45),(-.85,0,-.4),(-1.05,0,-.2)],[.1,.09,.07,.045,.004],d,10)
BOSS=dict(
 understudy=H(h=1.7,bulk=1.0,skin=(.62,.5,.55),cloth=(.55,.05,.12),kind='sequin',skirt=(.35,.03,.08),float_=True,hair=(.06,.05,.07),hairlen=2.6,mask=(.92,.9,.85),claws=True,cape=(.2,.02,.05),flare=1.8,eyes=(1,.1,.1),collar=(.7,.05,.1),extra=crown((.9,.7,.25))),
 rhinestone=Beast('spider',shell=True,seq=True,h=2.3,col=(.85,.62,.12),col2=(.14,.1,.16),eyes=(1,.1,.5)),
 critic=H(h=1.75,bulk=1.25,skin=(.75,.72,.62),cloth=(.06,.06,.08),pants=(.05,.05,.06),hat=(.05,.05,.06),bone=False,collar=(.3,.04,.06),weapon='bigsword',eyes=(.4,1,.4),mask=(.85,.82,.7),cape=(.12,.35,.14),flare=1.4,skirt=(.06,.06,.08),armor=0,belly=1.1),
 hush=H(h=2.0,bulk=1.55,skin=(.72,.52,.2),cloth=(.7,.5,.18),pants=(.66,.46,.17),sleeve=2,legs='goat',claws=True,horns=(.8,.62,.28),eyes=(1,.45,.05),flare=0,hunch=.2,trim=(.75,.05,.08),head=1.15,extra=ribbons),
 nocturne=H(h=1.95,bulk=.95,skin=(.55,.72,.9),cloth=(.1,.13,.35),kind='sequin',skirt=(.07,.1,.3),float_=True,hair=(.85,.93,1),hairlen=2.6,eyes=(.5,.9,1),cape=(.08,.1,.28),claws=True,flare=1.9,glow=(.4,.8,1),collar=(.5,.75,.95),extra=nocturne),
)
HIRE=dict(
 archer=H(cloth=(.4,.1,.12),pants=(.2,.12,.1),hair=(.7,.45,.15),hairlen=1.2,bulk=.93,weapon='bow',bow=True,skirt=(.35,.08,.1),shoulders=.6,trim=(.7,.7,.75),flare=.9),
 guard=H(h=1.03,bulk=1.1,cloth=(.75,.6,.3),pants=(.5,.2,.15),armor=1,weapon='spear',helm=(.8,.6,.2),shoulders=.9,skin=(.5,.32,.2),cape=(.6,.15,.1)),
 mage=H(cloth=(.1,.35,.5),kind='sequin',skirt=(.08,.25,.4),glow=(.4,.8,1),hat=(.08,.2,.35),beard=(.8,.8,.8),collar=(.2,.6,.8),flare=1.4),
 berserk=H(h=1.1,bulk=1.35,cloth=(.35,.4,.5),pants=(.25,.2,.2),hair=(.9,.8,.5),beard=(.9,.8,.5),hairlen=1.3,sleeve=0,weapon='bigsword',shoulders=1.1,collar=(.7,.7,.72)),
)
G=lambda **k:H(**k)
NPC=dict(
 ulla=G(cloth=(.55,.25,.5),skirt=(.45,.18,.4),hair=(.8,.8,.82),hairlen=.8,flare=1.6,skin=SK), # healer
 torsten=G(bulk=1.35,cloth=(.3,.2,.12),pants=(.2,.2,.25),beard=(.15,.1,.08),hair=(.15,.1,.08),weapon='hammer',sleeve=0,skirt=(.25,.15,.08)),
 kaj=G(cloth=(.8,.5,.1),pants=(.35,.2,.4),hat=(.3,.1,.1),beard=(.5,.3,.1),flare=1.5,bulk=1.1,belly=.8),
 liv=G(cloth=(.3,.35,.4),pants=(.2,.2,.25),hair=(.75,.3,.1),hairlen=1.2,armor=1,weapon='spear',shoulders=.8),
 omar=G(cloth=(.9,.85,.7),skirt=(.85,.8,.65),skin=(.45,.28,.18),beard=(.1,.08,.07),hat=(.6,.1,.15),flare=1.7,belly=1),
 zaina=G(cloth=(.1,.5,.5),kind='sequin',skirt=(.1,.4,.45),skin=(.5,.32,.2),hair=(.06,.04,.04),hairlen=1.6,flare=1.4),
 dagny=G(cloth=(.25,.4,.25),pants=(.3,.25,.15),hair=(.5,.35,.15),bulk=1.1,weapon='hammer',sleeve=0,flare=1.2),
 emeka=G(cloth=(.5,.15,.6),kind='sequin',skin=(.28,.17,.11),hair=(.05,.04,.04),flare=1.8,collar=(.9,.7,.2),hat=(.45,.1,.5)),
 prompter=G(h=1.05,cloth=(.05,.05,.07),skirt=(.05,.05,.07),mask=(.9,.9,.9),float_=True,flare=1.6,cape=(.05,.05,.07),eyes=(1,.95,.7)),
 sigge=G(cloth=(.85,.85,.9),pants=(.85,.85,.9),kind='sequin',hair=(.85,.65,.3),flare=1.8,hairlen=.6,wings=(.95,.92,.85)),
 astrid=G(cloth=(.6,.12,.12),skirt=(.2,.25,.45),hair=(.9,.9,.92),hairlen=1.5,cape=(.8,.8,.82),flare=1.2),
 halvar=G(bulk=1.4,cloth=(.45,.45,.5),pants=(.25,.2,.2),beard=(.7,.35,.12),hair=(.7,.35,.12),horns=True,helm=(.5,.5,.55),sleeve=0,weapon='axe',collar=(.75,.75,.78)),
)
def go(name,rig,anims,cw,ch,ax,ay,dirs=8,only=None,spp=10,frames_only=False):
    cells,idx=sheet(rig,anims,dirs,only=only); out=[]
    ck=max(8,int(6.5e6/(cw*ch)))
    for i in range(0,len(cells),ck): out+=render_cells(cells[i:i+ck],cw,ch,ax,ay,'/tmp/%s.png'%name.replace('/','_'),spp)
    r,sz=pack(out,ax,ay,os.path.join(OUT,'actors',name+'.webp'),4096 if cw>400 else 2048)
    j=dict(a=idx,d=dirs,f=r); json.dump(j,open(os.path.join(OUT,'actors',name+'.json'),'w'),separators=(',',':')); print(name,sz,flush=True)
def main(sel):
    HA=dict(idle=4,walk=8,attack=7,cast=6,hit=1,die=6); MA=dict(idle=3,walk=8,attack=6,hit=1,die=5); t0=time.time()
    for grp in sel:
        reset(10)
        if grp in HEROES:
            for i,o in enumerate(HEROES[grp]): 
                p=os.path.join(OUT,'actors',f'{grp}{i}.json')
                if not os.path.exists(p): go(f'{grp}{i}',build(o),HA,200,190,100,136)
            for w in WEP:
                if os.path.exists(os.path.join(OUT,'actors',f'{grp}_{w}.json')): continue
                o=dict(HEROES[grp][0]); o.update(shield=w=='shield',weapon=None if w=='shield' else w,bow=w=='bow',staff=w in('staff','spear'))
                a=HA if w!='bow' else HA
                if w=='shield':
                    o2=dict(o,shield=False); r=build(o2); f=M(); shield_mesh(f,o); r.meshes['shd']=f.mesh(); pz=r.pose
                    r.pose=(lambda pz: lambda an,t: (lambda m:(m.__setitem__('shd',m['laL']),m)[1])(pz(an,t)))(pz); go(f'{grp}_{w}',r,HA,220,220,110,160,only={'shd'},spp=6)
                else: go(f'{grp}_{w}',build(o),HA,280,280,140,190,only={'wpn'},spp=6)
        elif grp in ('mon0','mon1'):
            ks=list(MON); ks=ks[::2] if grp=='mon0' else ks[1::2]
            for k in ks:
                if not os.path.exists(os.path.join(OUT,'actors',k+'.json')):
                    r=REB(MON_SPEC[k]); go(k,r,dict(MA,cast=5) if k in('shaman','skelmage','siren') else MA,240,240,120,176)
        elif grp=='boss':
            for k in BOSS:
                if not os.path.exists(os.path.join(OUT,'actors',k+'.json')): go(k,REB(MON_SPEC[k]),dict(idle=4,walk=8,attack=6,cast=5,hit=1,die=6),440,430,220,315)
        elif grp=='npc':
            for k in HIRE:
                if not os.path.exists(os.path.join(OUT,'actors',k+'.json')): go(k,REB(MON_SPEC[k]),dict(MA,cast=5) if k=='mage' else MA,240,240,120,176)
            for k in NPC:
                if os.path.exists(os.path.join(OUT,'actors',k+'.json')): continue
                r=REB(MON_SPEC[k]); cells=[]
                for i in range(6): 
                    Mx=r.pose('idle',i/6); cells.append([(me,RZ(math.radians(45))@Mx[b],False) for b,me in r.meshes.items()])
                fr=render_cells(cells,150,160,75,122,'/tmp/npc.png',24); rr,sz=pack(fr,75,122,os.path.join(OUT,'actors',k+'.webp')); json.dump(dict(a=dict(idle=[0,6]),d=1,f=rr),open(os.path.join(OUT,'actors',k+'.json'),'w'),separators=(',',':')); print(k,sz,flush=True)
        print(grp,'done',time.time()-t0,flush=True)
MON_SPEC={**MON,**BOSS,**HIRE,**NPC}
def build(o): return Humanoid(**o)
def REB(sp): return sp[0](*sp[1],**sp[2])

if __name__=='__main__': main(sys.argv[1:])
