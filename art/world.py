import sys,json,random;from blib import *
import track
PR=json.load(open('../tex/print.json'))['rects'];p_=lambda k:rect(PR,k)
TR=track.build();N=TR['N'];TP=TR['p'];TT=TR['t'];TL=TR['left'];SF=TR['surf'];RZ=.16
BR='#d9a441';ST='#c3c8ce';DK='#3a3d44';RD='#c9321f';CR='#f3e2bd';TE='#1b6a6c';MU='#e2a02e'
rn=random.Random(11)
G={k:MB() for k in('desk','decal','road','props','room','glass','glow','mirror')}
P=G['props'];RM=G['room']
def clear(x,y,r,tag=''):
    d=np.hypot(TP[:,0]-x,TP[:,1]-y)-TP[:,3]-.9-r;i=d.argmin()
    if d[i]<0: print('CLASH %s (%.0f,%.0f) r%.0f by %.1f at %d'%(tag,x,y,r,-d[i],i))
# ================= props (all at origin, base z=0) =================
def book(m,w,d,h,col,M,label=None,cov=None):
    """spine along +x side... spine at -y, width w (x), depth d (y)"""
    c=.35 if h<6 else .45;ov=.5
    box(m,w-2*ov,d-ov-.5,h-2*c,'pages','#ffffff',M@T(0,-.1+.0,c),bev=.05,uvscale=8,seg=1)
    for z in(0,h-c): box(m,w,d,c,'cloth',col,M@T(0,0,z),bev=.13,uvscale=9,faces={'top':p_(cov),'mat':'print'} if cov and z else None)
    n=10;V=[];U=[];F=[]  # rounded spine
    for i in range(n+1):
        a=-pi/2+pi*i/n
        for s in(-1,1): V.append((s*w/2,-d/2-.55*math.cos(a)+.1,h/2+h/2*math.sin(a)))
        u=p_(label) if label else (0,0,w/9,h/9);U.append([(u[0],u[1]+(u[3]-u[1])*i/n),(u[2],u[1]+(u[3]-u[1])*i/n)])
    for i in range(n): F.append([2*i,2*i+1,2*i+3,2*i+2])
    m.add(V,F,'print' if label else 'cloth','#ffffff' if label else col,[[U[i][0],U[i][1],U[i+1][1],U[i+1][0]] for i in range(n)],M)
    for x in (-.32,.32): tube(m,[(w*x+0*1,-d/2-.58*math.cos(a)+.1,h/2+h/2*math.sin(a)) for a in np.linspace(-pi/2,pi/2,9)],.12,5,'cloth',col,M)
def spool(m,r,h,col,M,wood='#e8c795'):
    f=h*.13;lathe(m,[(r*.25,0),(r*.96,0),(r,f*.3),(r,f*.7),(r*.66,f*1.25),(r*.62,f*1.3)],32,'birch',wood,M,uvs=(3,.3))
    turns=max(8,int(h/.42));pr=[]
    for i in range(turns):
        z0=f*1.3+(h-2.6*f)*i/turns;dz=(h-2.6*f)/turns;b=r*(.80+.05*math.sin(i*.55));pr+=[(b,z0),(b+dz*.34,z0+dz*.5)]
    pr.append((r*.8,h-f*1.3));lathe(m,pr,32,'plain',col,M)
    lathe(m,[(r*.62,h-f*1.3),(r*.66,h-f*1.25),(r,h-f*.7),(r,h-f*.3),(r*.96,h),(r*.25,h),(r*.22,h-.6)],32,'birch',wood,M,uvs=(3,.3))
def pencil(m,L,r,col,M,sharp=True):
    """along +x from 0"""
    M=M@T(ry=pi/2);lathe(m,[(r,.0+L*.09),(r,L-r*4.2)],6,'gloss',col,M,smooth=False)
    pr=[(r,L-r*4.2),(r*.96,L-r*4.1),(r*.34,L-r*1.2)];lathe(m,pr,24,'birch','#f2d7a6',M,uvs=(2,.6));lathe(m,[(r*.34,L-r*1.2),(.02,L)],12,'plain','#23222a',M)
    lathe(m,[(r*1.04,L*.05),(r*1.08,L*.055),(r*1.02,L*.062),(r*1.08,L*.07),(r*1.02,L*.077),(r*1.08,L*.085),(r*1.04,L*.092)],24,'metal',BR,M);lathe(m,[(.001,0),(r*.8,0),(r,r*.25),(r,L*.05)],20,'plain','#e58a86',M)
def brush(m,L,r,col,M,wet='#c9321f'):
    M=M@T(ry=pi/2);lathe(m,[(.001,0),(r*.4,.1),(r*.55,L*.15),(r,L*.5),(r*.7,L*.72)],16,'gloss',col,M);lathe(m,[(r*.75,L*.71),(r*.8,L*.72),(r*.9,L*.86)],16,'metal',ST,M)
    lathe(m,[(r*.85,L*.86),(r*1.1,L*.90),(r*.8,L*.96),(.01,L)],16,'soft',wet,M)
def pot(m,r,h,lab,col,M,lid=True):
    lathe(m,[(.001,0),(r*.92,0),(r,.15),(r,h*.18)],36,'gloss','#efe9dc',M);lathe(m,[(r*1.005,h*.16),(r*1.005,h*.74)],36,'print','#ffffff',M,uvr=(lambda u:(u[0]-(u[2]-u[0])*0,u[1],u[2],u[3]))(p_(lab)))
    lathe(m,[(r,h*.74),(r,h*.80),(r*.86,h*.86),(r*.86,h*.90)],36,'gloss','#efe9dc',M)
    if lid:
        pr=[(r*.93,h*.88)]+[(r*.95,h*.89),(r*.95,h*1.06),(r*.88,h*1.10),(r*.80,h*1.09),(.001,h*1.09)];lathe(m,pr,40,'gloss',col,M)
        for i in range(30): a=i*2*pi/30;box(m,.10,.12,h*.13,'gloss',col,M@T(r*.955*math.cos(a),r*.955*math.sin(a),h*.905,rz=a),bev=.03,seg=1)
    else:
        lathe(m,[(r*.86,h*.90),(r*.80,h*.91),(r*.78,h*.82),(.001,h*.815)],36,'gloss',col,M)
        for i in range(5): a=rn.random()*6;q=[(r*(.84+.04*0),h*.90),(r*.95,h*.86),(r*1.01,h*.76),(r*1.03,h*rn.uniform(.35,.6))];tube(m,[(b*math.cos(a),b*math.sin(a),z) for b,z in q],[.09,.13,.14,.19],8,'gloss',col,M)
