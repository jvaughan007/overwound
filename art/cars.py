import sys;from blib import *
from carsheets import R as SR
import random
A=(1024,1024)
r_=lambda k:rect(SR,k,A)
BR='#d9a441';ST='#c9ced4';RB='#17161a';RD='#c9321f'
def surfy(S,x,z):
    S=np.array(sorted(S),float);w,a,b,n=[crv(S[:,0],S[:,k],x) for k in range(1,5)];q=abs((z-(a+b)/2)/((b-a)/2));return w*max(0,1-min(q,1)**n)**(1/n)
def wheel(r,w,key='hub'):
    m=MB();t=r*.34 # tyre
    prof=[(r-t,-w/2+.02),(r-t*.35,-w/2),(r-.03,-w/2+.04)]
    for i in range(5): z=-w/2+.06+i*(w-.12)/4;prof+=[(r,z-.012),(r,z+.012),(r-.022,z+.018),(r-.022,z+(w-.12)/4-.018)] if i<4 else [(r,z-.012),(r,z+.012)]
    prof+=[(r-.03,w/2-.04),(r-t*.35,w/2),(r-t,w/2-.02)]
    lathe(m,prof,36,'plain',RB)
    for s in(1,-1):
        M=T(rx=0 if s>0 else pi);u=r_(key);uc,vc=(u[0]+u[2])/2,(u[1]+u[3])/2;du=(u[2]-u[0])/2*.94;dv=(u[3]-u[1])/2*.94
        P=[(r-t+.01,w/2-.02),(r-t-.02,w/2+.012),(r*.5,w/2-.03),(r*.24,w/2-.005),(r*.2,w/2+.035),(0.0001,w/2+.05)];n=32;V=[];F=[];U=[]
        for q,z in P: V+=[(q*math.cos(2*pi*i/n),q*math.sin(2*pi*i/n),z) for i in range(n)]
        for j in range(len(P)-1):
            for i in range(n):
                k=(i+1)%n;F.append([j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i]);uvf=lambda j,i:(uc+du*P[j][0]/(r-t)*math.cos(2*pi*i/n),vc+dv*P[j][0]/(r-t)*math.sin(2*pi*i/n));U.append([uvf(j,i),uvf(j,i+1),uvf(j+1,i+1),uvf(j+1,i)])
        m.add(V,F,'litho','#ffffff',U,M)
    X=MB();X.join(m,T(rx=pi/2));return X
def key():
    """axis +x outwards"""
    m=MB();tube(m,[(-.12,0,0),(.42,0,0)],.05,14,'metal',BR);tube(m,[(.0,0,0),(.05,0,0)],.085,18,'metal',BR);tube(m,[(.33,0,0),(.38,0,0)],.075,18,'metal',BR)
    for s in(1,-1):
        P=[(.56+.20*math.cos(a)*1.0,s*(.235+.205*math.sin(a)),0) for a in np.linspace(0,2*pi,30,endpoint=False)]
        tube(m,P,.055,10,'metal',BR,closed=True)
    ball(m,.085,'metal',BR,T(.45,0,0),16,10);return m
def eye(m,x,y,z,r,yaw,pup='#1a1420',iris='#e2a02e',lid=None,pitch=0):
    M=T(x,y,z,rz=yaw)@T(ry=-pitch)
    lathe(m,[(r*1.18,-.02),(r*1.22,.03),(r*1.05,.06)],24,'metal',BR,M@T(ry=pi/2))
    ball(m,r,'gloss','#fff8e6',M@T(.0,0,0,s=(.62,1,1)),24,14)
    N=14
    for rr,off,col in((.62,.03,iris),(.42,.045,pup)):
        lathe(m,[(r*rr*math.sin(pi/2*i/6)+1e-6,0) if 0 else (r*rr*math.cos(pi/2*i/6)+1e-6,r*.12*math.sin(pi/2*i/6)) for i in range(7)],24,'gloss',col,M@T(r*(.62*math.sqrt(1-rr*rr))-.004+off*r*.6,0,0,ry=pi/2))
    ball(m,r*.15,'gloss','#ffffff',M@T(r*.66,-r*.18,r*.24),10,8)
    if lid: 
        lathe(m,[(r*1.12*math.cos(a),r*1.12*math.sin(a)) for a in np.linspace(.0,pi/2-.01,8)],24,'gloss',lid,M@T(-.0,0,0,ry=-.55)@T(s=(.72,1.02,1.0)),a0=0,a1=2*pi)
