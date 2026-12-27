import numpy as np, cv2, cairocffi as cairo, math, json, random
O='../tex/'; rng=np.random.default_rng(4); random.seed(4)
def noise(w,h,fx,fy=None,seed=0,p=1.0):
    """tileable anisotropic noise, fx,fy=cutoff cycles"""
    r=np.random.default_rng(seed);fy=fy or fx
    F=np.fft.rfft2(r.standard_normal((h,w)));ky=np.fft.fftfreq(h)*h;kx=np.fft.rfftfreq(w)*w
    k=np.sqrt((kx[None]/fx)**2+(ky[:,None]/fy)**2);F*=np.where(k>0,1/(1+k**2)**p,0)
    n=np.fft.irfft2(F,(h,w));n/=n.std();return n.astype(np.float32)
def hexc(h): h=h.lstrip('#');return np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)
def save(n,rgb,q=88): cv2.imwrite(O+n+'.png',cv2.cvtColor(np.clip(rgb,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR))
def normal(n,h,s):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s
    z=np.ones_like(h);l=np.sqrt(dx*dx+dy*dy+1);save(n+'_n',np.stack([-dx/l,dy/l,z/l],-1)*127.5+127.5)
def mix(a,b,t): t=np.asarray(t)[...,None];return a*(1-t)+b*t
class C:
    def __init__(s,w,h,bg=None):
        s.w,s.h=w,h;s.s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h);s.c=cairo.Context(s.s)
        if bg: s.col(bg);s.c.paint()
    def col(s,h,a=1): r,g,b=hexc(h)/255;s.c.set_source_rgba(r,g,b,a)
    def arr(s): return np.frombuffer(s.s.get_data(),np.uint8).reshape(s.h,s.w,4)[...,2::-1].astype(np.float32).copy()
    def alpha(s): return np.frombuffer(s.s.get_data(),np.uint8).reshape(s.h,s.w,4)[...,3].astype(np.float32)/255
    def rect(s,x,y,w,h,c,a=1): s.col(c,a);s.c.rectangle(x,y,w,h);s.c.fill()
    def rr(s,x,y,w,h,r,c=None,lw=0):
        k=s.c;k.new_sub_path();k.arc(x+w-r,y+r,r,-math.pi/2,0);k.arc(x+w-r,y+h-r,r,0,math.pi/2);k.arc(x+r,y+h-r,r,math.pi/2,math.pi);k.arc(x+r,y+r,r,math.pi,1.5*math.pi);k.close_path()
        if c: s.col(c); (s.stroke(lw) if lw else k.fill())
    def stroke(s,lw): s.c.set_line_width(lw);s.c.stroke()
    def circ(s,x,y,r,c,lw=0,a=1): s.c.new_path();s.c.arc(x,y,r,0,7);s.col(c,a);(s.stroke(lw) if lw else s.c.fill())
    def star(s,x,y,r,c,n=5,k=.45,rot=0):
        s.c.new_path()
        for i in range(2*n):
            a=rot-math.pi/2+i*math.pi/n;q=r if i%2==0 else r*k;s.c.line_to(x+q*math.cos(a),y+q*math.sin(a))
        s.c.close_path();s.col(c);s.c.fill()
    def text(s,t,x,y,size,c,font='Shrikhand',bold=False,al='c',maxw=None):
        k=s.c;k.select_font_face(font,0,1 if bold else 0);k.set_font_size(size);e=k.text_extents(t)
        if maxw and e[2]>maxw: size*=maxw/e[2];k.set_font_size(size);e=k.text_extents(t)
        X=x-(e[0]+e[2]/2 if al=='c' else 0);k.move_to(X,y-(e[1]+e[3]/2));s.col(c);k.show_text(t)
    def poly(s,pts,c=None,lw=0,close=True,a=1):
        s.c.new_path();[s.c.line_to(*p) for p in pts]
        if close: s.c.close_path()
        s.col(c,a);s.stroke(lw) if lw else s.c.fill()
def wear(rgb,seed,amt=1.0,tin=(168,160,148)):
    """litho ageing: grime, fine scratches down to tin"""
    h,w=rgb.shape[:2];g=noise(w,h,6,seed=seed,p=1.2);rgb=rgb*(1+.045*g[...,None]*amt)
    c=C(w,h)
    r=random.Random(seed)
    for _ in range(int(70*amt*w*h/5e5)):
        x,y=r.random()*w,r.random()*h;a=r.gauss(math.pi/2,.5);l=r.expovariate(1/22)+4
        c.poly([(x,y),(x+l*math.cos(a),y+l*math.sin(a))],'#ffffff',r.choice([.7,.9,1.3]),False,r.uniform(.12,.55))
    return mix(rgb,np.array(tin,np.float32),c.alpha()*.8)