def cup(m,M,col='#f4ead6',ac=TE):
    lathe(m,[(3,0),(3.3,.05),(3.2,.35),(5.5,.7),(8.6,1.5),(9.0,1.7),(8.8,1.8),(5.4,1.05),(3.6,.8),(.001,.8)],56,'gloss',col,M);lathe(m,[(8.0,1.44),(8.62,1.66)],56,'gloss',ac,M@T(0,0,.045))
    C=M@T(0,0,.85);lathe(m,[(2.0,0),(2.3,.05),(2.2,.5),(3.6,1.3),(4.8,3.2),(5.2,5.6),(5.35,6.6),(5.25,6.7),(5.1,6.6),(4.9,5.6)],56,'gloss',col,C)
    for z,r in((5.35,5.18),(5.9,5.27)): lathe(m,[(r,z),(r+.03,z+.28)],56,'gloss',ac if z<5.6 else MU,C)
    for i in range(10):
        a=i*2*pi/10;q=C@T(4.62*math.cos(a),4.62*math.sin(a),3.4,rz=a)@T(ry=pi/2-.42);
        for k in range(6): b=k*pi/3;ball(m,.34,'gloss',RD,q@T(.42*math.cos(b),.42*math.sin(b),0,s=(1,1,.3)),8,5)
        ball(m,.24,'gloss',MU,q@T(0,0,.06,s=(1,1,.4)),8,5)
    disc(m,4.95,5.75,48,'gloss','#8a3c12',C)
    tube(m,[(5.0,0,5.6),(6.4,0,6.0),(7.6,0,5.2),(7.6,0,3.8),(6.4,0,2.6),(4.6,0,2.4)],[.38,.40,.42,.42,.40,.36],14,'gloss',col,C@T(rz=.6))
def spoon(m,M):
    tube(m,[(0,0,.3),(4,0,.35),(8,0,.6),(9,0,.55)],[.38,.26,.24,.3],12,'metal',ST,M);lathe(m,[(1.35*math.cos(a),1.35*math.sin(a)*.4) for a in np.linspace(-pi/2+.02,0,8)]+[(1.25*math.cos(a),1.25*math.sin(a)*.4) for a in np.linspace(0,-pi/2+.02,8)],24,'metal',ST,M@T(10.4,0,.75,s=(1.3,.9,1)))
def screw(m,L,r,M,col=BR):
    pr=[(.001,0),(r*.3,r)];n=int(L/.35)
    for i in range(n): z=r+i*(L-r)/n;pr+=[(r*.78,z),(r,z+(L-r)/n*.5)]
    pr+=[(r*.8,L),(r*2.1,L+r*1.1),(r*2.0,L+r*1.35),(.001,L+r*1.6)];lathe(m,pr,16,'metal',col,M);box(m,r*3.6,r*.4,.05,'plain','#2b2118',M@T(0,0,L+r*1.5))
def nut(m,r,h,M,col=ST):
    V=[(r*math.cos(i*pi/3),r*math.sin(i*pi/3)) for i in range(6)];n=6;lathe(m,[(r*.5,0),(r*.9,0),(r,h*.15),(r,h*.85),(r*.9,h),(r*.5,h),(r*.5,0)],6,'metal',col,M,smooth=False)
def button(m,r,col,M):
    lathe(m,[(.001,0),(r*.8,0),(r,r*.12),(r,r*.24),(r*.88,r*.32),(r*.78,r*.22),(.001,r*.18)],32,'gloss',col,M)
    for a in range(4): disc(m,r*.11,r*.19,10,'plain','#20181a',M@T(r*.24*math.cos(a*pi/2+.78),r*.24*math.sin(a*pi/2+.78),0))
def block(m,s,i,M,j=None):
    f={k:p_('blk%d'%((i+q)%6)) for q,k in enumerate(('front','right','back','left','top'))};f['front']=p_('blk%d'%i);f['back']=p_('blk%d'%i);f['mat']='print';box(m,s,s,s,'print','#ffffff',M,bev=s*.05,faces=f)
def marble(m,r,c1,M): ball(m,r,'gloss',c1,M@T(0,0,r),24,16)
def bulb(M,col='#ffd08a'): ball(G['glow'],.62,'glow',col,M@T(0,0,-1.1,s=(1,1,1.35)),14,10)
def glue(m,M):
    lathe(m,[(.001,0),(3.2,0),(3.5,.3),(3.5,1.2)],36,'gloss','#f1ead8',M);lathe(m,[(3.52,1.1),(3.52,7.6)],36,'print','#ffffff',M,uvr=p_('glue'));lathe(m,[(3.5,7.5),(3.5,8.4),(2.6,9.8),(1.2,10.4),(1.2,11)],36,'gloss','#f1ead8',M);lathe(m,[(1.35,10.7),(1.4,11.6),(.5,14),(.3,14.2),(.001,14.2)],24,'gloss',RD,M)
def scissors(m,M):
    for s in(1,-1):
        Q=M@T(rz=s*.20);pts=[(0,-.55*s),(9,-.35*s),(12.5,0),(9,.35*s),(0,.55*s)] if s>0 else [(0,.55),(9,.35),(12.5,0),(9,-.35),(0,-.55)];pts=sorted(pts,key=lambda p:0)
        V=[(x,y,.3+(.28 if s>0 else 0)+z) for z in(0,.25) for x,y in pts];n=5
        ccw=sum(pts[i][0]*pts[(i+1)%n][1]-pts[(i+1)%n][0]*pts[i][1] for i in range(n))>0
        F=[list(range(n))[::-1],[n+i for i in range(n)]]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)];m.add(V,F if ccw else [f[::-1] for f in F],'metal',ST,None,Q,False)
        tube(m,[(0,0,.5),(-3,-s*.5,.5),(-5,-s*1.2,.5)],.42,12,'gloss',RD,Q);tube(m,[(-7.4+2.6*math.cos(a),-s*2.1+1.7*math.sin(a),.5) for a in np.linspace(0,2*pi,28,endpoint=False)],.48,12,'gloss',RD,Q,closed=True)
    lathe(m,[(.7,.2),(.7,1.0),(.5,1.15),(.001,1.15)],20,'metal',BR,M)
def matchbox(m,M):
    box(m,12,6.4,2.8,'print','#ffffff',M,bev=.06,faces={'top':p_('match'),'front':p_('match'),'back':p_('match'),'mat':'print'});box(m,11.6,5.9,2.3,'plain','#cbb58c',M@T(4.5,0,.25),bev=.05)
    for i in range(7): y=-2.3+i*.75;box(m,7,.32,.32,'birch','#f0d9ac',M@T(6.2+rn.random(),y,2.5),uvscale=6);ball(m,.34,'plain',RD,M@T(9.8+rn.random()*.3,y,2.7,s=(1.4,1,1)),10,8)
def card(m,k,M):
    u=p_(k);b=p_('cardb');V=[];
    n=6
    for i in range(n+1):
        x=-3+6*i/n
        for y in(-4.3,4.3): V.append((x,y,.12+.10*(x/3)**2))
    F=[];U=[]
    for i in range(n): F.append([2*i,2*i+2,2*i+3,2*i+1]);a,c=i/n,(i+1)/n;f=lambda t:u[0]+(u[2]-u[0])*t;U.append([(f(a),u[1]),(f(c),u[1]),(f(c),u[3]),(f(a),u[3])])
    m.add(V,F,'print','#ffffff',U,M)
