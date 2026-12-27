from tl import *
# ---------- wood
def wood(name,pal,planks,seed,W=1024,gap=True,dirn='x',ns=1.3):
    out=np.zeros((W,W,3),np.float32);H=np.zeros((W,W),np.float32);ph=W//planks
    for i in range(planks):
        yy,xx=np.mgrid[0:ph,0:W].astype(np.float32)
        warp=noise(W,W,3,5,seed+i*7)[:ph]*9+noise(W,W,10,6,seed+i*7+1)[:ph]*2
        cx=rng.uniform(.2,.8)*ph
        d=np.abs(yy-cx)+warp*1.6+14*np.cos((xx/W+rng.random())*2*np.pi)
        ring=.5+.5*np.sin(d*rng.uniform(.17,.26));ring=ring**2.2
        fine=noise(W,W,9,W*.33,seed+i*7+2,.8)[:ph];pore=(noise(W,W,26,W*.5,seed+i*7+3,.6)[:ph]>1.35)
        t=np.clip(.30+.42*ring+.13*fine+rng.uniform(-.1,.1),0,1)
        c=mix(mix(hexc(pal[0]),hexc(pal[1]),np.clip(t*2,0,1)),hexc(pal[2]),np.clip(t*2-1,0,1))
        c=mix(c,hexc(pal[3]),pore*.45)
        e=np.minimum(yy,ph-1-yy);h=.12*fine-.35*pore-.25*ring
        if gap: c=mix(c,hexc(pal[3])*.45,np.clip(1-e/2.2,0,1)*.9);h-=np.clip(1-e/4,0,1)*5
        out[i*ph:(i+1)*ph]=c;H[i*ph:(i+1)*ph]=h
    save(name,out);normal(name,H,ns)
