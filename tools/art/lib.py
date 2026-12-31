"""Procedural modelling + sprite rendering helpers (Blender as a module)."""
import bpy, bmesh, math, os, json, random
import numpy as np
from mathutils import Matrix, Vector, Euler, noise
from PIL import Image
PPU = 48*math.sqrt(2)*1.25          # sprite pixels per world unit (game draws at 0.8)
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'assets')
R = Vector((-1,1,0)).normalized(); U = Vector((-0.353553,-0.353553,0.866025)); B = Vector((0.612372,0.612372,0.5))
S = math.sin; C = math.cos; PI = math.pi

def reset(spp=12):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=False
    c.use_denoising=True; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=2; c.transparent_max_bounces=4
    c.caustics_reflective=False; c.caustics_refractive=False; c.pixel_filter_type='BLACKMAN_HARRIS'; c.filter_width=1.2
    sc.render.film_transparent=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'; sc.render.use_persistent_data=False; sc.render.threads_mode='AUTO'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
    bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value=(.42,.46,.62,1); bg.inputs[1].default_value=.55
    def sun(d,e,col,ang):
        l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=col; l.angle=ang
        o=bpy.data.objects.new('s',l); sc.collection.objects.link(o)
        o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
    # directions given in camera space (right, up, back) so sprites & walls match
    v=lambda r,u,b: R*r+U*u+B*b
    sun(v(-.75,1.0,.55),3.6,(1,.92,.78),.12)
    sun(v(.95,.25,-.45),2.2,(.55,.68,1),.3)
    sun(v(.3,-.2,1),.55,(1,.85,.75),.8)
    return sc