def hourglass(m,M,h=16):
    for z in(0,h-1.1): lathe(m,[(.001,z),(4.0,z),(4.3,z+.3),(4.3,z+.8),(4.0,z+1.1),(.001,z+1.1)],40,'walnut','#ffffff',M,uvs=(3,1))
    for i in range(3): a=i*2*pi/3+.4;lathe(m,[(.32,1),(.5,3),(.3,5),(.45,h/2),(.3,h-5),(.5,h-3),(.32,h-1)],14,'metal',BR,M@T(3.5*math.cos(a),3.5*math.sin(a),0))
    lathe(G['glass'],[(2.6,1.2),(2.9,2.6),(2.4,5),(.5,h/2-.2),(.5,h/2+.2),(2.4,h-5),(2.9,h-2.6),(2.6,h-1.2)],32,'glass','#ffffff',M);lathe(m,[(.001,1.2),(2.5,1.2),(2.5,2.2),(.001,4.6)],24,'soft','#e6c27a',M);lathe(m,[(.45,h/2),(1.9,h/2+2.6),(.001,h/2+2.2)],24,'soft','#e6c27a',M)
def lantern(m,M):
    lathe(m,[(.001,0),(5,0),(5.3,.4),(5.2,1.2),(4.2,1.6),(4.4,3.2),(3.8,4.1),(2.4,4.6),(2.4,5.2)],44,'metal','#b7752e',M);lathe(m,[(3.3,5.2),(3.5,5.4),(3.3,5.8)],40,'metal',BR,M)
    lathe(G['glass'],[(3.0,5.4),(3.9,7.5),(4.1,9.5),(3.5,12),(2.7,14)],36,'glass','#ffe8c0',M)
    lathe(m,[(3.0,14),(3.4,14.2),(3.2,14.8),(2.2,16),(2.3,17),(1.5,17.6),(1.2,18.6),(.001,18.8)],40,'metal','#b7752e',M)
    for s in(1,-1): tube(m,[(s*4.2,0,2.4),(s*5.2,0,4),(s*5.2,0,13),(s*3.2,0,15)],.28,10,'metal','#b7752e',M)
    tube(m,[(5.2*math.cos(a),0,14+7.5*math.sin(a)) for a in np.linspace(0,pi,22)],.16,8,'metal',ST,M)
    lathe(G['glow'],[(.001,5.6),(.7,6.2),(.85,7.2),(.55,8.6),(.12,10.2),(.001,10.4)],20,'glow','#ffb347',M)
def lamp(m,x,y,hx,hy,hz):
    M=T(x,y,0);lathe(m,[(.001,0),(8.6,0),(9,.4),(8.8,1.4),(6,2.2),(2.2,2.8),(1.6,4),(1.6,5)],56,'gloss',TE,M);lathe(m,[(9.02,.35),(9.1,.6),(9.0,.85)],56,'metal',BR,M)
    e=(x-6,y+8,40);
    for d in(-.9,.9): tube(m,[(x+d,y,4.5),(e[0]+d,e[1],e[2])],.42,12,'metal',BR)
    ball(m,1.7,'metal',BR,T(x,y,5));ball(m,1.9,'metal',BR,T(*e));top=(hx-2,hy,hz+9)
    for d in(-.9,.9): tube(m,[(e[0],e[1]+d,e[2]),(top[0],top[1]+d,top[2])],.42,12,'metal',BR)
    spring(m,.7,18,18,.14,'metal',ST,T(x+2,y,8)@T(ry=-.13))
    d=Vector((.30,-.42,-1)).normalized();q=(-d).to_track_quat('Z','Y').to_matrix().to_4x4();H=Matrix.Translation((hx,hy,hz))@q
    lathe(m,[(9.4,-2),(9.6,-1.6),(8.9,1),(6.6,4.8),(3.4,7),(2.4,8),(2.4,10.5),(1.5,11.4),(.001,11.5)],56,'gloss',TE,H);lathe(m,[(3.2,6.6),(6.4,4.4),(8.7,.8),(9.4,-1.9)],56,'gloss','#fbf1d8',H);lathe(m,[(9.5,-2.05),(9.75,-1.8),(9.6,-1.5)],56,'metal',BR,H)
    ball(G['glow'],2.6,'glow','#ffe2ae',H@T(0,0,1.6),24,16);return Vector((hx,hy,hz)),d,H
def halfshell(m,M):
    """unpainted stamped tin toy half"""
    from cars import crv as c2
    S=[(-1.3,.05,.62,.80,2),(-.9,.6,.32,1.25,2.3),(0,.7,.3,1.3,2.4),(.7,.52,.38,1.24,2.2),(1.2,.36,.5,1.08,2.1),(1.5,.04,.7,.82,2)]
    loft(m,S,'metal',30,28,ST,M=M)
def jar(m,r,h,M,col='#b9d6d2'):
    lathe(m,[(.001,0),(r*.9,0),(r,.4),(r,h-.4),(r*1.04,h),(r*.94,h),(r*.92,h-.5),(r*.92,.8),(.001,.8)],40,'gloss',col,M);lathe(m,[(r*1.01,h*.3),(r*1.03,h*.34),(r*1.01,h*.38)],40,'gloss',TE,M);lathe(m,[(r*1.01,h*.62),(r*1.03,h*.66),(r*1.01,h*.70)],40,'gloss',RD,M)
def tins(m,r,h,M,lab='biscuit'):
    lathe(m,[(.001,0),(r,0),(r,.3)],56,'metal',ST,M);lathe(m,[(r,.3),(r,h*.82)],56,'print','#ffffff',M,uvr=p_(lab));lathe(m,[(r*1.02,h*.80),(r*1.025,h*.97),(r,h),(r*.9,h*1.0),(r*.86,h*.98),(.001,h*.98)],56,'gloss',RD,M);lathe(m,[(r*1.03,h*.79),(r*1.045,h*.81),(r*1.03,h*.83)],56,'metal',BR,M)
def shaving(m,M):
    V=[];n=90
    for i in range(n+1):
        t=i/n;a=t*2*pi*1.35;r=.5+.35*t
        for q,z in((0,.06),(.55,.34),(1.0,.52)): w=q*q*.16*math.sin(a*9);V.append(((r+1.5*q)*math.cos(a),(r+1.5*q)*math.sin(a),z+w+t*.10))
    for lo,c in((0,'#f0d3a0'),(1,'#c9321f')):
        F=[]
        for i in range(n): f=[3*i+lo,3*i+lo+1,3*i+lo+4,3*i+lo+3];F+=[f,f[::-1]]
        if lo: 
            V2=[tuple(Vector(p)*1.0) for p in V]
        m.add(V,F,'birch' if not lo else 'plain','#f0d3a0' if not lo else '#d9775f',[[(i%26/6,0),(i%26/6+.05,.0),(i%26/6+.05,.2),(i%26/6,.2)] for i in range(len(F))],M)
def clamp(m,M):
    box(m,3,3,20,'birch','#d9a869',M@T(-7,0,0),bev=.3,uvscale=9);box(m,3,3,20,'birch','#d9a869',M@T(7,0,0),bev=.3,uvscale=9)
    for z,s in((7,1),(14,-1)): tube(m,[(-13*s,0,z),(9*s,0,z)],.5,12,'metal',ST,M);lathe(m,[(.6,0),(1.3,.6),(1.5,3),(1.0,6),(.001,6.3)],20,'walnut','#ffffff',M@T(-10*s if 1 else 0,0,z,ry=-s*pi/2),uvs=(2,1))
