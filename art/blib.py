import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix, Euler
pi=math.pi
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def lin(h):
    h=h.lstrip('#');return tuple(((int(h[i:i+2],16)/255)**2.2) for i in(0,2,4))
class MB:
    """mesh builder: polygons with per-loop uv, per-face colour + material"""
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.c=[];s.m=[];s.sm=[]
    def add(s,V,F,mat,col='#ffffff',uv=None,M=None,smooth=True):
        b=len(s.v)
        if M is not None: V=[M@Vector(p) for p in V]
        s.v+= [tuple(p) for p in V];col=lin(col) if isinstance(col,str) else col
        flip=M is not None and M.to_3x3().determinant()<0
        for i,f in enumerate(F):
            u=uv[i] if uv is not None else [(0,0)]*len(f)
            f=[b+k for k in f]
            if flip: f=f[::-1];u=list(u)[::-1]
            s.f.append(f);s.uv.append(u);s.c.append(col);s.m.append(mat);s.sm.append(smooth)
        return s
    def join(s,o,M=None):
        b=len(s.v);s.v+=[tuple(M@Vector(p)) for p in o.v] if M is not None else o.v
        fl=M is not None and M.to_3x3().determinant()<0
        s.f+=[[b+k for k in (f[::-1] if fl else f)] for f in o.f];s.uv+=[list(u)[::-1] if fl else u for u in o.uv];s.c+=o.c;s.m+=o.m;s.sm+=o.sm;return s
    def obj(s,name,mats,sharp=35,parent=None,loc=None,rot=None):
        me=bpy.data.meshes.new(name);me.from_pydata(s.v,[],s.f)
        names=sorted(set(s.m));[me.materials.append(mats[n]) for n in names]
        me.polygons.foreach_set('material_index',[names.index(m) for m in s.m]);me.polygons.foreach_set('use_smooth',s.sm)
        ul=me.uv_layers.new(name='UV');ul.data.foreach_set('uv',[x for u in s.uv for p in u for x in p])
        ca=me.color_attributes.new('Col','BYTE_COLOR','CORNER');ca.data.foreach_set('color',[x for f,c in zip(s.f,s.c) for _ in f for x in (*c[:3],1)])
        me.set_sharp_from_angle(angle=math.radians(sharp));me.validate();me.update()
        o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
        if parent: o.parent=parent
        if loc: o.location=loc
        if rot: o.rotation_mode='QUATERNION';o.rotation_quaternion=rot
        return o
def T(x=0,y=0,z=0,rx=0,ry=0,rz=0,s=1):
    S=Matrix.Diagonal((*((s,s,s) if not hasattr(s,'__len__') else s),1))
    return Matrix.Translation((x,y,z))@Euler((rx,ry,rz)).to_matrix().to_4x4()@S
def rect(R,name,A=(2048,2048)):
    x,y,w,h=R[name];return (x/A[0],1-(y+h)/A[1],(x+w)/A[0],1-y/A[1])
