import numpy as np, json
# x,y,z,halfwidth   (blender coords, z up)
P=[(-60,-56,0,6),(0,-56,0,6),(52,-56,0,6),(90,-53,0,6),(112,-38,0,6),(114,-14,0,5.6),(103,4,1.2,5.4),(103,22,5.5,5.2),(108,38,10,5.2),
(98,51,12,5.2),(76,54,12,5.2),(42,54,12,5.2),(10,54,12.2,5.2),(-14,54,0,6.2),(-40,53,0,6),(-66,49,0,5.4),(-92,42,0,5.6),(-110,24,0,5.8),(-106,2,0,5.8),
(-86,-8,0,5.6),(-62,0,0,5.6),(-40,13,0,5.6),(-14,15,2,5.6),(12,9,7,5.6),(34,13,8,5.8),(53,8,8,6),(56,-11,8,6),(36,-22,6.5,5.8),(6,-23,1.2,5.8),(-34,-20,0,5.8),(-70,-27,0,5.8),
(-94,-27,0,6),(-108,-32,0,6),(-114,-42,0,6),(-108,-52,0,6),(-94,-57,0,6),(-78,-57,0,6)]
JX=2.0   # piano end lip x
def build(step=1.0):
    p=np.array(P,float); n=len(p)
    out=[]
    for i in range(n):
        a,b,c,d=p[(i-1)%n],p[i],p[(i+1)%n],p[(i+2)%n]
        al=.5
        t0=0;t1=t0+np.linalg.norm(b[:2]-a[:2])**al;t2=t1+np.linalg.norm(c[:2]-b[:2])**al;t3=t2+np.linalg.norm(d[:2]-c[:2])**al
        for t in np.linspace(t1,t2,80,endpoint=False):
            A1=(t1-t)/(t1-t0)*a+(t-t0)/(t1-t0)*b;A2=(t2-t)/(t2-t1)*b+(t-t1)/(t2-t1)*c;A3=(t3-t)/(t3-t2)*c+(t-t2)/(t3-t2)*d
            B1=(t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2;B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3
            C=(t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2
            lin=(t-t1)/(t2-t1);s=lin*lin*(3-2*lin);C[2]=b[2]+(c[2]-b[2])*s;C[3]=b[3]+(c[3]-b[3])*s
            out.append(C)
    o=np.array(out)
    def resamp(o):
        q=np.vstack([o,o[:1]]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]
        N=int(round(d[-1]/step));u=np.linspace(0,d[-1],N,endpoint=False)
        return np.stack([np.interp(u,d,q[:,k]) for k in range(4)],1)
    o=resamp(o)
    k=np.hanning(13);k/=k.sum()
    for c in range(3):
        o[:,c]=np.convolve(np.r_[o[-6:,c],o[:,c],o[:6,c]],k,'valid')
    o=resamp(o); N=len(o)
    x,y=o[:,0],o[:,1]
    # hard jump
    back=(y>40)
    lip=back&(x>JX)&(x<=JX+16); o[lip,2]=12+1.6*((JX+16-x[lip])/16)**2
    k1=back&(x>JX+16)&(x<92); o[k1,2]=12
    bk=(y>-34)&(y<24)&(x>-26)&(x<72); f=np.clip((x+24)/40,0,1); o[bk,2]=(8*f*f*(3-2*f))[bk]
    low=back&(x<=JX)&(x>-40); o[low,2]=0
    # start index at x=-20 on front straight
    s=np.argmin(np.hypot(x+18,y+56)); o=np.roll(o,-s,0)
    t=np.roll(o,-1,0)-np.roll(o,1,0);t[:,2]=0;t=t[:,:2]/np.linalg.norm(t[:,:2],axis=1)[:,None]
    left=np.stack([-t[:,1],t[:,0]],1)
    h=np.arctan2(t[:,1],t[:,0]);dh=np.angle(np.exp(1j*(np.roll(h,-3)-np.roll(h,3))))/6
    surf=[]
    for a in o:
        X,Y,Z=a[:3]
        if Y>40 and JX<X<92: s='keys'
        elif (X>95 or (X>=92 and Y>40)) and Y>0 : s='slat'
        elif Y>40 and X<=JX and X>-46: s='felt'
        elif Y>-5 and -20<X<70 : s='slat' if X<17 else 'book'
        elif -34<Y<-5 and -18<X<70: s='book' if X>17 else 'slat'
        elif Y>-18 and X<0: s='blue'
        else: s='tin'
        surf.append(s)
    return dict(p=o,t=t,left=left,curv=dh,surf=surf,N=N)
if __name__=='__main__':
    T=build();print(T['N'],'minR',1/np.abs(T['curv']).max())
    import cv2
    im=np.full((800,1360,3),240,np.uint8);S=5;f=lambda x,y:(int((x+136)*S),int((80-y)*S))
    cv2.rectangle(im,f(-130,75),f(130,-75),(150,190,220),-1)
    C=dict(keys=(250,250,250),slat=(60,120,180),felt=(60,140,60),book=(60,60,170),blue=(180,90,30),tin=(60,60,60))
    for i in range(T['N']):
        o=T['p'][i];l=T['left'][i]*o[3];cv2.line(im,f(o[0]+l[0],o[1]+l[1]),f(o[0]-l[0],o[1]-l[1]),C[T['surf'][i]],6)
        if i%50==0: cv2.putText(im,f"{i} z{o[2]:.0f} R{min(999,1/abs(T['curv'][i]+1e-6)):.0f}",f(o[0],o[1]),0,.4,(0,0,255),1)
    cv2.imwrite('../out/track.png',im)