# ================= road =================
def strip_uv2(i0,row): pass
def ribbon():
    m=G['road'];cum=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([TP,TP[:1]])[:,:2],axis=0).T))]
    # contiguous segments by surface
    segs=[];i=0
    st=next(i for i in range(N) if SF[i]!=SF[i-1]);cur=[st]
    for k in range(1,N+1):
        j=(st+k)%N
        if k==N or SF[j]!=SF[j-1]: segs.append((cur[0],k-(cur[0]-st)%N,SF[cur[0]]));cur=[j]
    lay=[]
    for a,n,s in segs:
        if s=='keys': continue
        idx=[(a+k)%N for k in range(n+1)]
        if s=='slat' and TP[idx[0]][0]>90: pass
        if TP[idx[-1]][2]-TP[idx[-2]][2]<-3: idx=idx[:-1]
        V=[];F=[];U=[];hs=[];W=6
        for q,j in enumerate(idx):
            p,l=TP[j],TL[j];th=.16 if p[2]<.6 else .62
            for w in range(W+1): t=1-2*w/W;V.append((p[0]+l[0]*p[3]*t,p[1]+l[1]*p[3]*t,p[2]+RZ))
            for t in(-1,1): V.append((p[0]+l[0]*p[3]*t,p[1]+l[1]*p[3]*t,p[2]+RZ-th))
        c=W+3;v=lambda j,q:(cum[idx[0]]+q)/24.
        for q in range(len(idx)-1):
            A,B=q*c,(q+1)*c
            for w in range(W): F.append([A+w+1,B+w+1,B+w,A+w]);U.append([((w+1)/W,v(0,q)),((w+1)/W,v(0,q+1)),(w/W,v(0,q+1)),(w/W,v(0,q))])
        m.add(V,F,'road_'+s,'#ffffff',U);lay.append((idx,s))
        F=[]
        for q in range(len(idx)-1):
            A,B=q*c,(q+1)*c;F+=[[A,B,B+W+2,A+W+2],[A+W+1,B+W+1,B+W,A+W]]
        m.add(V,F,'birch','#d8b27a',[[(q/9,0),(q/9+.1,0),(q/9+.1,.1),(q/9,.1)] for q in range(len(idx)-1) for _ in range(2)])
        # curbs
        for sd in(1,-1):
            prof=[(.0,-.05),(.02,.30),(.12,.50),(.32,.58),(.52,.50),(.62,.30),(.64,-.14)];V=[];F=[];U=[];K=len(prof)
            for q,j in enumerate(idx):
                p,l=TP[j],TL[j]
                for a,z in prof: o=(p[3]+a)*sd;V.append((p[0]+l[0]*o,p[1]+l[1]*o,p[2]+RZ+z))
            for q in range(len(idx)-1):
                for k in range(K-1):
                    f=[q*K+k,(q+1)*K+k,(q+1)*K+k+1,q*K+k+1];u=[(k/K,(cum[idx[0]]+q)/7),(k/K,(cum[idx[0]]+q+1)/7),((k+1)/K,(cum[idx[0]]+q+1)/7),((k+1)/K,(cum[idx[0]]+q)/7)]
                    F.append(f if sd>0 else f[::-1]);U.append(u if sd>0 else u[::-1])
            F+=[[k for k in range(K)][::sd],[(len(idx)-1)*K+k for k in range(K)][::-sd]];U+=[[(.5,.1)]*K]*2
            m.add(V,F,'curb','#ffffff',U)
        # brass joint strip at start
        j=idx[0];p,t=TP[j],TT[j];ang=math.atan2(t[1],t[0]);box(m,.5,2*p[3],.05,'metal',BR,T(p[0],p[1],p[2]+RZ,rz=ang),bev=.02,seg=1)
        for y in np.linspace(-.85,.85,7): lathe(m,[(.16,0),(.12,.06),(.001,.075)],10,'metal','#8d6420',T(p[0],p[1],p[2]+RZ+.04,rz=ang)@T(0,y*p[3],0))
    return lay
lay=ribbon()
# supports
COL=['#c9321f','#1b6a6c','#e2a02e','#26356b','#e07a86','#8fb35a']
k=0
for j in range(0,N,1):
    x,y,z,h=TP[j]
    if SF[j]=='slat' and z>1.5 and j%11==0:
        ang=math.atan2(TT[j][1],TT[j][0]);H=z+RZ-.62
        for s in(1,-1):
            M=T(x+TL[j][0]*3.3*s,y+TL[j][1]*3.3*s,0,rz=ang+rn.uniform(-.2,.2))
            if H>5.2 and (k%2): 
                q=(H)/ (2 if H<9 else 3);n=2 if H<9 else 3
                for b in range(n): block(P,min(q,4.4),(k+b*2+s)%6,M@T(rz=rn.uniform(-.12,.12)+pi/2*b,z=b*q)@T(s=(1,1,q/min(q,4.4))))
            elif H>.8: spool(P,min(2.5,1.2+H*.3),H,COL[k%6],M)
        k+=1