def chassis(m,x0,x1,w,z,col='#ffffff',wb=(.78,-.78),tw=.62,r=.34):
    """rivetted skirt, axles, spring barrel & gears, bumpers"""
    n=26;P=[]
    for i in range(n*2):
        a=2*pi*i/(2*n);c,s=math.cos(a),math.sin(a);P.append(((x0+x1)/2+(x1-x0)/2*math.copysign(abs(c)**.55,c),w*math.copysign(abs(s)**.55,s)))
    N=len(P);u=r_('strip');V=[(x,y,z-.075) for x,y in P]+[(x,y,z+.075) for x,y in P];d=np.r_[0,np.cumsum([math.dist(P[i],P[(i+1)%N]) for i in range(N)])];d/=d[-1];tri=lambda t:1-abs(1-2*t)
    F=[[i,(i+1)%N,N+(i+1)%N,N+i] for i in range(N)];U=[[(u[0]+(u[2]-u[0])*tri(d[i]),u[1]),(u[0]+(u[2]-u[0])*tri(d[i+1]),u[1]),(u[0]+(u[2]-u[0])*tri(d[i+1]),u[3]),(u[0]+(u[2]-u[0])*tri(d[i]),u[3])] for i in range(N)]
    m.add(V,F,'litho',col,U)
    m.add(V,[list(range(N))[::-1],[N+i for i in range(N)]],'plain','#2a2627',None,None,False)
    for q in(-.075,.075): tube(m,[(x,y,z+q) for x,y in P],.02,6,'metal',BR,closed=True)
    for x in wb: tube(m,[(x,-tw-.14,r),(x,tw+.14,r)],.045,10,'metal',ST)
    # visible works at the back
    lathe(m,[(.001,-.2),(.24,-.2),(.26,-.18),(.26,.18),(.24,.2),(.001,.2)],28,'metal',BR,T(-.2,0,.24,rx=pi/2))
    gear(m,.24,22,.05,'metal',ST,T(-.34,.30,.27,rx=pi/2));gear(m,.13,13,.05,'metal',BR,T(-.67,.30,.30,rx=pi/2));gear(m,.19,18,.05,'metal',BR,T(.12,-.30,.24,rx=pi/2))
    # bumpers
    for x,s in((x1+.13,1),(x0-.13,-1)):
        tube(m,[(x-s*.22,-w*.8,z-.02),(x-s*.05,-w*.72,z-.03),(x,-w*.4,z-.03),(x+s*.02,0,z-.03),(x,w*.4,z-.03),(x-s*.05,w*.72,z-.03),(x-s*.22,w*.8,z-.02)],.04,10,'metal',ST)
def seam(m,S,z=None,col=BR):
    """crimped tabs along spine"""
    Sx=np.array(sorted(S),float)
    for x in np.linspace(Sx[0,0]+.25,Sx[-1,0]-.3,9):
        zt=crv(Sx[:,0],Sx[:,3],x);dz=(crv(Sx[:,0],Sx[:,3],x+.02)-crv(Sx[:,0],Sx[:,3],x-.02))/.04
        box(m,.10,.045,.014,'metal',ST,T(x,0,zt-.003,ry=-math.atan(dz)),bev=.005,seg=1)
def plate(m,S,x,z,r):
    u=r_('badge');n=28
    for s in(1,-1):
        V=[];F=[];U=[]
        rings=[(0,.03),(.5,.03),(.85,.024),(.97,.012),(1.0,-.03)]
        for q,h in rings:
            for i in range(n):
                a=2*pi*i/n;px,pz=x+r*q*math.cos(a),z+r*q*math.sin(a);V.append((px,s*(surfy(S,px,pz)+h),pz))
        f=lambda j,i:(.5*(u[0]+u[2])+.5*(u[2]-u[0])*min(rings[j][0],.98)*math.cos(2*pi*i/n)*(-s),.5*(u[1]+u[3])+.5*(u[3]-u[1])*min(rings[j][0],.98)*math.sin(2*pi*i/n))
        for j in range(len(rings)-1):
            for i in range(n):
                k=(i+1)%n;q=[j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i];w=[f(j,i),f(j,i+1),f(j+1,i+1),f(j+1,i)]
                if j==0: q=[q[0],q[2],q[3]];w=[w[0],w[2],w[3]]
                if s<0: q=q[::-1];w=w[::-1]
                F.append(q);U.append(w)
        m.add(V,F,'litho','#ffffff',U)
