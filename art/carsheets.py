from tl import *
# 1024x1024. y 0..512 = body half: spine at top, belly at bottom, tail left, nose right
R=dict(hub=(16,528,176,176),hub2=(208,528,176,176),earA=(400,528,360,110),earB=(400,654,360,110),part=(16,720,360,280),strip=(400,780,600,70),badge=(16,720,180,180),misc=(780,528,220,220),face=(400,866,600,142))
CR='#f7e6c2';INK='#1c1a2a'
def halft(c,x0,y0,x1,y1,col,f,st=11):
    for j,y in enumerate(np.arange(y0,y1,st*.866)):
        for x in np.arange(x0+(st/2 if j%2 else 0),x1,st):
            r=f((x-x0)/(x1-x0),(y-y0)/(y1-y0))*st*.5
            if r>.6: c.circ(x,y,min(r,st*.55),col)
def scallop(c,x0,y0,x1,y1,r,cols,line,flip=1):
    row=0;y=y0
    while y<y1:
        x=x0+(r if row%2 else 0)
        while x<x1+r:
            c.c.new_path();c.c.arc(x,y,r,0,math.pi);c.c.close_path();c.col(cols[row%len(cols)]);c.c.fill();c.c.new_path();c.c.arc(x,y,r-1.5,0,math.pi);c.col(line);c.stroke(2.2)
            c.c.new_path();c.c.arc(x,y,r*.55,.4,math.pi-.4);c.col(line,.6);c.stroke(1.6);x+=2*r
        y+=r*.62;row+=1
def curve(c,pts,col,lw):
    k=c.c;k.new_path();k.move_to(*pts[0])
    for a in pts[1:]: k.curve_to(*a) if len(a)==6 else k.line_to(*a)
    c.col(col);c.stroke(lw) if lw else k.fill()
def flower(c,x,y,r,col,mid,n=6):
    for i in range(n): a=i*2*math.pi/n;c.circ(x+r*.62*math.cos(a),y+r*.62*math.sin(a),r*.42,col)
    c.circ(x,y,r*.34,mid)
def leaf(c,x,y,l,a,col,line=None):
    k=c.c;k.save();k.translate(x,y);k.rotate(a);k.new_path();k.move_to(0,0);k.curve_to(l*.3,-l*.35,l*.75,-l*.25,l,0);k.curve_to(l*.75,l*.25,l*.3,l*.35,0,0);c.col(col);k.fill()
    if line: c.poly([(l*.1,0),(l*.85,0)],line,1.6,False)
    k.restore()
def base(name,rim,hubc,acc,num):
    c=C(1024,1024,rim)
    for q,(k,inv) in enumerate((('hub',0),('hub2',1))):
        x,y,w,h=R[k];m=(x+w/2,y+h/2);c.rect(x-6,y-6,w+12,h+12,acc);c.circ(*m,88,acc);c.circ(*m,76,hubc);c.circ(*m,70,INK,2.4)
        for i in range(8): a=i*math.pi/4;c.poly([(m[0]+20*math.cos(a-.25),m[1]+20*math.sin(a-.25)),(m[0]+64*math.cos(a),m[1]+64*math.sin(a)),(m[0]+20*math.cos(a+.25),m[1]+20*math.sin(a+.25))],acc)
        c.circ(*m,26,'#e2b04a');c.circ(*m,26,INK,2.4);c.circ(*m,9,INK)
    x,y,w,h=R['strip'];c.rect(x-6,y-6,w+12,h+12,acc)
    for i in range(13): c.circ(x+25+i*46,y+h/2,14,'#e2b04a');c.circ(x+25+i*46,y+h/2,14,INK,2);c.circ(x+21+i*46,y+h/2-4,4,'#fff3cc')
    return c
def finish(c,n,seed): save(n,wear(c.arr(),seed,.75))
def badge(c,x,y,n,col,r=52):
    c.circ(x,y,r,CR);c.circ(x,y,r-4,col,5);c.circ(x,y,r-11,INK,1.6);c.text(str(n),x,y,r*1.25,INK,maxw=r*1.4)