def lathe(mb,prof,seg,mat,col='#ffffff',M=None,uvr=None,cap=False,a0=0,a1=2*pi,smooth=True,uvs=None):
    """prof [(r,z)], uvr=(u0,v0,u1,v1) wraps label round. prof listed bottom->top gives outward normals"""
    full=abs(a1-a0-2*pi)<1e-6;n=seg if full else seg+1;V=[]
    d=[0]
    for a,b in zip(prof,prof[1:]): d.append(d[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    for r,z in prof: V+=[(r*math.cos(a0+(a1-a0)*i/seg),r*math.sin(a0+(a1-a0)*i/seg),z) for i in range(n)]
    F=[];U=[];u0,v0,u1,v1=uvr or (0,0,1,1);L=d[-1] or 1
    if uvs and not uvr: u1=uvs[0];v1=uvs[1]
    for j in range(len(prof)-1):
        for i in range(seg):
            k=(i+1)%n;F.append([j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i])
            a,b=u0+(u1-u0)*i/seg,u0+(u1-u0)*(i+1)/seg;c,e=v0+(v1-v0)*d[j]/L,v0+(v1-v0)*d[j+1]/L;U.append([(a,c),(b,c),(b,e),(a,e)])
    # drop degenerate
    F2,U2=[],[]
    for f,u in zip(F,U):
        keep=[q for q in range(4) if not any((Vector(V[f[q]])-Vector(V[f[p]])).length<1e-7 for p in range(q))]
        if len(keep)>2: F2.append([f[q] for q in keep]);U2.append([u[q] for q in keep])
    mb.add(V,F2,mat,col,U2,M,smooth)
def disc(mb,r,z,seg,mat,col='#ffffff',M=None,uvr=None,up=True,hole=0):
    u0,v0,u1,v1=uvr or (0,0,1,1);uc,vc=(u0+u1)/2,(v0+v1)/2;du,dv=(u1-u0)/2,(v1-v0)/2
    P=[(math.cos(2*pi*i/seg),math.sin(2*pi*i/seg)) for i in range(seg)]
    uv=lambda c,s,k:(uc+du*c*k,vc+dv*s*k)
    if hole:
        V=[(r*c,r*s,z) for c,s in P]+[(hole*c,hole*s,z) for c,s in P];F=[];U=[]
        for i in range(seg):
            k=(i+1)%seg;f=[i,k,seg+k,seg+i];u=[uv(*P[i],1),uv(*P[k],1),uv(*P[k],hole/r),uv(*P[i],hole/r)];F.append(f if up else f[::-1]);U.append(u if up else u[::-1])
    else:
        V=[(r*c,r*s,z) for c,s in P];f=list(range(seg));u=[uv(c,s,1) for c,s in P];F=[f if up else f[::-1]];U=[u if up else u[::-1]]
    mb.add(V,F,mat,col,U,M,False)
def box(mb,sx,sy,sz,mat,col='#ffffff',M=None,bev=0,uv=None,uvscale=None,faces=None,seg=2):
    """bevelled box centred xy, base z=0. uv scale -> planar units. faces: {'top':rect,...}"""
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector((v.co.x*sx,v.co.y*sy,(v.co.z+.5)*sz))
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,.45*min(sx,sy,sz)),segments=seg,profile=.6,affect='EDGES')
    bm.normal_update();V=[v.co.copy() for v in bm.verts];k=uvscale or 1
    long=max((sx,'x'),(sy,'y'),(sz,'z'))[1]
    for f in bm.faces:
        n=f.normal;ax=max(range(3),key=lambda i:abs(n[i]));U=[]
        key={(0,1):'right',(0,-1):'left',(1,1):'back',(1,-1):'front',(2,1):'top',(2,-1):'bottom'}[(ax,1 if n[ax]>0 else -1)]
        fr=(faces or {}).get(key)
        for v in f.verts:
            x,y,z=v.co
            a,b={0:(y,z),1:(x,z),2:(x,y)}[ax]
            if fr:
                A,B={0:(sy,sz),1:(sx,sz),2:(sx,sy)}[ax];p=a/A+.5;q=(b/B) if ax!=2 else b/B+.5
                if key in('left','back'): p=1-p
                p=min(max(p,0),1);q=min(max(q,0),1);U.append((fr[0]+(fr[2]-fr[0])*p,fr[1]+(fr[3]-fr[1])*q))
            else:
                if (ax==0 and long!='y') or (ax==1 and long=='z') or (ax==2 and long=='y'): a,b=b,a
                U.append((a/k,b/k))
        mb.add([v.co for v in f.verts],[list(range(len(f.verts)))],mat if not fr or 'mat' not in (faces or {}) else faces['mat'],'#ffffff' if fr else col,[U],M,True)
    bm.free()