def leafrows(L,W,n=16,tip=1.0,base=.25,pw=.8):
    out=[]
    for i in range(n):
        t=i/(n-1);w=W*((base+(1-base)*math.sin(min(1,t*1.6)*pi/2))*(1-max(0,(t-.55)/.45)**2.2*tip)+.004);out.append(((t*L,-w),(t*L,w)))
    return out
def build(name,mats):
    """returns root empty with named children. forward +x"""
    root=bpy.data.objects.new(name,None);bpy.context.scene.collection.objects.link(root)
    mats=dict(mats);mats['litho']=mats['litho_'+name];b=MB();parts=[]
    def part(n,m,loc=(0,0,0),rot=None,sharp=40): parts.append(m.obj(name+'_'+n,mats,sharp,root,loc,rot))
    wr=.34
    if name=='hare':
        S=[(-1.32,.05,.62,.80,2),(-1.22,.34,.42,1.02,2.2),(-.9,.62,.32,1.28,2.3),(-.45,.72,.30,1.38,2.4),(.05,.68,.30,1.22,2.4),(.45,.56,.32,1.10,2.3),(.72,.52,.38,1.24,2.2),(.98,.49,.44,1.26,2.1),(1.22,.36,.50,1.08,2.1),(1.42,.19,.60,.92,2),(1.5,.04,.70,.82,2)]
        loft(b,S,'litho',72,52,uv=(0,.5,1,1));chassis(b,-1.18,1.1,.62,.36);seam(b,S);plate(b,S,-.32,.86,.30)
        for s in(1,-1): # haunch bulge
            u=r_('misc');lathe(b,[(.40*math.cos(a),.13*math.sin(a)) for a in np.linspace(0,pi/2-.02,8)],28,'litho','#f0c88a',T(-.86,s*.56,.72,rx=-s*pi/2,s=(1.05,1.15,1.0)),uvr=(u[0]+.02,u[1]+.02,u[2]-.02,u[3]-.02))
            eye(b,1.02,s*.415,1.0,.155,s*1.12,iris='#8a4a1c',lid='#e7bd82')
            for k in range(3): tube(b,[(1.38,s*.14,.74),(1.42,s*.42,.76+.05*(k-1)),(1.30,s*.72,.72+.13*(k-1))],.008,5,'metal',ST)
            box(b,.30,.16,.10,'gloss','#fbeed3',T(1.02,s*.36,.40),bev=.05,seg=3)
        ball(b,.075,'gloss','#d8412f',T(1.50,0,.84,s=(.8,1.15,.85)));box(b,.03,.11,.13,'gloss','#fffdf4',T(1.44,0,.545),bev=.012)
        # cottontail
        rn=random.Random(1);ball(b,.2,'soft','#fff6e2',T(-1.40,0,.62))
        for i in range(70):
            a,z=rn.random()*2*pi,rn.uniform(-1,1);q=math.sqrt(1-z*z);d=Vector((q*math.cos(a),q*math.sin(a),z));ball(b,rn.uniform(.05,.085),'soft','#fff6e2',T(*(Vector((-1.40,0,.62))+d*.17)),8,6)
        for s in(1,-1):
            m=MB();u=r_('earA');v=r_('earB');rows=leafrows(1.12,.17,18)
            bn=lambda x,y,z:(x,y,.20*math.sin(x*1.5)+abs(y)**2*3.6*(1-.3*x)+z)
            bi=lambda x,y,z:(x*.93+.05,y*.62,.20*math.sin(x*1.5)+abs(y*.62)**2*3.6+.026+z)
            sheet(m,rows,'litho',.026,uvr=u,bend=bn);sheet(m,rows,'litho',.01,uvr=v,bend=bi);ball(m,.075,'metal',BR,T(0,0,0))
            part('flapL' if s>0 else 'flapR',m,(.70,s*.2,1.20),(T(rz=pi-s*.16)@T(ry=-.50)@T(rx=s*.5)).to_quaternion())
        part('key',key(),(-1.10,0,1.06),T(rz=pi).to_quaternion()@T(ry=-.42).to_quaternion())
    if name=='beetle':
        S=[(-1.38,.12,.40,.58,2.2),(-1.2,.52,.30,.72,2.6),(-.6,.74,.26,.84,2.8),(.1,.76,.26,.86,2.8),(.6,.68,.28,.90,2.6),(.95,.52,.32,.92,2.4),(1.24,.36,.38,.82,2.3),(1.42,.10,.48,.66,2)]
        loft(b,S,'litho',60,48);chassis(b,-1.2,1.05,.66,.33)
        # pronotum
        u=r_('misc');n=26;V=[];F=[];U=[];nx=14
        for j in range(nx+1):
            t=j/nx;x=.22+.78*t;w=.80-.36*t**1.8;h=.62*(1-t**2.4*.62)
            for i in range(n+1): a=pi*i/n;V.append((x+.04*math.sin(a),w*math.cos(a)*1.0,.62+h*max(0,math.sin(a))**.8))
        for j in range(nx):
            for i in range(n):
                q=[j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1];F.append(q);U.append([(u[0]+(u[2]-u[0])*(a/n),u[1]+(u[3]-u[1])*(c/nx)) for a,c in((i,j),(i,j+1),(i+1,j+1),(i+1,j))])
        b.add(V,F,'litho','#ffffff',[[(u[0]+u[2]-p[0],p[1]) for p in q] for q in U])
        for j,rr in((0,.028),(nx,.024)): tube(b,V[j*(n+1):(j+1)*(n+1)],rr,8,'metal',BR)
        # horn
        tube(b,[(1.28,0,.82),(1.52,0,.98),(1.68,0,1.24),(1.66,0,1.52)],[.11,.085,.065,.03],14,'metal',BR)
        for s in(1,-1):
            tube(b,[(1.62,0,1.18),(1.74,s*.13,1.36),(1.76,s*.24,1.5)],[.045,.035,.018],10,'metal',BR)
            eye(b,1.16,s*.33,.80,.15,s*.75,iris='#c23a28',lid='#1f8a5f')
            for k,(x,sx) in enumerate(((.42,.16),(-.02,0),(-.46,-.16))):
                pass
            tube(b,[(1.34,s*.16,.62),(1.52,s*.34,.66),(1.60,s*.40,.80)],[.03,.024,.034],8,'metal',ST)
            # elytron: quarter dome hinged at front-centre
            m=MB();u=r_('part');nx=26;ny=16;V=[];U=[];F=[]
            for j in range(nx+1):
                t=j/nx;x=-1.68*t;pr=math.sqrt(max(0,1-max(0,(t-.30)/.70)**2.3));w=.86*pr*(1-.05*(1-t));h=.70*pr**.75
                for i in range(ny+1): a=pi/2*i/ny;V.append((x,s*w*math.sin(a)**.92 if a>0 else 0,h*math.cos(a)**.75 if i<ny else 0))
            for j in range(nx):
                for i in range(ny):
                    q=[j*(ny+1)+i,(j+1)*(ny+1)+i,(j+1)*(ny+1)+i+1,j*(ny+1)+i+1];w=[(u[2]-(u[2]-u[0])*(c/nx),u[3]-(u[3]-u[1])*(a/ny)) for a,c in((i,j),(i,j+1),(i+1,j+1),(i+1,j))]
                    if s>0: q=q[::-1];w=w[::-1]
                    F.append(q[::-1]);U.append(w[::-1])
            m.add(V,F,'litho','#ffffff',U);off=[(p[0]*.985,p[1]*.96,p[2]*.95) for p in V];m.add(off,[f[::-1] for f in F],'metal','#a8772a')
            tube(m,[V[j*(ny+1)+ny] for j in range(nx+1)],.026,8,'metal',BR);tube(m,[V[j*(ny+1)] for j in range(nx+1)],.016,6,'metal',BR)
            part('flapL' if s>0 else 'flapR',m,(.24,s*.012,.62))
            m=MB();rows=leafrows(1.35,.30,16,base=.2);sheet(m,rows,'litho',.012,uvr=r_('earA'),bend=lambda x,y,z:(-x,y+s*x*.12,.05*math.sin(x*3)+z));part('wingL' if s>0 else 'wingR',m,(.10,s*.12,1.0))
        part('key',key(),(-1.22,0,.80),T(rz=pi).to_quaternion()@T(ry=-.36).to_quaternion())
    if name=='whale':
        S=[(-1.62,.05,.98,1.12,2),(-1.45,.15,.86,1.12,2),(-1.1,.33,.56,1.14,2.1),(-.6,.60,.36,1.24,2.3),(0,.80,.28,1.42,2.5),(.55,.85,.28,1.50,2.6),(1.0,.76,.32,1.42,2.6),(1.32,.52,.42,1.20,2.4),(1.48,.22,.58,.98,2.2),(1.53,.04,.70,.84,2)]
        loft(b,S,'litho',72,56);chassis(b,-1.05,1.12,.66,.34);seam(b,S);plate(b,S,.10,.98,.30)
        for s in(1,-1):
            eye(b,1.03,s*.70,1.02,.145,s*1.25,iris='#2a66a6',lid='#2a66a6')
            m=MB();rows=leafrows(.72,.19,14,base=.45);sheet(m,rows,'litho',.03,uvr=r_('earB'),bend=lambda x,y,z:(-y*1.0-x*.35,s*x,-.28*x*x+z) if s>0 else (y-x*.35,-x,-.28*x*x+z));ball(m,.07,'metal',BR)
            part('flapL' if s>0 else 'flapR',m,(.50,s*.78,.72))
        m=MB() # flukes
        for s in(1,-1): sheet(m,leafrows(.80,.20,16,base=.35),'litho',.035,uvr=r_('earA'),bend=lambda x,y,z,s=s:(-(x*.62-.0)+y*s*.5-.02,s*(x*.86)+y*.75*1.0,.16*x*x+z) if s>0 else (-(x*.62)-y*.5-.02,-(x*.86)+y*.75,.16*x*x+z))
        ball(m,.10,'metal',BR);part('tail',m,(-1.60,0,1.06),T(ry=.35).to_quaternion())
        # cap: white crown, navy band, brim, pompom
        M=T(.86,0,1.43,ry=.20);u=r_('face');lathe(b,[(.40,-.05),(.41,.12)],32,'litho','#ffffff',M,uvr=u);lathe(b,[(.41,.12),(.52,.20),(.53,.25),(.47,.30),(.22,.33),(.001,.335)],32,'gloss','#fbf5e4',M)
        lathe(b,[(.40,-.05),(.60,-.09),(.61,-.075),(.40,-.02)],24,'gloss','#14182a',M,a0=-1.05,a1=1.05)
        u=r_('misc');disc(b,.13,0,24,'litho','#ffffff',M@T(.425,0,.04,ry=pi/2)@T(rz=pi/2),uvr=u);tube(b,[(.41*math.cos(a),.41*math.sin(a),-.03) for a in np.linspace(-1.1,1.1,16)],.014,6,'metal',BR,M)
        # spout
        lathe(b,[(.10,-.06),(.10,.04),(.06,.07),(.05,.24),(.085,.30),(.07,.31),(.03,.25)],20,'metal',BR,T(.12,0,1.43))
        part('key',key(),(-1.02,0,1.10),T(rz=pi).to_quaternion()@T(ry=-.62).to_quaternion())
    if name=='rooster':
        S=[(-1.22,.05,.72,.90,2),(-1.05,.30,.52,1.08,2.2),(-.7,.56,.36,1.20,2.4),(-.2,.72,.28,1.22,2.5),(.35,.74,.28,1.30,2.5),(.78,.60,.34,1.50,2.3),(1.04,.42,.52,1.80,2.2),(1.24,.31,.98,1.94,2.1),(1.42,.22,1.24,1.86,2),(1.52,.05,1.46,1.62,2)]
        loft(b,S,'litho',76,54);chassis(b,-1.05,1.08,.66,.34);plate(b,S,.10,.84,.27)
        for x,z,h in((.98,1.72,.20),(1.10,1.84,.27),(1.23,1.88,.27),(1.35,1.82,.20)): lathe(b,[(.10*math.cos(a)+1e-5,h*math.sin(a)) for a in np.linspace(-.5,pi/2,9)],16,'gloss',RD,T(x,0,z+.05,s=(1,.62,1)))
        lathe(b,[(.115,0),(.09,.10),(.04,.22),(.001,.29)],14,'metal','#e8a92e',T(1.46,0,1.55,ry=pi/2+.22,s=(1,.8,1)))
        for s in(1,-1):
            eye(b,1.27,s*.275,1.60,.115,s*1.22,iris='#e2a02e',lid='#c9321f');ball(b,.10,'gloss',RD,T(1.40,s*.08,1.28,s=(.6,.6,1.35)))
            m=MB();cols=['earA','earB','earA','earB']
            for i in range(4):
                a=.55+i*.30;L=1.28-.12*i;rows=leafrows(L,.155,16,base=.35)
                sheet(m,rows,'litho',.02,uvr=r_(cols[i]),bend=lambda x,y,z,a=a,i=i:(lambda X,Z:(-X*math.cos(a)+Z*math.sin(a),s*(.05+.05*i+.30*x*x*.5)+z,X*math.sin(a)+Z*math.cos(a)))(x,y-.30*x*x))
            part('flapL' if s>0 else 'flapR',m,(-.92,s*.10,.98))
        for s in(1,-1): tube(b,[(-.95,s*.05,1.02),(-.95,s*.24,1.02)],.06,10,'metal',BR)
        part('key',key(),(-1.10,0,.92),T(rz=pi).to_quaternion()@T(ry=-.18).to_quaternion())
    part('body',b)
    tw=dict(hare=.66,beetle=.72,whale=.72,rooster=.70)[name]
    for n,x,y in(('wFL',.76,1),('wFR',.76,-1),('wRL',-.74,1),('wRR',-.74,-1)): part(n,wheel(wr if x>0 else wr*1.12,.24 if x>0 else .32),(x,y*(tw+.10),wr if x>0 else wr*1.12))
    return root,parts