# ------------------------------------------------------------ HARE
def hare():
    c=base('hare',CR,'#f7e6c2','#e2573f',3)
    c.rect(0,0,1024,512,'#f3d9a6')
    halft(c,0,0,1024,190,'#d98f4c',lambda u,v:.95*(1-v)**1.2)
    c.rect(0,392,1024,120,CR);halft(c,0,330,1024,420,CR,lambda u,v:1.15*v)
    # saddle blanket
    curve(c,[(250,-5),(230,130,250,250,300,330),(400,372,520,372,600,320),(630,220,630,100,600,-5)],'#1f6f8b',0)
    curve(c,[(250,-5),(230,130,250,250,300,330),(400,372,520,372,600,320),(630,220,630,100,600,-5)],'#e2b04a',12)
    curve(c,[(272,-5),(252,130,272,240,314,312),(405,350,515,350,582,306),(610,220,608,100,580,-5)],CR,3)
    for x,y,r in((330,70,30),(520,60,30),(560,200,26),(310,210,26)): 
        for a in(.6,2.4,4.2): leaf(c,x,y,r*1.7,a,'#7fc0b6','#17525f')
        flower(c,x,y,r,'#e2573f','#ffd66b')
    
    # haunch swirl
    curve(c,[(60,300),(80,180,200,170,220,270),(230,350,130,370,120,310)],'#a55f2c',5)
    for i in range(9): leaf(c,40+i*24,395-abs(4-i)*4,34,-1.9,'#fbeed3')
    # chest tuft, fur ticks
    for i in range(46):
        x=640+random.random()*200;y=140+random.random()*230;c.poly([(x,y),(x-16,y+5)],'#a55f2c',2.4,False,.7)
    # cheek, mouth, nose
    halft(c,860,190,960,290,'#e2573f',lambda u,v:1.0*max(0,1-((u-.5)**2+(v-.5)**2)*4.2))
    c.rect(1000,0,24,512,'#e2573f');curve(c,[(1003,215),(980,250,950,270,905,268)],INK,4)
    for y in(236,250): 
        for x in(950,934): c.circ(x,y+ (950-x)*.2,2.6,INK)
    # eye socket
    pass
    # front paw line
    curve(c,[(690,500),(700,430,760,420,790,500)],'#a55f2c',4)
    for k,a in(('earA',1),('earB',0)):
        x,y,w,h=R[k];c.rect(x-6,y-6,w+12,h+12,'#f3d9a6' if a else '#e2573f')
        if a: halft(c,x,y,x+w,y+h,'#c97a3a',lambda u,v:u**1.5);
        else: 
            halft(c,x,y,x+w,y+h,'#f7b59b',lambda u,v:.9*(1-abs(v-.5)*1.7));c.poly([(x+10,y+h/2),(x+w-30,y+h/2)],'#8d2a1e',3,False)
    x,y,w,h=R['misc'];c.rect(x,y,w,h,CR);halft(c,x,y,x+w,y+h,'#ffffff',lambda u,v:.7)
    c.rect(10,714,192,192,CR);badge(c,106,810,3,'#e2573f',88);finish(c,'car_hare',101)
