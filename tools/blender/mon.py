import bpy,sys,math,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from skimage.measure import marching_cubes
P=lambda x,y:((x-408)/100,(915-y)/100)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
root=bpy.data.objects.new('root',None);S.collection.objects.link(root)
body=bpy.data.objects.new('body',None);S.collection.objects.link(body);body.parent=root
LIGHT=Vector((-.42,-.62,.72)).normalized()
def hexc(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return [x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c]+[1]
def toon(name,stops,flat=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
    o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');l.new(e.outputs[0],o.inputs[0])
    if flat:e.inputs[0].default_value=hexc(stops);return m
    g=n.new('ShaderNodeNewGeometry');d=n.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';d.inputs[1].default_value=LIGHT;l.new(g.outputs['Normal'],d.inputs[0])
    a=n.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=.5;a.inputs[2].default_value=.5;l.new(d.outputs['Value'],a.inputs[0])
    r=n.new('ShaderNodeValToRGB');cr=r.color_ramp;cr.interpolation='LINEAR'
    while len(cr.elements)>1:cr.elements.remove(cr.elements[-1])
    cr.elements[0].position=stops[0][0];cr.elements[0].color=hexc(stops[0][1])
    for p,c in stops[1:]:cr.elements.new(p).color=hexc(c)
    l.new(a.outputs[0],r.inputs[0]);l.new(r.outputs[0],e.inputs[0]);return m
RED=toon('red',[(0,'#86030f'),(.33,'#a00411'),(.40,'#c90913'),(.62,'#e80f12'),(.84,'#fb1512'),(.945,'#ff2a16'),(.972,'#ff7a34'),(.992,'#ffb866'),(1,'#ffd9a0')])
WING=toon('wing',[(0,'#8a0512'),(.35,'#ab0716'),(.42,'#c50c1a'),(1,'#e01020')])
CREAM=toon('cream',[(0,'#c99a68'),(.34,'#d8ae7c'),(.42,'#efcf9f'),(1,'#f8e0b6')])
WHITE=toon('white',[(0,'#a9a9bd'),(.4,'#c9c9d8'),(.5,'#ffffff'),(1,'#ffffff')])
BLACK=toon('black','#120a0c',True);WF=toon('wf','#ffffff',True);GLOW=toon('glow','#ff9a48',True);DK=toon('dk','#8d0914',True);LINE=toon('line','#a87a4c',True);TIP=toon('tip','#f7d3b0',True)
OUT=bpy.data.materials.new('out');OUT.use_nodes=True
n=OUT.node_tree.nodes;l=OUT.node_tree.links;n.clear();o=n.new('ShaderNodeOutputMaterial');mx=n.new('ShaderNodeMixShader');g=n.new('ShaderNodeNewGeometry');t=n.new('ShaderNodeBsdfTransparent');e=n.new('ShaderNodeEmission');e.inputs[0].default_value=hexc('#1c0608');lp=n.new('ShaderNodeLightPath')
l.new(g.outputs['Backfacing'],mx.inputs[0]);l.new(t.outputs[0],mx.inputs[1]);l.new(e.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o.inputs[0])
TREES={}
def mesh(name,v,f,mat,parent=body,pivot=(0,0,0),outline=.085,smooth=True):
    pv=Vector(pivot);me=bpy.data.meshes.new(name);me.from_pydata([Vector(p)-pv for p in v],[],f);me.update()
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    ob=bpy.data.objects.new(name,me);S.collection.objects.link(ob);ob.location=pv;ob.parent=parent;me.materials.append(mat)
    if outline:
        h=me.copy();N=[Vector(x.vector) for x in me.vertex_normals]
        for i,vv in enumerate(h.vertices):vv.co=vv.co+N[i]*outline
        h.materials.clear();h.materials.append(OUT);ho=bpy.data.objects.new(name+'_o',h);S.collection.objects.link(ho);ho.parent=ob
    return ob
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def ell(c,r):
    c=np.array(c);r=np.array(r);
    def f(p):
        q=(p-c)/r;k0=np.linalg.norm(q,axis=-1);k1=np.linalg.norm(q/r,axis=-1);return k0*(k0-1)/np.maximum(k1,1e-6)
    return f
def cone(a,b,r1,r2):
    a=np.array(a,float);b=np.array(b,float);d=b-a;L=d@d
    def f(p):
        t=np.clip(((p-a)@d)/L,0,1);return np.linalg.norm(p-(a+t[...,None]*d),axis=-1)-(r1+(r2-r1)*t)
    return f
def blob(name,fs,lo,hi,mat,k=.25,step=.07,**kw):
    ax=[np.arange(lo[i],hi[i]+step,step) for i in range(3)];p=np.stack(np.meshgrid(*ax,indexing='ij'),-1);d=fs[0](p)
    for f in fs[1:]:d=smin(d,f(p),k)
    v,f,_,_=marching_cubes(d,0,spacing=(step,)*3);v=v+np.array(lo);f=f[:,::-1]
    ob=mesh(name,v.tolist(),f.tolist(),mat,**kw);me=ob.data
    # confere sentido
    c=v.mean(0);nn=np.array([x.vector for x in me.vertex_normals])
    if ((v-c)*nn).sum(1).mean()<0:
        bpy.data.objects.remove(ob.children[0]) if ob.children else None;bpy.data.objects.remove(ob);ob=mesh(name,v.tolist(),f[:,::-1].tolist(),mat,**kw);f=f[:,::-1]
    TREES[name]=(BVHTree.FromPolygons(v.tolist(),f.tolist()),ob,Vector(kw.get('pivot',(0,0,0))));return ob
def dens(poly,s=.08):
    P2=[Vector(p) for p in poly];Q=[]
    for i,a in enumerate(P2):
        b=P2[(i+1)%len(P2)];m=max(1,int((b-a).length/s))
        for j in range(m):Q.append(a.lerp(b,j/m))
    return Q
def smoothp(poly,it=2):
    p=[Vector(q) for q in poly]
    for _ in range(it):
        q=[]
        for i,a in enumerate(p):
            b=p[(i+1)%len(p)];q+=[a.lerp(b,.25),a.lerp(b,.75)]
        p=q
    return p
def inside(p,poly):
    c=False;j=len(poly)-1
    for i in range(len(poly)):
        a,b=poly[i],poly[j]
        if(a.y>p.y)!=(b.y>p.y) and p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x:c=not c
        j=i
    return c
def fill(poly,s=.08):
    B=dens(poly,s);xs=[p.x for p in B];ys=[p.y for p in B];pts=list(B);x=min(xs)
    bd=np.array([[p.x,p.y] for p in B])
    while x<max(xs):
        y=min(ys)
        while y<max(ys):
            q=Vector((x,y))
            if inside(q,B) and np.min(np.hypot(*(bd-[x,y]).T))>s*.45:pts.append(q)
            y+=s
        x+=s
    r=delaunay_2d_cdt(pts,[(i,(i+1)%len(B)) for i in range(len(B))],[],1,1e-5);return r[0],[list(f) for f in r[2]],B
def decal(name,tgt,poly,mat,off=.02,s=.06,smoothit=0):
    poly=[Vector(P(*p)) for p in poly];poly=smoothp(poly,smoothit) if smoothit else poly
    v2,f,_=fill(poly,s);T,ob,pv=TREES[tgt];V=[];ok=[]
    for q in v2:
        h=T.ray_cast(Vector((q.x,-6,q.y)),Vector((0,1,0)))
        if h[0] is None:h=T.find_nearest(Vector((q.x,-1,q.y)))
        V.append(h[0]+Vector((0,-off,0))+h[1]*off*.6-pv)
    # sentido pra camera
    ff=[]
    for t in f:
        nrm=(V[t[1]]-V[t[0]]).cross(V[t[2]]-V[t[0]]);ff.append(t if nrm.y<0 else t[::-1])
    o=mesh(name,V,ff,mat,parent=ob,outline=0);return o
def elp(cx,cy,rx,ry,a=0,n=18):
    a=math.radians(a);return [(cx+math.cos(t)*rx*math.cos(a)-math.sin(t)*ry*math.sin(a),cy+math.cos(t)*rx*math.sin(a)+math.sin(t)*ry*math.cos(a)) for t in [i/n*2*math.pi for i in range(n)]]
def mir(p):return [(816-x,y) for x,y in p]
def stroke(pts,w):
    q=[Vector(p) for p in pts];A=[];B=[]
    for i,p in enumerate(q):
        d=(q[min(i+1,len(q)-1)]-q[max(i-1,0)]).normalized();n_=Vector((-d.y,d.x))*w/2*(1 if 0<i<len(q)-1 else .3);A.append(tuple(p+n_));B.append(tuple(p-n_))
    return A+B[::-1]
def puff(name,poly,th,place,mat,parent,pivot,outline=.085,smoothit=2,s=.09):
    pl=smoothp([Vector(P(*p)) for p in poly],smoothit);v2,f,B=fill(pl,s);bd=np.array([[p.x,p.y] for p in B]);D=np.array([np.min(np.hypot(*(bd-[q.x,q.y]).T)) for q in v2]);mxd=D.max();n=len(v2)
    H=th*np.sqrt(np.clip(D/mxd,0,1));V=[place(q.x,-h,q.y) for q,h in zip(v2,H)]+[place(q.x,h,q.y) for q,h in zip(v2,H)]
    F=[]
    for t in f:
        a,b_,c=[Vector((v2[i].x,v2[i].y)) for i in t];cr=(b_-a).cross(c-a);t=t if cr>0 else t[::-1];F.append(t);F.append([i+n for i in t[::-1]])
    # costura
    E={}
    for t in F[::2]:
        for i in range(3):E[(t[i],t[(i+1)%3])]=1
    for a,b_ in list(E):
        if(b_,a) not in E:F.append([b_,a,a+n,b_+n])
    ob=mesh(name,V,F,mat,parent=parent,pivot=pivot,outline=outline);TREES[name]=(BVHTree.FromPolygons(V,F),ob,Vector(pivot));return ob
def tube(name,pts,rs,mat,parent,pivot,outline=.085,n=14):
    p=[Vector(q) for q in pts];V=[];F=[];up=None
    for i,q in enumerate(p):
        d=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized()
        if up is None:up=d.orthogonal()
        up=(up-d*up.dot(d)).normalized();s=d.cross(up)
        for j in range(n):
            a=j/n*2*math.pi;V.append(q+(up*math.cos(a)+s*math.sin(a))*rs[i])
    for i in range(len(p)-1):
        for j in range(n):F.append([i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j])
    F.append(list(range(n))[::-1]);F.append([(len(p)-1)*n+j for j in range(n)])
    return mesh(name,V,F,mat,parent=parent,pivot=pivot,outline=outline)
def spline(P0,m=8):
    q=[Vector(p) for p in P0];R=[]
    for i in range(len(q)-1):
        a,b_,c,d=q[max(i-1,0)],q[i],q[i+1],q[min(i+2,len(q)-1)]
        for j in range(m):
            t=j/m;R.append(.5*((2*b_)+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t**3))
    return R+[q[-1]]
exec(open('brasalor.py').read())