# ================= desk =================
D=G['desk'];box(D,264,154,6,'oak','#ffffff',T(0,0,-6),bev=1.6,uvscale=40,seg=4)
dm=G['decal']
def sheetflat(w,h,M,mt,u,col='#ffffff',curl=0):
    n=8;V=[];F=[];U=[]
    for i in range(n+1):
        for j in range(n+1):
            x,y=i/n-.5,j/n-.5;c=max(0,(x+y)-.62)*curl;V.append((x*w-c*2,y*h-c*2,.03+c*c*9))
    for i in range(n):
        for j in range(n): f=[i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1];F.append(f);U.append([(u[0]+(u[2]-u[0])*(a//(n+1))/n,u[1]+(u[3]-u[1])*(a%(n+1))/n) for a in f])
    dm.add(V,F,mt,col,U,M)
sheetflat(92,58,T(-44,-43,0,rz=.02),'mat',(0,0,2.3,1.45))
sheetflat(74,56,T(-66,18,.0,rz=-.05),'road_blue',(.03,0,.97,.62),curl=0)
sheetflat(40,30,T(60,33,.0,rz=.12),'pages',(0,0,.4,.3),curl=3)
sheetflat(34,26,T(104,-60,.0,rz=.3),'pages',(0,0,.4,.3))
# ================= piano =================
R=G['props'];x0,x1=track.JX+.2,93.0;ky0,ky1=48.6,69;nk=39;kw=(x1-x0)/nk
box(R,x1-x0+2.4,24,6.4,'walnut','#ffffff',T((x0+x1)/2,58.2,4.2),bev=.5,uvscale=26,seg=3)
box(R,x1-x0+1.2,1.6,8.6,'walnut','#ffffff',T((x0+x1)/2,47.6,3.6),bev=.5,uvscale=26,seg=3)
box(R,x1-x0+.6,.36,.5,'metal',BR,T((x0+x1)/2,47.5,12.2),bev=.12)
KEYS=MB()
for i in range(nk):
    x=x0+(i+.5)*kw;box(KEYS,kw-.10,ky1-ky0,1.5,'ivory',CR if i%7 else '#f1dfb8',T(x,(ky0+ky1)/2,12+RZ-1.5),bev=.14,seg=2)
    if i%7 not in(2,6) and i<nk-1: box(R,1.25,8.2,1.5,'gloss','#17151a',T(x+kw/2,64.4,12+RZ-.3),bev=.26,seg=3)
box(R,x1-x0+.6,1.2,.9,'cloth','#a02a2a',T((x0+x1)/2,69.6,11.4),bev=.3)
box(P,x1-x0+2.4,2.2,16,'walnut','#ffffff',T((x0+x1)/2,77.5,6),bev=.5,uvscale=26,seg=3)
box(P,60,.3,6.5,'print','#ffffff',T((x0+x1)/2,76.3,13.6),bev=.08,faces={'front':p_('fall'),'mat':'print'})
for i in range(nk): # hammers
    x=x0+(i+.5)*kw;a=rn.uniform(-.06,.06)+(.35 if i%9==4 else 0);M=T(x,72.6,11.6,rx=a);tube(P,[(0,0,0),(0,.2,6.2)],.14,6,'birch','#e8c795',M);box(P,.8,1.1,2.5,'soft','#efe6d6',M@T(0,-.35,5.6),bev=.3,seg=3);box(P,.7,.8,.9,'birch','#c98d4e',M@T(0,.35,6.2),bev=.1)
box(P,x1-x0+1,1.6,1.4,'walnut','#ffffff',T((x0+x1)/2,72.8,10.7),bev=.3,uvscale=26)
for x in(x0+4,x1-4,(x0+x1)/2):
    for y in(50,74): lathe(P,[(1.6,0),(2.2,.3),(2.2,1),(1.4,1.6),(1.9,2.6),(2.3,3.6),(2.3,4.3)],28,'walnut','#ffffff',T(x,y,0),uvs=(2,1))
# ================= start gantry =================
gx=-14;
for s in(1,-1):
    y=-56+s*8.2;pencil(P,24,.95,[RD,TE][s>0],T(gx,y,0,ry=-pi/2)@T(0,0,0));lathe(P,[(.001,0),(2.6,0),(2.9,.5),(2.6,1.4),(1.1,1.8),(1.0,2.4)],32,'metal',BR,T(gx,y,0))
    tube(P,[(gx,y+1.0*math.cos(a),14+1.0*math.sin(a)*0+i*.0) for i,a in enumerate(np.linspace(0,.1,2))],.05,5,'metal',ST)
box(P,.35,17.6,4.4*1.0,'print','#ffffff',T(gx-1.0,-56,12.6),bev=.08,faces={'left':p_('banner'),'right':p_('banner'),'mat':'print'})
for s in(1,-1): tube(P,[(gx-1.0,-56+s*8.75,12.4),(gx-1.0,-56+s*8.75,17.2)],.16,8,'metal',BR)
for i in range(9): y=-56-7+i*14/8;ball(G['glow'],.36,'glow',['#ff6a4a','#ffd08a','#7fe0c8'][i%3],T(gx-1.0,y,17.35),12,8)
# ================= skeleton clock =================
ci=int(np.argmin(np.hypot(TP[:,0]+66,TP[:,1]-49)));cp=TP[ci];ca=math.atan2(TT[ci][1],TT[ci][0]);CM=T(cp[0],cp[1],0,rz=ca) # local +x = driving dir
def plateArch(m,x,face):
    """brass plate w/ arch + skeleton cutouts, in local y,z"""
    def outer(t): # around from bottom left up to bottom right
        a=pi*t;return (12.2*math.cos(a),11+17*math.sin(a)) if 0<t<1 else ((12.2 if t<=0 else -12.2),0)
    n=40;O=[(12.2,0)]+[(12.2*math.cos(pi*i/n)*(1 if 1 else 1),15+15*math.sin(pi*i/n)) for i in range(n+1)]+[(-12.2,0)]
    I=[(7.3,0)]+[(7.3*math.cos(pi*i/n),5+4.6*math.sin(pi*i/n)) for i in range(n+1)]+[(-7.3,0)]
    # three rings: arch band, open middle with struts, outer band
    def band(A,B,th=.9,col=BR):
        k=len(A);V=[(x+d,y,z) for d in(th/2,-th/2) for L in(A,B) for y,z in L];F=[]
        for i in range(k-1):
            j=i+1;F+=[[i,j,k+j,k+i],[2*k+j,2*k+i,3*k+i,3*k+j],[2*k+i,2*k+j,j,i],[k+i,k+j,3*k+j,3*k+i]]
        m.add(V,F,'metal',col,None,CM)
    I2=[(y*1.24,z*1.17) for y,z in I];O2=[(y*.86,z*.93) for y,z in O]
    band(I2,I,1.3,'#c98f35');band(O,O2,1.3)
    for i in(2,8,14,27,33,39):
        a,b=I2[i],O2[i];tube(m,[(x,a[0]*.98,a[1]*.98),(x,b[0]*1.02,b[1]*1.01)],.6,10,'metal','#c98f35',CM)
    for i in range(4,40,5): lathe(m,[(.42,0),(.40,.2),(.001,.28)],14,'metal',ST,CM@T(x+face*.62,(O[i][0]+O2[i][0])/2,(O[i][1]+O2[i][1])/2,ry=face*pi/2))
    for s in(1,-1): box(m,4.5,6.2,1.0,'metal','#b7752e',CM@T(x,s*9.7,0),bev=.3)
for x,f in((-5.5,-1),(5.5,1)): plateArch(P,x,f)
for y,z in((10.5,14),(-10.5,14),(8,24),(-8,24),(0,29)): tube(P,[(-5.5,y,z),(5.5,y,z)],.55,14,'metal',BR,CM);[lathe(P,[(1.0,0),(1.05,.4),(.7,.9),(.001,1)],20,'metal','#c98f35',CM@T(s*6,y,z,ry=s*pi/2)) for s in(1,-1)]
disc(P,7.2,0,64,'print','#ffffff',CM@T(-6.7,0,18.4,rz=-pi/2)@T(rx=pi/2),uvr=p_('dial'));lathe(P,[(7.1,-.3),(7.5,-.2),(7.6,.3),(7.1,.5),(6.95,.2)],64,'metal',BR,CM@T(-6.7,0,18.4,rz=-pi/2)@T(rx=pi/2))
for a,L,w in((.95,3.6,.42),(-1.9,5.6,.30)): box(P,w,.12,L,'plain','#1b1b2b',CM@T(-6.95,0,18.4,rz=-pi/2)@T(ry=a)@T(0,0,-.6),bev=.04)
lathe(P,[(.45,0),(.4,.3),(.001,.4)],16,'metal',BR,CM@T(-7.0,0,18.4,ry=-pi/2))
DYN=dict(clock=[cp[0],cp[1],0,ca],gears=[[2.6,7.4,15.5,3.6,30,1],[2.6,1.6,20.6,4.1,34,-1],[2.6,-5.6,17.4,3.5,28,1],[-1.8,-9.0,11.2,2.4,18,-1],[-1.8,9.2,9.6,2.2,16,-1],[-2.6,4.2,24.2,2.6,20,1]],pend=[0,0,21.2,18.4])
# ================= hero props =================
def put(f,x,y,r,*a,rz=0,z=0,s=1,tag='',**k):
    if r: clear(x,y,r,tag or f.__name__)
    f(P,*a,T(x,y,z,rz=rz,s=s),**k)
LH,LD,LM=lamp(P,-118,60,-84,34,56);clear(-118,60,9,'lamp')
# big atlas books carrying the hairpin
book(P,54,50,4.1,'#7c2a2a',T(42.5,-5,0,rz=0.012),'spine2');book(P,53,49,3.86,'#1e4d5c',T(42.8,-5,4.1,rz=-.01),'spine1')
put(cup,86,-30,9.2,rz=.4);put(spoon,72,-39,0,rz=.35)
for x,y,z,r in((76,-22.5,0,.3),(78.6,-20.6,0,1.1),(77.0,-21.4,1.5,.7)): box(P,1.5,1.5,1.5,'soft','#fffaf0',T(x,y,z,rz=r),bev=.12)
put(lantern,82,12,5.6,rz=.7)
# paint station
import itertools
pots=[(-84,27,'paint0',0,1),(-77.5,31,'paint2',2,1),(-76,23,'paint1',1,0),(-69,28.5,'paint3',3,1),(-85.5,17.5,'paint4',4,0),(-61,33,'paint5',5,1)]
PC=['#d8412f','#7fc0b6','#e8a92e','#26356b','#8fb35a','#e07a86']
for x,y,l,c,lid in pots: clear(x,y,2.9,'pot');pot(P,2.9,5.2,l,PC[c],T(x,y,0,rz=rn.random()*6),bool(lid))
put(jar,-52,29,4.6,4.4,10)
for i in range(9):
    a=i*.7;q=T(-52+1.6*math.cos(a),29+1.6*math.sin(a),1.2,rz=a)@T(ry=-pi/2+.10+.09*(i%3))
    (brush(P,19+i%4*1.6,.42,[RD,TE,'#1b1b2b'][i%3],q,PC[i%6]) if i%3 else pencil(P,17,.42,[MU,TE,RD][i//3],q,True))
brush(P,20,.45,RD,T(-79,13.4,.5,rz=.42),PC[1]);put(spool,-37,36,2.6,2.6,6,TE);put(spool,-31,31,2.4,2.4,5,RD);put(spool,-29.5,37,1.8,1.8,4.2,MU)
for i,(x,y,r) in enumerate(((-43,24.5,.7),(-24,28,2.1),(-20,33.5,3.9))): halfshell(P,T(x,y,.0,rz=r)@T(rx=pi/2*.9,s=1.5)@T(0,-.2,-.75))
for i in range(6): x,y=-44+rn.random()*22,41+rn.random()*3;screw(P,2.2,.24,T(x,y,.45,rz=rn.random()*6)@T(ry=pi/2-.1),BR)
# infield B
put(glue,22,32,3.6,rz=2.9);put(matchbox,38,30,8,rz=.35);put(scissors,62,34,0,rz=2.75);put(spool,76,33,3,3,7.5,'#26356b');put(spool,71,27,2,2,4.4,'#e07a86')
for x,y,r,c in((6,28,1.6,'#2a66a6'),(10.5,33,1.3,RD),(8,37,1.1,'#3f9e6b'),(52,26,1.5,MU),(86,34,1.3,TE)): put(marble,x,y,r,r,c)
for x,y,r,c in((14,25.5,1.7,RD),(48,37,1.9,TE),(29,39,1.5,MU),(-3,34,1.6,'#26356b'),(1,29,1.2,CR)): put(button,x,y,r,r,c)
# infield C (gears, springs)
def lgear(m,r,n,c,M): gear(m,r,n,.6,'metal',c,M@T(0,0,.32))
for x,y,r,n,c in((-68,-14,3.6,26,BR),(-59.5,-12.6,2.6,18,ST),(-34,-6,4.4,32,BR),(-24,-2,2.6,18,'#b7752e'),(-14,0,2.2,16,ST),(-46,-9.6,2.0,14,BR)): put(lgear,x,y,r,r,n,c,tag='gear')
spring(P,1.3,6,9,.17,'metal',ST,T(-29,-10,1.4,rz=.3)@T(ry=pi/2));put(nut,-40,-11.4,1.2,1.1,.9);put(nut,-18,-7,1.2,1.1,.9);put(nut,-52,-5,1.0,1.0,.8)
for x,y,a in((-20,-11,.3),(-55,-10,2),(-8,-4,1.2)): screw(P,3,.3,T(x,y,.6,rz=a)@T(ry=pi/2-.12),BR)
# infield D
for i,x in enumerate((-46,-40.6,-35,-29.4,-24,-18.4)): clear(x,-41,3,'blk');block(P,4.8,i,T(x,-41+rn.uniform(-.4,.4),0,rz=rn.uniform(-.14,.14)))
block(P,4.8,3,T(-37.6,-40.8,4.8,rz=.35))
box(P,58,4,.5,'birch','#f0d3a0',T(28,-37.5,0,rz=-.03),bev=.08,uvscale=12,faces={'top':p_('ruler'),'mat':'print'})
pencil(P,26,.7,MU,T(4,-44,.7,rz=.10));pencil(P,22,.7,RD,T(40,-45.5,.7,rz=-.12));put(tins,-68,-41.5,6.6,6.4,9.5,rz=1.9)
for k,(x,y,a) in enumerate(((52,-33,.4),(56,-35,.05),(60,-34,-.35))): P.join((lambda m:(card(m,'card%d'%k,T(x,y,.08*k,rz=a)),m)[1])(MB()))
for x,y,r in((-84,-40,0),(-80,-44.5,2)): shaving(P,T(x,y,0,rz=r))
put(spool,-90,-42,3.0,3.0,7,'#8fb35a');put(button,-58,-45,1.5,1.5,RD);put(button,-55.6,-42,1.2,1.2,MU);put(nut,68,-46,1.5,1.4,1.1);put(marble,74,-45,1.2,1.2,'#7b3fa0')
# front apron
for x,a,c in((-90,.06,RD),(20,-.04,TE)): pencil(P,24,.75,c,T(x,-69.5,.75,rz=a))
for x,y,a in((-52,-70,0),(-48,-67.5,1),(-6,-70,2),(66,-68,.5)): shaving(P,T(x,y,0,rz=a))
for x,y,r,c in((52,-68.5,1.7,RD),(57,-70.5,1.3,TE),(-24,-69,1.5,MU),(80,-70,1.4,CR)): put(button,x,y,r,r,c)
tube(P,[(-14+i*.8,-70+1.6*math.sin(i*.55)+.6*math.sin(i*1.3),.16) for i in range(0,40)],.14,6,'soft','#c9321f')
# right margin
put(tins,124.5,-58,6,5.8,12,rz=.5);put(jar,125.5,32,4.0,3.9,11,col='#e6b04e')
for i in range(6): a=i*1.05;pencil(P,18+i%3,.45,[RD,TE,MU,'#26356b'][i%4],T(125.5+1.4*math.cos(a),32+1.4*math.sin(a),1.2,rz=a)@T(ry=-pi/2+.12))
put(hourglass,124,58,4.4);put(spool,126,6,2.8,2.8,8,RD);put(spool,126.5,-1,2.2,2.2,5.5,TE);put(clamp,120,71,0,rz=1.2)
book(P,22,16,3.4,'#a34a26',T(121,-58,12.1,rz=-1.35),'spine6');
# back row of standing books + tins, x -60..-6 y 66..75
x=-52;hb=[('spine0','#7c2a2a',22,4.4),('spine3','#6d4312',20,3.4),('spine4','#26304f',24,5),('spine5','#5b2c4e',21,4),('spine7','#20313a',23,4.2),('spine2','#3d5a34',20,3.6),('spine6','#a34a26',22,4.6)]
for i,(l,c,h,w) in enumerate(hb): book(P,h,14,w,c,T(x+w/2,70.5,0,ry=-pi/2+(0 if i<6 else .16))@T(h/2,0,-w/2),l);x+=w+.12
for s in(1,): box(P,1.2,12,14,'metal',BR,T(-53.2,70,0),bev=.3)
put(tins,-8,70,5.6,5.4,10,rz=2.6);put(tins,-98,68,7,6.6,11,rz=.3);tins(P,5.4,9,T(-98,68,11,rz=1.4))
# left margin
put(pot,-124,-4,3.2,3.1,6,'paint3',PC[3],rz=2);put(pot,-125,-14,3.2,3.1,6,'paint0',PC[0],rz=5);put(spool,-125,12,3,3,8,MU);box(P,9,7,5,'print','#ffffff',T(-124.5,-60,0,rz=.3),bev=.1,faces={k:p_('box') for k in('front','left','right','back','top')}|{'mat':'print'});put(hourglass,-124,-30,4.4,h=13)
# string lights + bunting along the back
def catenary(a,b,sag,n): 
    a,b=Vector(a),Vector(b);return [a.lerp(b,i/n)-Vector((0,0,sag*(1-(2*i/n-1)**2))) for i in range(n+1)]
SL=[]
for a,b in(((-128,74,46),(-30,76,40)),((-30,76,40),(50,76,44)),((50,76,44),(130,74,48))):
    c=catenary(a,b,9,40);tube(P,c,.14,6,'plain','#20302a')
    for i in range(3,40,5): lathe(P,[(.34,0),(.36,-.7),(.30,-.8)][::-1],12,'metal',BR,T(*c[i]));bulb(T(*(c[i]-Vector((0,0,.7)))),['#ffc46b','#ff8a5c','#ffd9a0','#8fe0c8'][(i//5)%4]);SL.append(tuple(c[i]))
for x in(-30,50): lathe(P,[(1.4,0),(1.4,.6),(.4,1),(.36,42)],16,'walnut','#ffffff',T(x,76,0),uvs=(1,4))
# ================= room =================
FZ=-78
def quad(m,a,b,c,d,mt,col,s): 
    a,b,c,d=map(Vector,(a,b,c,d));w=(b-a).length/s;h=(d-a).length/s;m.add([a,b,c,d],[[0,1,2,3]],mt,col,[[(0,0),(w,0),(w,h),(0,h)]],None,False)
WC='#5a7a72';yb,xl,xr,yf=112,-200,200,-200;wz=150
wx0,wx1,wz0,wz1=6,96,16,112
quad(RM,(xl,yb,FZ),(wx0,yb,FZ),(wx0,yb,wz),(xl,yb,wz),'plaster',WC,60);quad(RM,(wx1,yb,FZ),(xr,yb,FZ),(xr,yb,wz),(wx1,yb,wz),'plaster',WC,60);quad(RM,(wx0,yb,FZ),(wx1,yb,FZ),(wx1,yb,wz0),(wx0,yb,wz0),'plaster',WC,60);quad(RM,(wx0,yb,wz1),(wx1,yb,wz1),(wx1,yb,wz),(wx0,yb,wz),'plaster',WC,60)
quad(RM,(xl,yf,FZ),(xl,yb,FZ),(xl,yb,wz),(xl,yf,wz),'plaster',WC,60);quad(RM,(xr,yb,FZ),(xr,yf,FZ),(xr,yf,wz),(xr,yb,wz),'plaster',WC,60);quad(RM,(xr,yf,FZ),(xl,yf,FZ),(xl,yf,wz),(xr,yf,wz),'plaster',WC,60)
quad(RM,(xl,yf,FZ),(xr,yf,FZ),(xr,yb,FZ),(xl,yb,FZ),'walnut','#ffffff',70);quad(RM,(xl,yb,wz),(xr,yb,wz),(xr,yf,wz),(xl,yf,wz),'plaster','#6d675c',60)
for a in((wx0-3,wz0-3,96,5),(wx0-3,wz1-2,96,5)): box(RM,a[2],8,a[3],'birch','#e9dcc0',T((wx0+wx1)/2,yb-1,a[1]),bev=.8,uvscale=30)
for x in(wx0-1,wx1+1): box(RM,5,7,wz1-wz0+2,'birch','#e9dcc0',T(x,yb-1,wz0-1),bev=.8,uvscale=30)
for i in range(1,3): box(RM,2,3,wz1-wz0,'birch','#e9dcc0',T(wx0+(wx1-wx0)*i/3,yb+1,wz0),bev=.4,uvscale=30)
for i in range(1,3): box(RM,wx1-wx0,3,2,'birch','#e9dcc0',T((wx0+wx1)/2,yb+1,wz0+(wz1-wz0)*i/3),bev=.4,uvscale=30)
for i in range(3): # snow on glazing bars
    V=[];n=24
    z=wz0+(wz1-wz0)*i/3+(1 if i else 0)
    for q in range(n+1): x=wx0+(wx1-wx0)*q/n;V+=[(x,yb+6,z),(x,yb+3.2,z+1.6+1.0*math.sin(q*1.3+i)+.8*math.cos(q*3.1))]
    RM.add(V,[[2*q,2*q+2,2*q+3,2*q+1] for q in range(n)],'soft','#e8f0ff')
G['glow'].add([(wx0-14,yb+30,-1),(wx1+14,yb+30,-1),(wx1+14,yb+30,117),(wx0-14,yb+30,117)],[[0,1,2,3]],'sky','#ffffff',[[(0,0),(1,0),(1,1),(0,1)]],None,False)
def curtain(xa,xb,M=T()):
    V=[];n=60
    for z in(10,60,120):
        for i in range(n+1): t=i/n;V.append((xa+(xb-xa)*t*(1 if z!=60 else .8),yb-6-2.6*math.sin(t*34)-1.0*math.sin(t*11),z))
    F=[]
    for r in(0,1):
        for i in range(n): q=r*(n+1)+i;f=[q,q+1,q+n+2,q+n+1];F.append(f if xb>xa else f[::-1])
    RM.add(V,F,'cloth','#8d2b2b',[[(0,0),(.2,0),(.2,3),(0,3)]]*len(F))
curtain(-22,8);curtain(124,94);tube(RM,[(-28,yb-6,121),(130,yb-6,121)],1.2,12,'metal',BR)
def lobook(w,d,h,col,M,label):
    box(RM,w,d,h,'cloth',col,M,bev=.35,uvscale=9,seg=1,faces={'front':p_(label),'mat':'print'});box(RM,w-.6,d-.6,h-.8,'pages','#ffffff',M@T(.4,.4,.4),uvscale=8)
def shelf(M0,w,rows,dz,seed):
    r=random.Random(seed)
    for k in range(rows):
        z=k*dz;M=M0@T(0,0,z);box(RM,w,17,2,'walnut','#ffffff',M@T(0,0,-2),bev=.4,uvscale=40);x=-w/2+4
        while x<w/2-10:
            c=r.random();lab='spine%d'%r.randrange(8)
            if c<.5:
                for _ in range(r.randint(2,5)):
                    if x>w/2-10: break
                    b=r.uniform(3,5.4);h=r.uniform(15,min(21,dz-4));cc=r.choice(['#7c2a2a','#1e4d5c','#3d5a34','#6d4312','#26304f','#5b2c4e'])
                    lobook(h,13,b,cc,M@T(x+b/2,-1,0,ry=-pi/2)@T(h/2,0,-b/2),lab);x+=b+.2;lab='spine%d'%r.randrange(8)
                x+=2
            elif c<.68: tins(RM,6,11,M@T(x+6,0,0,rz=r.random()*6));x+=15
            elif c<.82: jar(RM,4.4,13,M@T(x+5,0,0),r.choice(['#b9d6d2','#e6b04e','#a34a26']));x+=12
            elif c<.92: box(RM,13,11,8,'print','#ffffff',M@T(x+7,0,0),bev=.2,faces={q:p_('box') for q in('front','left','right')}|{'mat':'print'});x+=17
            else: block(RM,7,r.randrange(6),M@T(x+5,0,0,rz=.2));x+=11
shelf(T(-106,yb-9,34),140,4,27,3);shelf(T(xr-9,20,-20,rz=-pi/2),190,6,28,5);shelf(T(150,yb-9,30),70,4,28,9)
shelf(T(0,yf+9,20,rz=pi),220,4,29,12)
for x,z,s in((xl+1,40,1),): 
    for i,y in enumerate((-70,-10)): box(RM,1.6,46,62,'walnut','#ffffff',T(xl+1,y,20),bev=.5,uvscale=30);box(RM,.6,40,54,'print','#ffffff',T(xl+2.1,y,24),faces={'right':p_('poster'),'mat':'print'})
def hammer(M): tube(RM,[(0,0,0),(0,0,26)],[1.3,.9],12,'birch','#d9a869',M);lathe(RM,[(1.8,-5),(2.1,-4.6),(2.1,-2),(1.4,0),(1.2,3),(.3,7)],16,'metal',DK,M@T(0,0,25,rx=pi/2))
def saw(M):
    V=[(0,0,0),(0,30,2),(0,30,6),(0,0,11)];RM.add(V+[(.3,b,c) for a,b,c in V],[[3,2,1,0],[4,5,6,7]],'metal',ST,None,M,False);box(RM,1.6,7,11,'walnut','#ffffff',M@T(0,-3,0),bev=.7,uvscale=20)
box(RM,1.4,96,56,'birch','#c79a62',T(xl+1,62,32),bev=.3,uvscale=60)
for i in range(4): hammer(T(xl+4,28+i*9,42+i%2*3,rx=.0,s=1+.12*i))
saw(T(xl+4,72,60));saw(T(xl+4,72,42,s=.8))
for i in range(5): tube(RM,[(xl+4,68+i*7,34),(xl+4,68+i*7,46)],.9,10,'gloss',[RD,MU,TE][i%3]);tube(RM,[(xl+4,68+i*7,46),(xl+4,68+i*7,56)],.45,8,'metal',ST)
def mats():
    X='../tex/';I=lambda n,**k:mat(n,X+n+'.png',X+n+'_n.png',**k)
    M=dict(oak=I('oak',rough=.42),walnut=I('walnut',rough=.3),birch=I('birch',rough=.55),cloth=I('cloth',rough=.8),pages=I('pages',rough=.85),plaster=I('plaster',rough=.9),mat=I('mat',rough=.6),curb=I('curb',rough=.28),
     print=mat('print',X+'print.png',rough=.45),gloss=mat('gloss',rough=.16),plain=mat('plain',rough=.7),soft=mat('soft',rough=1),metal=mat('metal',rough=.26,metal=1),ivory=mat('ivory',rough=.2),
     sky=mat('sky',X+'sky.png',rough=1,emit=1.6),glow=mat('glow',emit=9),glass=mat('glass',rough=.05,alpha=.1))
    for s,r in dict(tin=.34,slat=.55,blue=.7,felt=.95,book=.7).items(): M['road_'+s]=I('road_'+s,rough=r)
    return M
def lights():
    sc=bpy.context.scene;out=[]
    def add(kind,loc,e,col,dirn=None,**k):
        l=bpy.data.lights.new('L',kind);l.energy=e;l.color=col
        for a,b in k.items(): setattr(l,a,b)
        o=bpy.data.objects.new('L',l);o.location=loc
        if dirn is not None: o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(dirn).to_track_quat('-Z','Y')
        sc.collection.objects.link(o)
    add('AREA',LH+LD*2.4,8.0e5,(1,.70,.40),LD,shape='DISK',size=15,spread=math.radians(150))
    add('AREA',((wx0+wx1)/2,yb+8,(wz0+wz1)/2+8),4.2e5,(.42,.60,1),(-.18,-1,-.62),shape='RECTANGLE',size=wx1-wx0,size_y=wz1-wz0,spread=math.radians(110))
    add('POINT',(82,12,8.2),9.5e4,(1,.52,.20),shadow_soft_size=1.2)
    add('AREA',(120,-130,118),3.6e5,(1,.66,.40),(-.62,.72,-.75),shape='DISK',size=46,spread=math.radians(170))
    add('POINT',(150,-60,70),1.6e5,(1,.60,.34),shadow_soft_size=8)
    for i,p in enumerate(SL): add('POINT',(p[0],p[1]-1.5,p[2]-2.2),5.5e3,[(1,.62,.28),(1,.42,.22),(1,.72,.42),(.42,.9,.72)][i%4],shadow_soft_size=1)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.14,.24,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9
def dynobjs(M):
    m=MB();
    for x,y,z,r,n,s in DYN['gears']: gear(m,r,n,.7,'metal',BR,CM@T(x,y,z,ry=pi/2))
    m.obj('dynpreview',M)
if __name__=='__main__':
    reset();M=mats();G['props'].join(KEYS)
    for k,m in G.items():
        if m.f: o=m.obj('W_'+k,M,32);print(k,sum(len(f)-2 for f in m.f),sorted(set(m.m)))
        if k=='glass': o.hide_render=True
    dynobjs(M);lights();sc=bpy.context.scene
    from cars import build,carmats
    cm=carmats()
    def drop(n,i,off):
        r,_=build(n,cm);p=TP[i%N];l=TL[i%N];r.location=(p[0]+l[0]*off,p[1]+l[1]*off,p[2]+RZ);r.rotation_euler=(0,0,math.atan2(TT[i%N][1],TT[i%N][0]))
    vi=[int(a) for a in sys.argv[1].split(',')] if len(sys.argv)>1 else [900]
    drop('hare',vi[0]+7,-1);drop('beetle',vi[0]+12,2);drop('whale',vi[0]+17,-2.4)
    sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.render.resolution_x=880;sc.render.resolution_y=495;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-1.3
    cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);sc.collection.objects.link(co);sc.camera=co;cd.clip_end=2000;cd.lens=19
    for i in vi:
        if i<0: co.location=(0,-150,105);t=Vector((0,-4,0));cd.lens=26
        else:
            p=TP[i%N];d=TT[i%N];co.location=(p[0]-d[0]*1,p[1]-d[1]*1,p[2]+3.4);q=TP[(i+14)%N];t=Vector((q[0],q[1],q[2]+1.6))
        co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'/home/claude/ow/out/w{i}.png';bpy.ops.render.render(write_still=True)