def tube(mb,P,r,seg,mat,col='#ffffff',M=None,closed=False,uvs=(1,1),caps=True):
    P=[Vector(p) for p in P];n=len(P);R=r if hasattr(r,'__len__') else [r]*n;V=[];up=None
    for i in range(n):
        t=(P[(i+1)%n]-P[i-1]) if closed else (P[min(i+1,n-1)]-P[max(i-1,0)]);t.normalize()
        if up is None: up=t.orthogonal().normalized()
        up=(up-t*up.dot(t)).normalized();b=t.cross(up)
        V+=[P[i]+(up*math.cos(2*pi*k/seg)+b*math.sin(2*pi*k/seg))*R[i] for k in range(seg)]
    F=[];U=[];m=n if closed else n-1
    for i in range(m):
        for k in range(seg):
            q=(k+1)%seg;j=(i+1)%n;F.append([i*seg+k,i*seg+q,j*seg+q,j*seg+k]);U.append([(i/m*uvs[0],k/seg*uvs[1]),(i/m*uvs[0],(k+1)/seg*uvs[1]),((i+1)/m*uvs[0],(k+1)/seg*uvs[1]),((i+1)/m*uvs[0],k/seg*uvs[1])])
    if caps and not closed: F+=[list(range(seg))[::-1],[(n-1)*seg+k for k in range(seg)]];U+=[[(0,0)]*seg]*2
    mb.add(V,F,mat,col,U,M)
def ball(mb,r,mat,col='#ffffff',M=None,seg=20,rings=12,squash=1):
    lathe(mb,[(max(1e-9,r*math.sin(pi*i/rings)),-r*squash*math.cos(pi*i/rings)) for i in range(rings+1)],seg,mat,col,M)
def gear(mb,r,n,th,mat,col,M=None,hole=.18,spokes=5,rim=.72):
    """spoked gear in xy plane"""
    d=.42*2*pi*r/n;P=[]
    for i in range(n):
        for da,q in((-.28,r-d*.9),(-.17,r),(.17,r),(.28,r-d*.9)): a=(i+da)*2*pi/n;P.append((q*math.cos(a),q*math.sin(a)))
    N=len(P);ri=(r-d*.9)*rim if spokes else r*hole;I=[(ri*math.cos(math.atan2(y,x)),ri*math.sin(math.atan2(y,x))) for x,y in P]
    def ring(A,B):
        k=len(A);V=[(x,y,th/2) for x,y in A]+[(x,y,th/2) for x,y in B]+[(x,y,-th/2) for x,y in A]+[(x,y,-th/2) for x,y in B];F=[]
        for i in range(k):
            j=(i+1)%k;F+=[[i,j,k+j,k+i],[2*k+j,2*k+i,3*k+i,3*k+j],[2*k+i,2*k+j,j,i],[k+i,k+j,3*k+j,3*k+i]]
        mb.add(V,F,mat,col,None,M)
    ring(P,I)
    if spokes:
        hb=r*(hole+.12);cn=24;ring([(hb*math.cos(2*pi*i/cn),hb*math.sin(2*pi*i/cn)) for i in range(cn)],[(r*hole*.6*math.cos(2*pi*i/cn),r*hole*.6*math.sin(2*pi*i/cn)) for i in range(cn)])
        for i in range(spokes):
            a=i*2*pi/spokes;L=ri-hb+.04*r*2
            box(mb,L,r*.11,th*.7,mat,col,(M or Matrix())@T(rz=a)@T(hb+L/2-.04*r,0,-th*.35),bev=th*.12,seg=1)
def spring(mb,r,h,turns,wr,mat,col,M=None,seg=6): tube(mb,[(r*math.cos(t*2*pi),r*math.sin(t*2*pi),h*t/turns) for t in np.linspace(0,turns,int(turns*16))],wr,seg,mat,col,M)
def crv(xs,ys,x):
    """monotone-ish smooth interp"""
    xs=np.array(xs,float);ys=np.array(ys,float);d=np.diff(ys)/np.diff(xs);m=np.r_[d[0],[(0 if a*b<=0 else 2*a*b/(a+b)) for a,b in zip(d,d[1:])],d[-1]]
    i=np.clip(np.searchsorted(xs,x)-1,0,len(xs)-2);h=xs[i+1]-xs[i];t=(x-xs[i])/h
    return ys[i]*(1+2*t)*(1-t)**2+h*m[i]*t*(1-t)**2+ys[i+1]*t*t*(3-2*t)+h*m[i+1]*t*t*(t-1)