# ------------------------------------------------------------ BEETLE
def beetle():
    c=base('beetle','#14573f','#e2b04a','#0f3b38',8)
    c.rect(0,0,1024,512,'#123a35');halft(c,0,60,1024,512,'#1d5a4b',lambda u,v:.8*(1-v))
    for i in range(12): c.rect(0,420+i*14,1024,3,'#0a2422')
    for i in range(16): c.circ(32+i*64,380,16,'#e2b04a');c.circ(32+i*64,380,9,'#c23a28')
    c.rect(0,404,1024,6,'#e2b04a');c.rect(0,350,1024,6,'#e2b04a')
    # face zone nose
    c.rect(930,0,94,350,'#1f8a5f');c.circ(955,190,0.1,INK)
    # elytron (one wing case): region 'part' 360x280 ; u along len (tail left), v from outer edge(bottom) to spine(top)
    x,y,w,h=R['part'];c.rect(x-8,y-8,w+16,h+16,'#1f9a68');halft(c,x,y,x+w,y+h,'#0f6a4b',lambda u,v:1.05*(1-u)**1.3+.35*v,9);halft(c,x+w*.45,y,x+w,y+h*.6,'#7ed88f',lambda u,v:.8*u*(1-v),9)
    c.rect(x-8,y-8,w+16,16,'#e2b04a');c.rect(x-8,y+12,w+16,3,'#e2b04a')
    for k in range(3):
        p=[(x+20+t*(w-50),y+60+k*58+16*math.sin(t*3.1+k*.4)) for t in np.linspace(0,1,30)];c.poly(p,'#0b4735',6,False);c.poly([(a,b-3) for a,b in p],'#9be6a4',1.6,False)
    for (a,b,r) in((.24,.36,30),(.62,.30,34),(.44,.70,28),(.80,.72,24)):
        c.circ(x+a*w,y+b*h,r,'#e2b04a');c.circ(x+a*w,y+b*h,r-5,'#c23a28');c.circ(x+a*w,y+b*h,r-13,'#e2b04a');c.star(x+a*w,y+b*h,r-15,'#7a1f16',6,.5)
    # pronotum 'misc'
    x,y,w,h=R['misc'];c.rect(x-8,y-8,w+16,h+16,'#1f9a68');halft(c,x,y,x+w,y+h,'#0f6a4b',lambda u,v:1.0*abs(v-.5)*1.7,9);badge(c,x+w/2,y+h/2,8,'#c23a28',64)
    c.rect(x-8,y-8,14,h+16,'#e2b04a');c.rect(x+w-6,y-8,14,h+16,'#e2b04a')
    for k in('earA','earB'):
        x,y,w,h=R[k];c.rect(x-6,y-6,w+12,h+12,'#f0dca6')
        for i in range(8): c.poly([(x,y+h*.5),(x+w,y+h*(i/7))],'#b7772f',2,False)
        for i in range(1,7): c.poly([(x+i*w/7,y),(x+i*w/7-10,y+h)],'#b7772f',1.4,False)
        halft(c,x,y,x+w,y+h,'#e8a24a',lambda u,v:.8*u,9)
    finish(c,'car_beetle',102)
# ------------------------------------------------------------ WHALE
def whale():
    c=base('whale','#1f4f8a',CR,'#d8412f',1)
    c.rect(0,0,1024,512,'#2a66a6');halft(c,0,0,1024,300,'#163b70',lambda u,v:1.1*(1-v)**1.1)
    # belly
    k=[(0,360),(250,330,420,372,560,372),(760,372,900,320,1024,300),(1024,512),(0,512)]
    curve(c,k,CR,0);curve(c,[(0,360),(250,330,420,372,560,372),(760,372,900,320,1024,300)],INK,4)
    for i in range(8): curve(c,[(470,388+i*16),(700,392+i*16,900,372+i*17,1024,330+i*22)],'#8fa9b8',3.4)
    # waves
    for r,(y,col) in enumerate(((300,'#7fc0b6'),(330,'#f7e6c2'))):
        p=[];
        for x in np.linspace(0,520,200): p.append((x,y-12*abs(math.sin(x/34+r*.8))-x*-.02))
        c.poly(p,col,7,False)
    for x,y,r in((90,230,9),(140,250,6),(60,190,5),(200,226,8),(260,244,5),(320,222,7)): c.circ(x,y,r,CR,2.4)
    # barnacle stars / constellations on back
    P=[(200,70),(280,110),(370,60),(470,100),(560,50),(660,96)];c.poly(P,'#f0d27a',2.4,False)
    for p in P: c.star(*p,17,'#ffd66b',5,.45,.2)
    
    # mouth + cheek
    curve(c,[(1012,300),(960,322,900,330,850,300),(838,290,834,276,840,262)],INK,6)
    halft(c,800,290,880,360,'#e2573f',lambda u,v:1.0*max(0,1-((u-.5)**2+(v-.5)**2)*4.2))
    pass
    for k in('earA','earB'): # flukes, fins
        x,y,w,h=R[k];c.rect(x-6,y-6,w+12,h+12,'#2a66a6');halft(c,x,y,x+w,y+h,'#163b70',lambda u,v:1.0*u,9)
        for i in range(6): c.poly([(x+20,y+h*.5),(x+w-10,y+h*(.08+i*.168))],'#7fc0b6',2.6,False)
    x,y,w,h=R['misc'];c.rect(x-6,y-6,w+12,h+12,'#fbf3df')
    m=(x+w/2,y+h/2)
    c.circ(m[0],m[1]-52,14,'#1f4f8a',8);c.rect(m[0]-5,m[1]-40,10,104,'#1f4f8a');c.rect(m[0]-32,m[1]-26,64,10,'#1f4f8a');curve(c,[(m[0]-58,m[1]+18),(m[0]-48,m[1]+76,m[0]+48,m[1]+76,m[0]+58,m[1]+18)],'#1f4f8a',11)
    x,y,w,h=R['face'];c.rect(x-6,y-6,w+12,h+12,'#1b2a4a');c.rect(x-6,y+20,w+12,14,'#e2b04a');c.rect(x-6,y+h-34,w+12,14,'#e2b04a')
    c.rect(10,714,192,192,CR);badge(c,106,810,1,'#d8412f',88);finish(c,'car_whale',103)