_m={}
def mat(col, rough=.7, metal=0, emit=0, noise_s=14, noise_a=.28, kind='noise', bump=.25):
    key=(tuple(col),rough,metal,emit,noise_s,noise_a,kind,bump)
    if key in _m:
        try: _m[key].name; return _m[key]
        except ReferenceError: pass
    m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; n=nt.nodes; L=nt.links
    p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    c=(*col,1)
    tc=n.new('ShaderNodeTexCoord')
    if kind=='sequin':
        v=n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=noise_s; L.new(tc.outputs['Object'],v.inputs['Vector'])
        r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*[x*.35 for x in col],1); r.color_ramp.elements[1].color=(*[min(1,x*1.7+.12) for x in col],1)
        s=n.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'],s.inputs[0]); L.new(s.outputs[0],r.inputs[0]); L.new(r.outputs[0],p.inputs['Base Color'])
    elif kind in('brick','tile'):
        t=n.new('ShaderNodeTexBrick'); t.inputs['Scale'].default_value=noise_s; t.inputs['Color1'].default_value=c; t.inputs['Color2'].default_value=(*[x*.62 for x in col],1)
        t.inputs['Mortar'].default_value=(*[x*.18 for x in col],1); t.inputs['Mortar Size'].default_value=.022
        if kind=='tile': t.offset=0; t.inputs['Brick Width'].default_value=.25; t.inputs['Row Height'].default_value=.25
        nt.nodes.remove(tc); a=n.new('ShaderNodeUVMap'); L.new(a.outputs[0],t.inputs['Vector'])
        z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=7; z.inputs['Detail'].default_value=6; L.new(a.outputs[0],z.inputs['Vector'])
        mx=n.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.75; L.new(t.outputs[0],mx.inputs[1])
        rr=n.new('ShaderNodeValToRGB'); rr.color_ramp.elements[0].position=.3; rr.color_ramp.elements[0].color=(.25,.25,.25,1); rr.color_ramp.elements[1].position=.62
        L.new(z.outputs[0],rr.inputs[0]); L.new(rr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],p.inputs['Base Color'])
        b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.7; b.inputs['Distance'].default_value=.03; b.invert=True; L.new(t.outputs['Fac'],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal'])
    elif noise_a>0:
        z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=noise_s; z.inputs['Detail'].default_value=4; L.new(tc.outputs['Object'],z.inputs['Vector'])
        r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.33; e[1].position=.66
        e[0].color=(*[x*(1-noise_a*1.6) for x in col],1); e[1].color=(*[min(1,x*(1+noise_a)) for x in col],1)
        L.new(z.outputs[0],r.inputs[0]); L.new(r.outputs[0],p.inputs['Base Color'])
        if bump:
            b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.03; L.new(z.outputs[0],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal'])
    else: p.inputs['Base Color'].default_value=c
    if emit: p.inputs['Emission Color'].default_value=c; p.inputs['Emission Strength'].default_value=emit
    _m[key]=m; return m

class M:
    """mesh builder: collects primitives, one material slot each"""
    def __init__(s): s.bm=bmesh.new(); s.mats=[]; s.uv=s.bm.loops.layers.uv.new('uv')
    def _slot(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def _fin(s,geom,mt,smooth=True,tm=None):
        vs=[v for v in geom if isinstance(v,bmesh.types.BMVert)]
        if tm is not None: bmesh.ops.transform(s.bm,matrix=tm,verts=vs)
        i=s._slot(mt); fs=set(f for v in vs for f in v.link_faces)
        for f in fs: f.material_index=i; f.smooth=smooth
        return vs
    def ball(s,p,r,mt,rot=None,seg=14):
        r=(r,r,r) if not hasattr(r,'__len__') else r
        g=bmesh.ops.create_uvsphere(s.bm,u_segments=seg,v_segments=max(6,seg*2//3),radius=1)['verts']
        t=Matrix.Translation(p)@(Euler(rot).to_matrix().to_4x4() if rot else Matrix())@Matrix.Diagonal((*r,1))
        s._fin(g,mt,True,t); return s
    def box(s,p,d,mt,rot=None,bev=.012,taper=1):
        g=bmesh.ops.create_cube(s.bm,size=1)['verts']
        for v in g:
            if v.co.z>0: v.co.x*=taper; v.co.y*=taper
        t=Matrix.Translation(p)@(Euler(rot).to_matrix().to_4x4() if rot else Matrix())@Matrix.Diagonal((*d,1))
        s._fin(g,mt,False,t)
        for f in set(f for v in g for f in v.link_faces):
            nn=f.normal; f.normal_update(); nn=f.normal
            for l in f.loops:
                q=l.vert.co; ax=max(range(3),key=lambda k:abs(nn[k]))
                l[s.uv].uv=((q.x+q.y) if ax!=2 else q.x, q.z if ax!=2 else q.y)
        if bev:
            es=list(set(e for v in g for e in v.link_edges)); i=s._slot(mt)
            r=bmesh.ops.bevel(s.bm,geom=es,offset=min(bev,min(d)*.3),segments=1,affect='EDGES')
            for f in r['faces']: f.material_index=i
        return s
    def tube(s,pts,rad,mt,seg=10,cap=True,flat=1,smooth=True):
        """swept tube through pts w/ radii; flat squashes the binormal"""
        pts=[Vector(p) for p in pts]; n=len(pts)
        rad=[rad]*n if not hasattr(rad,'__len__') else rad
        rings=[]; prev=None
        for i,p in enumerate(pts):
            d=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalized()
            a=prev if prev is not None else (Vector((0,1,0)) if abs(d.y)<.9 else Vector((1,0,0)))
            a=(a-d*a.dot(d)).normalized(); prev=a; b=d.cross(a)
            rings.append([s.bm.verts.new(p+a*rad[i]*C(2*PI*k/seg)+b*rad[i]*flat*S(2*PI*k/seg)) for k in range(seg)])
        for i in range(n-1):
            for k in range(seg): s.bm.faces.new((rings[i][k],rings[i][(k+1)%seg],rings[i+1][(k+1)%seg],rings[i+1][k]))
        if cap:
            s.bm.faces.new(rings[0][::-1]); s.bm.faces.new(rings[-1])
        s._fin([v for r in rings for v in r],mt,smooth); return s
    def limb(s,a,b,ra,rb,mt,seg=10):
        s.tube([a,b],[ra,rb],mt,seg); s.ball(a,ra,mt,seg=10); s.ball(b,rb,mt,seg=10); return s
    def lathe(s,prof,mt,seg=16,p=(0,0,0),smooth=True):
        """prof list of (r,z)"""
        return s.tube([(p[0],p[1],p[2]+z) for r,z in prof],[max(r,.001) for r,z in prof],mt,seg,True,1,smooth)
    def torus(s,p,Rr,r,mt,rot=(0,0,0),n=20,seg=8):
        e=Euler(rot).to_matrix(); vs=[]
        for i in range(n):
            a=2*PI*i/n
            vs.append([s.bm.verts.new(Vector(p)+e@Vector(((Rr+r*C(2*PI*k/seg))*C(a),(Rr+r*C(2*PI*k/seg))*S(a),r*S(2*PI*k/seg)))) for k in range(seg)])
        for i in range(n):
            for k in range(seg): s.bm.faces.new((vs[i][k],vs[(i+1)%n][k],vs[(i+1)%n][(k+1)%seg],vs[i][(k+1)%seg]))
        s._fin([v for q in vs for v in q],mt); return s
    def poly(s,pts,th,mt,tm=None):
        """extruded polygon in XZ plane, thickness th along Y"""
        a=[s.bm.verts.new((x,-th/2,z)) for x,z in pts]; b=[s.bm.verts.new((x,th/2,z)) for x,z in pts]; n=len(pts)
        s.bm.faces.new(a); s.bm.faces.new(b[::-1])
        for i in range(n): s.bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
        s._fin(a+b,mt,False,tm); return s
    def rock(s,p,r,mt,seed=0,amp=.35,sub=3,freq=1.6,flat=False):
        r=(r,r,r) if not hasattr(r,'__len__') else r
        g=bmesh.ops.create_icosphere(s.bm,subdivisions=sub,radius=1)['verts']
        for v in g:
            k=1+amp*noise.fractal(v.co*freq+Vector((seed*7.1,seed*3.3,seed)),1,2,4); v.co*=k
        s._fin(g,mt,not flat,Matrix.Translation(p)@Matrix.Diagonal((*r,1))); return s
    def mesh(s):
        me=bpy.data.meshes.new('x'); bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(m)
        return me

def render_cells(cells, cw, ch, ax, ay, tmp='/tmp/r.png', spp=None):
    """cells: list of [(mesh, Matrix, holdout)]. cw,ch cell px; anchor px. returns list of RGBA arrays"""
    sc=bpy.context.scene; n=len(cells); cols=max(1,int(math.sqrt(n*ch/cw)+.5)); rows=-(-n//cols)
    W,H=cols*cw,rows*ch; objs=[]
    if spp: sc.cycles.samples=spp
    for i,parts in enumerate(cells):
        gx,gy=i%cols,i//cols
        cx=(gx*cw+ax-W/2)/PPU; cy=(H/2-(gy*ch+ay))/PPU
        off=Matrix.Translation(R*cx+U*cy+B*((i*37%101)*4))
        for me,mx,ho in parts:
            o=bpy.data.objects.new('o',me); o.matrix_world=off@mx; o.is_holdout=ho; sc.collection.objects.link(o); objs.append(o)
    if 'cam' not in bpy.data.objects:
        cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); cd.type='ORTHO'; cd.clip_end=3000
    cam=bpy.data.objects['cam']; sc.camera=cam
    m=Matrix.Identity(4)
    for r in range(3): m[r][0]=R[r]; m[r][1]=U[r]; m[r][2]=B[r]; m[r][3]=B[r]*1000
    cam.matrix_world=m; cam.data.ortho_scale=max(W,H)/PPU
    sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100; sc.render.filepath=tmp
    bpy.ops.render.render(write_still=True)
    im=np.array(Image.open(tmp).convert('RGBA'))
    for o in objs: bpy.data.objects.remove(o)
    return [im[(i//cols)*ch:(i//cols+1)*ch,(i%cols)*cw:(i%cols+1)*cw] for i in range(n)]

def pack(frames, ax, ay, path, maxw=2048, q=88):
    """trim + shelf-pack. frames list of RGBA. returns rect list [x,y,w,h,ox,oy] (ox,oy = offset of rect from anchor)"""
    rs=[]
    for f in frames:
        a=f[...,3]>10; ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]
        rs.append((0,0,1,1) if len(ys)==0 else (xs[0],ys[0],xs[-1]+1-xs[0],ys[-1]+1-ys[0]))
    order=sorted(range(len(rs)),key=lambda i:-rs[i][3]); area=sum((r[2]+2)*(r[3]+2) for r in rs)
    w=min(maxw,max(max(r[2] for r in rs)+2,int(math.sqrt(area)*1.08))); x=y=sh=0; pos={}; 
    for i in order:
        _,_,rw,rh=rs[i]
        if x+rw+2>w: x=0; y+=sh; sh=0
        pos[i]=(x+1,y+1); x+=rw+2; sh=max(sh,rh+2)
    img=np.zeros((y+sh,w,4),np.uint8); out=[]
    for i,(rx,ry,rw,rh) in enumerate(rs):
        px,py=pos[i]; img[py:py+rh,px:px+rw]=frames[i][ry:ry+rh,rx:rx+rw]; out.append([int(v) for v in (px,py,rw,rh,rx-ax,ry-ay)])
    os.makedirs(os.path.dirname(path),exist_ok=True); Image.fromarray(img).save(path,quality=q,method=5,alpha_quality=90)
    return out,(int(w),int(y+sh))