def loft(mb,S,mat,nx=64,ns=48,col='#ffffff',uv=(0,.5,1,1),M=None):
    """S rows (x,halfw,z0,z1,n). uv: u along x, v from belly to spine (mirrored)"""
    S=np.array(sorted(S),float);e=(1-np.cos(np.linspace(0,pi,nx+1)))/2;xs=S[0,0]+(S[-1,0]-S[0,0])*(e*.55+np.linspace(0,1,nx+1)*.45)
    V=[];P=[[crv(S[:,0],S[:,k],x) for k in range(1,5)] for x in xs]
    for x,(w,a,b,n) in zip(xs,P):
        for i in range(ns):
            f=2*pi*i/ns;s,c=math.sin(f),math.cos(f);V.append((x,w*math.copysign(abs(s)**(2/n),s),(a+b)/2-(b-a)/2*math.copysign(abs(c)**(2/n),c)))
    F=[];U=[];L=S[-1,0]-S[0,0]
    vv=lambda i:uv[1]+(uv[3]-uv[1])*(1-abs(1-2*i/ns));uu=lambda j:uv[0]+(uv[2]-uv[0])*(xs[j]-S[0,0])/L
    for j in range(nx):
        for i in range(ns):
            k=(i+1)%ns;F.append([j*ns+i,j*ns+k,(j+1)*ns+k,(j+1)*ns+i]);U.append([(uu(j),vv(i)),(uu(j),vv(i+1)),(uu(j+1),vv(i+1)),(uu(j+1),vv(i))])
    F+=[list(range(ns))[::-1],[nx*ns+i for i in range(ns)]];U+=[[(uv[0],vv(i)) for i in range(ns)][::-1],[(uv[2],vv(i)) for i in range(ns)]]
    mb.add(V,F,mat,col,U,M)
def sheet(mb,out,mat,th=.03,M=None,uvr=(0,0,1,1),col='#ffffff',bend=None,sub=10):
    """stamped tin sheet: out=(tfun) rows: list of (left,right) edge points along length; bend(p)->3d"""
    n=len(out);V=[];F=[];U=[];w=sub
    for k,(a,b) in enumerate(out):
        for j in range(w+1):
            q=j/w;V.append((a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q))
    X=[p[0] for p in V];Y=[p[1] for p in V];x0,x1,y0,y1=min(X),max(X),min(Y),max(Y)
    uvp=[(uvr[0]+(uvr[2]-uvr[0])*(x-x0)/(x1-x0),uvr[1]+(uvr[3]-uvr[1])*(y-y0)/(y1-y0)) for x,y in V]
    b=bend or (lambda x,y,z:(x,y,z));N=len(V);W=[b(x,y,th/2) for x,y in V]+[b(x,y,-th/2) for x,y in V]
    for k in range(n-1):
        for j in range(w):
            q=[k*(w+1)+j,k*(w+1)+j+1,(k+1)*(w+1)+j+1,(k+1)*(w+1)+j];F.append(q);U.append([uvp[i] for i in q]);F.append([N+i for i in q[::-1]]);U.append([uvp[i] for i in q[::-1]])
    edge=[k*(w+1) for k in range(n)]+[(n-1)*(w+1)+j for j in range(1,w+1)]+[k*(w+1)+w for k in range(n-2,-1,-1)]+[j for j in range(w-1,0,-1)]
    for i in range(len(edge)):
        p,q=edge[i],edge[(i+1)%len(edge)];F.append([q,p,N+p,N+q]);U.append([uvp[q],uvp[p],uvp[p],uvp[q]])
    mb.add(W,F,mat,col,U,M)
def mat(name,img=None,nrm=None,rough=.5,metal=0,coat=0,vcol=True,emit=None,nstr=1,alpha=1,exts='REPEAT'):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes.get('Principled BSDF');L=nt.links.new
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.06
    vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='Col';src=vc.outputs[0]
    if img:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(img,check_existing=True)
        if vcol:
            x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L(t.outputs[0],x.inputs[6]);L(vc.outputs[0],x.inputs[7]);src=x.outputs[2]
        else: src=t.outputs[0]
    L(src,b.inputs['Base Color'])
    if nrm:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(nrm,check_existing=True);t.image.colorspace_settings.name='Non-Color';n=nt.nodes.new('ShaderNodeNormalMap');n.inputs[0].default_value=nstr;L(t.outputs[0],n.inputs[1]);L(n.outputs[0],b.inputs['Normal'])
    if emit: L(src,b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emit
    if alpha<1: b.inputs['Transmission Weight'].default_value=1-alpha
    return m