# ------------------------------------------------------------ ROOSTER
def rooster():
    c=base('rooster','#c8371f','#f2b63c','#1d6f6a',5)
    c.rect(0,0,1024,512,'#c8371f')
    scallop(c,0,-20,640,360,34,['#b32c1a','#d9502a','#e8772e','#d9502a'],'#5e140c')
    c.rect(0,360,1024,152,'#1d3f4a');scallop(c,0,362,1024,512,26,['#1d6f6a','#17525f'],'#0c2a33')
    # neck hackles
    for r in range(7):
        for i in range(9): leaf(c,650+r*34+(i%2)*10,i*44-8,92,2.75+.1*math.sin(i),['#f2b63c','#e8872e','#ffd66b'][(r+i)%3],'#8a3a12')
    # wing
    k=[(560,150),(470,90,330,110,250,170),(190,215,150,260,120,330),(260,352,430,340,520,280),(560,250,575,200,560,150)]
    curve(c,k,'#1d6f6a',0);curve(c,k,INK,5)
    for i in range(6): leaf(c,470-i*20,190+i*13,270-i*22,math.pi-.32-.05*i,['#7fc0b6','#f7e6c2'][i%2],'#17525f')
    
    c.rect(890,0,134,512,'#d8412f');halft(c,860,0,930,512,'#d8412f',lambda u,v:1.15*u)
    pass
    x,y,w,h=R['part'] # tail feather long
    for k,cols in(('earA',('#1d6f6a','#7fc0b6')),('earB',('#c8371f','#f2b63c'))):
        x,y,w,h=R[k];c.rect(x-6,y-6,w+12,h+12,cols[0])
        for i in range(26): 
            X=x+i*w/25
            for s in(-1,1): c.poly([(X,y+h/2),(X+34,y+h/2+s*h*.62)],cols[1],3.4,False)
        c.poly([(x,y+h/2),(x+w,y+h/2)],CR,6,False);c.circ(x+w*.84,y+h/2,30,cols[1]);c.circ(x+w*.84,y+h/2,20,INK);c.circ(x+w*.84,y+h/2,10,'#ffd66b')
    x,y,w,h=R['misc'];c.rect(x-6,y-6,w+12,h+12,'#d8412f');halft(c,x,y,x+w,y+h,'#8d1d12',lambda u,v:.9*v**2,9)
    c.rect(10,714,192,192,CR);badge(c,106,810,5,'#1d6f6a',88);finish(c,'car_rooster',104)
if __name__=='__main__':
    hare();beetle();whale();rooster()
    f=lambda n:cv2.resize(cv2.imread(O+n+'.png'),(700,700),interpolation=3)
    cv2.imwrite('../out/cs.jpg',np.vstack([np.hstack([f('car_hare'),f('car_beetle')]),np.hstack([f('car_whale'),f('car_rooster')])]))