def carmats():
    X='../tex/'
    M=dict(metal=mat('metal',rough=.24,metal=1),plain=mat('plain',rough=.6),gloss=mat('gloss',rough=.22,coat=.6),soft=mat('soft',rough=1))
    for n in('hare','beetle','whale','rooster'): M['litho_'+n]=mat('litho_'+n,X+f'car_{n}.png',rough=.38,coat=1,vcol=True)
    return M
NAMES=['hare','beetle','whale','rooster']
if __name__=='__main__':
    reset();M=carmats();sc=bpy.context.scene
    tot=0
    for i,n in enumerate(NAMES):
        root,parts=build(n,M);root.location=((i%2)*3.9-1.9,(-(i//2)*2.6+1.4),0);root.rotation_euler=(0,0,[-.9,-.55,2.4,-.85][i] if len(sys.argv)<2 else float(sys.argv[1]));t=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in parts);print(n,t)
    m=MB();box(m,60,60,.1,'plain','#b98a55',T(0,0,-.1));m.obj('floor',M)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.42,.6,1);w.node_tree.nodes['Background'].inputs[1].default_value=.35
    for loc,e,s,c in(((-6,-6,9),1400,3,(1,.82,.6)),((8,4,7),700,4,(.6,.75,1))):
        l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=s;l.color=c;o=bpy.data.objects.new('l',l);o.location=loc;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
    cd=bpy.data.cameras.new('c');cd.lens=46;co=bpy.data.objects.new('c',cd);co.location=(0,-9.5,5.2);co.rotation_euler=(Vector((0,0,.55))-co.location).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(co);sc.camera=co
    sc.render.engine='CYCLES';sc.cycles.samples=16 if len(sys.argv)>1 else 40;sc.cycles.use_denoising=True;sc.render.resolution_x=1100;sc.render.resolution_y=750;sc.view_settings.view_transform='AgX';sc.render.filepath='../out/cars.png';bpy.ops.render.render(write_still=True)