wood('oak',['#d6a268','#b67e45','#8a5729','#4c2c14'],4,10)
wood('walnut',['#7d4a2a','#5c3019','#3c1c0e','#1d0c06'],2,60,gap=False)
wood('birch',['#ecd2a4','#dbb981','#c39a60','#8f6a3c'],1,90,W=512,gap=False,ns=.8)
# ---------- cloth, pages, paper plaster
W=512;yy,xx=np.mgrid[0:W,0:W]
we=np.sin(xx*2*np.pi/8)*(((yy//4)%2)*2-1)+np.sin(yy*2*np.pi/8)*(((xx//4)%2)*2-1)
n=noise(W,W,60,seed=3)
save('cloth',np.repeat((214+14*we+9*n)[...,None],3,2));normal('cloth',we*.5+n*.25,.8)
l=noise(W,W,2,200,seed=9,p=.5);save('pages',np.array([236,220,186])+l[...,None]*np.array([15,16,19]));normal('pages',l,.7)
n=noise(W,W,18,seed=12);save('plaster',np.repeat((226+7*n)[...,None],3,2));normal('plaster',n,.6)
# ---------- roads: u across 0..W, v along
def road_tin():
    w,h=512,1024;c=C(w,h,'#1d4a57')
    for j in range(0,h+8,8):
        for i in range(0,w+8,8): c.circ(i+(4 if (j//8)%2 else 0),j,2.0,'#2a5f6b')
    for x,s in((0,1),(w,-1)):
        X=lambda a:x+s*a
        c.rect(min(X(0),X(62)),0,62,h,'#efdcb4')
        n=16
        for k in range(n):
            y=k*h/n;q=h/n
            c.poly([(X(6),y+q*.5),(X(26),y+4),(X(46),y+q*.5),(X(26),y+q-4)],'#cf3f2b');c.circ(X(26),y+q*.5,7,'#efdcb4')
            c.circ(X(52),y,4.5,'#1d4a57')
        c.rect(min(X(62),X(68)),0,6,h,'#d99a26');c.rect(min(X(74),X(77)),0,3,h,'#efdcb4')
    for k in range(4):
        y=(k+.5)*h/4
        c.rr(w/2-9,y-74,18,148,9,'#efdcb4');c.star(w/2,y+128,24,'#d99a26',5);c.star(w/2,y+128,12,'#1d4a57',5)
    a=wear(c.arr(),21,1.5)
    # rubbed racing line
    x=np.linspace(-1,1,w);rub=np.exp(-((np.abs(x)-.33)/.13)**2)[None]*np.clip(.5+.3*noise(w,h,5,14,seed=33),0,1)
    a=mix(a,np.array([120,128,124],np.float32),rub*.22)
    save('road_tin',a);normal('road_tin',noise(w,h,5,seed=31)*1.0,.12)
def road_slat():
    w,h=512,1024;n=16;q=h//n;a=np.zeros((h,w,3),np.float32);H=np.zeros((h,w),np.float32)
    b=cv2.cvtColor(cv2.imread(O+'birch.png'),cv2.COLOR_BGR2RGB).astype(np.float32)
    yy=np.arange(q)[:,None]*np.ones((1,w))
    for k in range(n):
        y0=rng.integers(0,512-q);t=b[y0:y0+q].copy()*rng.uniform(.84,1.05)*np.array([1,rng.uniform(.96,1.0),rng.uniform(.88,1)])
        if k%8==3: t=mix(t,hexc('#c9402d'),np.full((q,w),.72))
        if k%8==7: t=mix(t,hexc('#1f6a6d'),np.full((q,w),.72))
        e=np.minimum(yy,q-1-yy);sh=np.clip((e-1)/6,0,1);t*=(.28+.72*sh)[...,None]
        a[k*q:(k+1)*q]=t;H[k*q:(k+1)*q]=np.clip(e/10,0,1)**.5*7
    c=C(w,h)
    for k in range(n):
        for x in(34,w-34): c.circ(x,(k+.5)*q,8,'#caa04a');c.circ(x-2,(k+.5)*q-2,3,'#fff0b8')
        for x in(34,w-34):c.poly([(x-5,(k+.5)*q+3),(x+5,(k+.5)*q-3)],'#5b3d12',2,False)
    a=a*(1-c.alpha()[...,None])+c.arr()
    save('road_slat',wear(a,5,.5,(110,80,50)));normal('road_slat',H,.35)
def road_blue():
    w,h=512,1024;c=C(w,h,'#23509a')
    for i in range(0,w,32): c.rect(i,0,1.2 if i%128 else 2.4,h,'#7fa8e0',.35)
    for i in range(0,h,32): c.rect(0,i,w,1.2 if i%128 else 2.4,'#7fa8e0',.35)
    L='#e8f1ff'
    def gear(x,y,r,n):
        c.star(x,y,r,'#23509a',n,.86);p=[]
        for i in range(n*4):
            a=i*2*math.pi/(n*4);q=r if (i%4)<2 else r*.84;p.append((x+q*math.cos(a),y+q*math.sin(a)))
        c.poly(p,L,2.2);c.circ(x,y,r*.6,L,1.6);c.circ(x,y,r*.18,L,2.2)
        for i in range(5):a=i*2*math.pi/5;c.poly([(x+r*.18*math.cos(a),y+r*.18*math.sin(a)),(x+r*.6*math.cos(a),y+r*.6*math.sin(a))],L,1.6,False)
    gear(150,190,84,18);gear(268,262,50,11)
    c.poly([(150,60),(150,330)],L,1,False,.7);c.poly([(30,190),(330,190)],L,1,False,.7)
    c.text('No. 7  MAINSPRING BARREL',330,150,17,L,'TeX Gyre Bonum');c.text('scale 1:1',360,176,14,L,'TeX Gyre Chorus')
    # spring spiral
    p=[(350+(6+t*4.3)*math.cos(t*1.0),560+(6+t*4.3)*math.sin(t*1.0)) for t in np.linspace(0,20,300)];c.poly(p,L,2.4,False)
    c.text('do NOT overwind',160,570,24,L,'TeX Gyre Chorus');c.poly([(236,572),(262,568)],L,2,False)
    # hare sketch
    k=c.c;c.col(L);k.move_to(90,880);k.curve_to(80,800,180,770,250,790);k.curve_to(300,740,370,720,400,730);k.curve_to(370,750,340,770,320,800);k.curve_to(380,810,410,850,400,880);k.close_path();c.stroke(2.6)
    for x in(140,350):c.circ(x,886,30,'#23509a');c.circ(x,886,30,L,2.6);c.circ(x,886,8,L,2)
    c.poly([(90,935),(400,935)],L,1.2,False);c.text('2 3/8 in.',245,950,15,L,'TeX Gyre Chorus')
    a=c.arr();cr=np.zeros((h,w),np.float32);yy,xx=np.mgrid[0:h,0:w]
    for (y0) in(0,512): cr+=np.exp(-((yy-y0-6*np.sin(xx*2*np.pi/w))/3.)**2)
    cr+=np.exp(-((xx-256)/3.)**2)
    a=a*(1+.05*noise(w,h,5,seed=77)[...,None]);a=mix(a,hexc('#b9cdf0'),cr*.3)
    for x,s in((0,1),(w,-1)): pass
    e=np.minimum(xx,w-1-xx);a=mix(a,hexc('#efe6cf'),(e<14)*1.)
    save('road_blue',a);normal('road_blue',noise(w,h,7,seed=78)*1.2+cr*4,.3)
def road_felt():
    w,h=512,1024;a=np.ones((h,w,3),np.float32)*hexc('#2f7a4a');n=noise(w,h,120,seed=41,p=.7);f=noise(w,h,6,seed=42)
    a*=(1+.10*n+.05*f)[...,None];c=C(w,h)
    for x in(30,w-30):
        for k in range(32): c.rr(x-4,k*32+5,8,20,4,'#f3e3bd')
    for k in range(2): # stitched chevrons
        for d in(0,46,92):
            y=k*512+210+d
            for s in(-1,1):
                for i in range(7): X=w/2+s*(14+i*24);Y=y+i*14;c.poly([(X,Y),(X+s*14,Y+8)],'#f0b63a',7,False)
    al=c.alpha();a=a*(1-al[...,None])+c.arr();save('road_felt',a);normal('road_felt',n*.8+cv2.GaussianBlur(al,(0,0),2)*7,.6)
def road_book():
    w,h=512,1024;we=np.tile(np.sin(np.mgrid[0:h,0:w][1]*2*np.pi/8)*(((np.mgrid[0:h,0:w][0]//4)%2)*2-1),(1,1))
    a=np.ones((h,w,3),np.float32)*hexc('#8e2430');a*=(1+.05*we+.05*noise(w,h,5,seed=52))[...,None];c=C(w,h);G='#dcae4e'
    for x,s in((0,1),(w,-1)):
        X=lambda a:x+s*a
        c.rect(min(X(26),X(32)),0,6,h,G);c.rect(min(X(84),X(87)),0,3,h,G)
        for k in range(8):
            y=(k+.5)*h/8
            p=[(X(58+18*math.sin(t*2*math.pi)),y-64+128*t) for t in np.linspace(0,1,30)];c.poly(p,G,3.4,False)
            for d in(-32,32): 
                sg=1 if d<0 else -1;c.circ(X(58-sg*2),y+d,7,G);c.poly([(X(58-sg*4),y+d-14),(X(58-sg*20),y+d),(X(58-sg*4),y+d+14)],G)
    for k in range(2):
        y=256+k*512
        c.star(w/2,y,60,G,8,.5);c.star(w/2,y,34,'#8e2430',8,.5);c.circ(w/2,y,9,G)
        for s in(-1,1): c.poly([(w/2-7,y+s*80),(w/2,y+s*150),(w/2+7,y+s*80)],G)
    al=c.alpha()*np.clip(1.05-.25*np.clip(noise(w,h,90,seed=5),0,3),.3,1);a=a*(1-al[...,None])+hexc(G)*al[...,None]*(1+.08*noise(w,h,30,seed=8)[...,None])
    save('road_book',a);normal('road_book',we*.4-cv2.GaussianBlur(al,(0,0),1.2)*3,.6)
def curb():
    w,h=128,512;c=C(w,h,'#f1dfb9')
    c.rect(0,0,w,h/2,'#cf3a28');c.rect(0,0,w,5,'#8d2318');c.rect(0,h/2-5,w,5,'#8d2318')
    for y in range(0,h,16):
        for x in range(0,w,16): c.circ(x+8*((y//16)%2),y,2.4,'#a52c1d' if y<h/2 else '#e2c691')
    save('curb',wear(c.arr(),61,1.2));normal('curb',noise(w,h,8,seed=6),.1)
def mat():
    W=1024;c=C(W,W,'#2c6b5c')
    for i in range(0,W,32):
        for f in(0,1): c.rect(*( (i,0,1.6,W) if f else (0,i,W,1.6)),'#a8cfae',.35 if i%128 else .8)
    a=c.arr()*(1+.04*noise(W,W,150,seed=71,p=.5)[...,None]);s=C(W,W);r=random.Random(3)
    for _ in range(90): x,y=r.random()*W,r.random()*W;t=r.random()*7;l=r.expovariate(1/70);s.poly([(x,y),(x+l*math.cos(t),y+l*math.sin(t))],'#10332b',1.1,False,.5)
    a=mix(a,hexc('#173f36'),s.alpha());save('mat',a);normal('mat',noise(W,W,200,seed=72,p=.4)*.5-s.alpha()*3,.6)
road_tin();road_slat();road_blue();road_felt();road_book();curb();mat()
# ---------- print atlas
items=[]
def add(name,w,h,fn,bg='#f3e4c0'):
    c=C(w,h,bg);fn(c);a=c.arr();a*=1+.03*noise(w if w%2==0 else w+1,h,4,seed=len(items))[:,:w,None];items.append((name,a))
def dial(c):
    w=c.w;m=w/2;c.rect(0,0,w,w,'#5c3019');c.circ(m,m,m-2,'#b8862f');c.circ(m,m,m-14,'#f7ecd0');c.circ(m,m,m-22,'#1b1b2b',3);c.circ(m,m,m-44,'#1b1b2b',2)
    for i in range(60):
        a=i*math.pi/30;r1=m-22;r2=m-(44 if i%5 else 50);c.poly([(m+r1*math.sin(a),m-r1*math.cos(a)),(m+r2*math.sin(a),m-r2*math.cos(a))],'#1b1b2b',2 if i%5 else 7,False)
    for i,t in enumerate(['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI']):
        a=i*math.pi/6;k=c.c;k.save();k.translate(m+(m-86)*math.sin(a),m-(m-86)*math.cos(a));k.rotate(a);c.text(t,0,0,54,'#1b1b2b','TeX Gyre Bonum',True);k.restore()
    c.text('Mainspring',m,m-84,34,'#c23a28');c.text('& DAUGHTER',m,m-54,15,'#1b1b2b','TeX Gyre Bonum')
    c.star(m,m+92,26,'#0f5c63',8,.5)
add('dial',512,512,dial)
T=[('THE PATIENT WATCHMAKER','A. Verge','#7c2a2a'),('SPRINGS & THEIR TEMPERS','Vol. III','#1e4d5c'),('MOTHS OF THE LOWER SHELF','I. Lumen','#3d5a34'),('A HARE\'S ALMANAC','1954','#6d4312'),('SMALL ENGINES','for Smaller Hands','#26304f'),('THE UNWOUND KING','a Tragedy','#5b2c4e'),('TIN, SOLDER & NERVE','M. Mainspring','#a34a26'),('NIGHT TRAINS','timetables','#20313a')]
for i,(t,s,col) in enumerate(T):
    def f(c,t=t,s=s,col=col,i=i):
        w,h=c.w,c.h;G='#e4b858'
        for x in(20,30,w-34,w-24): c.rect(x,0,4,h,G)
        for x in(60,w-60): c.star(x,h/2,20,G,[5,6,8,4][i%4],.5)
        c.text(t,w/2,h*.40,38,G,['TeX Gyre Bonum','Shrikhand','TeX Gyre Adventor','TeX Gyre Schola'][i%4],True,maxw=w-190);c.text(s,w/2,h*.76,20,G,'TeX Gyre Chorus')
    add('spine%d'%i,640,104,f,col)
def cover(c):
    w,h=c.w,c.h;G='#e4b858';c.rr(18,18,w-36,h-36,14,G,4);c.rr(30,30,w-60,h-60,8,G,2);c.star(w/2,h*.46,96,G,12,.6);c.circ(w/2,h*.46,48,'#1e4d5c');c.star(w/2,h*.46,38,G,5)
    c.text('Springs & Their Tempers',w/2,h*.14,40,G,maxw=w-90);c.text('VOL. III',w/2,h*.84,26,G,'TeX Gyre Bonum')
add('cover0',512,384,cover,'#1e4d5c')
for i,(n,col) in enumerate([('Vermilion','#d8412f'),('Duck Egg','#7fc0b6'),('Mustard','#e8a92e'),('Midnight','#26356b'),('Pistachio','#8fb35a'),('Rosehip','#e07a86')]):
    def f(c,n=n,col=col):
        w,h=c.w,c.h;c.rect(0,0,w,h*.24,col);c.rect(0,h*.80,w,h*.2,col);c.text('Mainspring Enamels',w/2,h*.13,24,'#fff5dc',maxw=w-30);c.text(n,w/2,h*.46,46,'#1b1b2b',maxw=w-40);c.text('ONE DROP IS PLENTY',w/2,h*.69,14,'#1b1b2b','TeX Gyre Bonum');c.text('30 ml',w/2,h*.9,17,'#fff5dc','TeX Gyre Bonum',True)
    add('paint%d'%i,320,176,f)
for i,(l,col) in enumerate(zip('WINDUP',['#d8412f','#0f5c63','#e8a92e','#3d5a34','#26356b','#c0563a'])):
    def f(c,l=l,col=col): c.rr(8,8,112,112,14,col);c.rr(18,18,92,92,8,'#f3e4c0',3);c.text(l,64,66,78,'#f3e4c0','TeX Gyre Bonum',True)
    add('blk%d'%i,128,128,f,'#e3c088')
def card(sym,num,col):
    def f(c):
        w,h=c.w,c.h;c.rr(6,6,w-12,h-12,8,col,2.5);c.text(num,24,32,34,col,'TeX Gyre Bonum',True);c.text(num,w-24,h-32,34,col,'TeX Gyre Bonum',True)
        if sym=='key':
            c.circ(w/2-22,h*.36,20,col,9);c.circ(w/2+22,h*.36,20,col,9);c.rect(w/2-6,h*.40,12,h*.3,col);c.rect(w/2-18,h*.64,36,9,col)
        else: c.star(w/2,h/2,46,col,12,.75);c.circ(w/2,h/2,14,'#f3e4c0')
    return f
add('card0',192,272,card('key','K','#c23a28'));add('card1',192,272,card('gear','7','#1b1b2b'));add('card2',192,272,card('gear','A','#c23a28'))
def cback(c):
    c.rr(10,10,c.w-20,c.h-20,8,'#0f5c63')
    for y in range(22,c.h-14,20):
        for x in range(22,c.w-14,20): c.star(x+4,y+4,8,'#f3e4c0',4,.35)
add('cardb',192,272,cback)
def match(c):
    w,h=c.w,c.h;c.rr(10,10,w-20,h-20,10,'#1b2a4a');c.star(w*.24,h*.5,58,'#e8a92e',12,.55);c.circ(w*.24,h*.5,22,'#d8412f');c.text('Lucky Spark',w*.63,h*.40,44,'#e8a92e',maxw=w*.6);c.text('SAFETY MATCHES',w*.63,h*.66,17,'#f3e4c0','TeX Gyre Bonum',True)
add('match',400,208,match,'#d8412f')
def banner(c):
    w,h=c.w,c.h;c.rect(0,0,w,h,'#cf3a28');c.rr(10,10,w-20,h-20,16,'#f3dfb0',5)
    for s in(0,1):
        for i in range(5):
            for j in range(4):
                if (i+j)%2: c.rect((26+i*26) if s==0 else w-52-i*26,28+j*26,26,26,'#f3dfb0')
    c.text('Mainspring Grand Prix',w/2,h*.44,70,'#f3dfb0',maxw=w-360);c.text('THREE LAPS  ·  WIND WITH CARE',w/2,h*.80,20,'#f0b63a','TeX Gyre Bonum',True)
add('banner',1024,160,banner)
def glue(c): c.rect(0,0,c.w,34,'#d8412f');c.text('GRIP',c.w/2,86,70,'#d8412f');c.text('hoof & horn glue',c.w/2,136,24,'#1b1b2b','TeX Gyre Chorus');c.rect(0,c.h-24,c.w,24,'#d8412f')
add('glue',256,200,glue)
def tin(c):
    w,h=c.w,c.h;c.rect(0,0,w,h,'#0f5c63')
    for i in range(24): c.star(i*w/24+10,18,9,'#e8a92e');c.star(i*w/24+10,h-18,9,'#e8a92e')
    for k in(0,1): c.text('Clockwork Biscuits',w*(.25+.5*k),h*.44,50,'#f3e4c0',maxw=w*.42);c.text('GO STALE IN SEVEN DAYS',w*(.25+.5*k),h*.68,16,'#e8a92e','TeX Gyre Bonum',True)
add('biscuit',1024,224,tin)
def ruler(c):
    w,h=c.w,c.h
    for i in range(101):
        l=30 if i%10==0 else 20 if i%5==0 else 12;c.rect(6+i*(w-12)/100,0,2,l,'#1b1b2b')
        if i%10==0 and 0<i<100: c.text(str(i//10),6+i*(w-12)/100,44,22,'#1b1b2b','TeX Gyre Adventor')
add('ruler',1024,64,ruler,'#e9c988')
def moon(c):
    w,h=c.w,c.h;g=cairo.LinearGradient(0,0,0,h)
    for p,col in((0,'#0b1636'),(.6,'#1d3a72'),(1,'#5b7fb8')): g.add_color_stop_rgb(p,*(hexc(col)/255))
    c.c.set_source(g);c.c.paint();r=random.Random(5)
    for _ in range(140): c.circ(r.random()*w,r.random()*h*.7,r.choice([.8,1.1,1.7]),'#ffffff',a=r.uniform(.4,1))
    mx,my=w*.66,h*.27
    for q in range(12): c.circ(mx,my,60+q*14,'#a8c4ff',a=.03)
    c.circ(mx,my,56,'#fbf6df');[c.circ(mx+a,my+b,q,'#d9d6c4') for a,b,q in((-18,-12,12),(14,16,16),(20,-20,7),(-24,20,8))]
    for lay,(y0,col,rf,sn,lit) in enumerate(((.69,'#2b4a80','#3a5c96','#a9c4ea',.35),(.79,'#1b315c','#27427a','#cddcf4',.6),(.91,'#0f1d3c','#182c55','#eef3ff',.75))):
        x=-30-lay*40
        while x<w:
            bw=r.uniform(120,190)*(1+lay*.12);y=h*(y0+r.uniform(-.025,.02));rh=r.uniform(50,84)
            c.rect(x+bw*.68,y-rh*.95,17,rh*.8,col);c.rr(x+bw*.68-3,y-rh*.95-9,23,12,5,sn)
            c.rect(x+6,y,bw-12,h,col);c.poly([(x-8,y+4),(x+bw/2,y-rh),(x+bw+8,y+4)],rf)
            k=c.c;k.new_path();k.move_to(x-10,y+5);k.line_to(x+bw/2,y-rh-7);k.line_to(x+bw+10,y+5)
            n=7
            for i in range(n+1):
                q=1-i/n;px=x+bw*q;top=y-rh*(1-abs(2*q-1));k.line_to(px,top+18+7*math.sin(i*2.4+x))
            k.close_path();c.col(sn);k.fill()
            for i in range(int(bw//38)):
                if r.random()<lit: X=x+20+i*38;c.rr(X,y+20,17,24,3,'#ffc75e');c.rect(X+7.5,y+20,2,24,col);c.rect(X,y+31,17,2,col);c.rect(X-2,y+43,21,4,sn)
            x+=bw+r.uniform(-14,6)
add('sky',768,768,moon)
def fact(c):
    w,h=c.w,c.h;c.rr(14,14,w-28,h-28,4,'#c23a28',4);c.text('Overwound',w/2,h*.2,74,'#c23a28',maxw=w-80);k=c.c
    c.circ(w/2-52,h*.45,46,'#0f5c63',20);c.circ(w/2+52,h*.45,46,'#0f5c63',20);c.rect(w/2-13,h*.5,26,h*.26,'#0f5c63');c.rect(w/2-40,h*.70,80,20,'#0f5c63')
    c.text('TIN TOYS THAT RACE',w/2,h*.84,22,'#1b1b2b','TeX Gyre Bonum',True);c.text('Mainspring & Daughter, est. 1931',w/2,h*.91,22,'#1b1b2b','TeX Gyre Chorus')
add('poster',384,512,fact)
def fall(c):
    w,h=c.w,c.h;c.rr(10,8,w-20,h-16,10,'#e4b858',3);c.text('Mainspring & Daughter',w/2,h*.44,60,'#e4b858',maxw=w*.6);c.text('TOYMAKERS AND PIANO DOCTORS',w/2,h*.84,13,'#e4b858','TeX Gyre Bonum',True)
    for s in(1,-1): c.star(w/2+s*w*.40,h/2,30,'#e4b858',8,.5)
add('fall',1024,112,fall,'#240f08')
def tool(c):
    w,h=c.w,c.h;c.rr(8,8,w-16,h-16,6,'#0f5c63',4);c.text('No. 9',w/2,h*.3,40,'#c23a28');c.text('ASSORTED',w/2,h*.56,18,'#1b1b2b','TeX Gyre Bonum',True);c.text('small regrets',w/2,h*.78,26,'#1b1b2b','TeX Gyre Chorus')
add('box',224,160,tool)
def flat(col): return lambda c:None
sk=[a for n,a in items if n=='sky'][0];save('sky',sk);items=[i for i in items if i[0]!='sky']
S=2048;at=np.zeros((S,S,3),np.float32)+230;x=y=rh=0;R={}
for n,a in sorted(items,key=lambda i:-i[1].shape[0]):
    h,w=a.shape[:2]
    if x+w+8>S: x=0;y+=rh+8;rh=0
    pad=cv2.copyMakeBorder(a,4,4,4,4,cv2.BORDER_REPLICATE);at[y:y+h+8,x:x+w+8]=pad[:min(h+8,S-y)];R[n]=[x+4,y+4,w,h];x+=w+8;rh=max(rh,h)
print('atlas used to',y+rh);save('print',at);json.dump(dict(size=S,rects=R),open(O+'print.json','w'))
