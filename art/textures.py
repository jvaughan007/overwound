"""encode textures + lightmaps to webp for the web build"""
import numpy as np,cv2,json,os
T='../tex/';O='../public/assets/'
def w(n,im,q): cv2.imwrite(O+n+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])
for f in sorted(os.listdir(T)):
    if f.endswith('.png'):
        im=cv2.imread(T+f);n=f[:-4]
        if n=='print': im=im[:1624]
        if n.endswith('_n'): im=cv2.resize(im,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);w(n,im,82)
        else: w(n,im,90 if n.startswith(('print','car')) else 84)
meta={}
def comp(a):
    l=a.max(2,keepdims=True);k=np.where(l>5,(5+(l-5)/(1+(l-5)/9))/np.maximum(l,1e-6),1);return a*k
for k,q in(('road',90),('desk',88),('props',88),('room',88)):
    a=np.load(f'../out/lm_{k}.npy')
    if k=='road': # carry light across the start seam
        x=int(12+(944.0-5*((2048-24)/12))*12);a[1000:1200,x:x+60]=a[1000:1200,x-3:x-2]
    a=comp(np.maximum(a,0));s=float(np.percentile(a.max(2),99.7)) if k!='room' else float(np.percentile(a.max(2),99.5));s=min(s,60)
    e=np.clip(a/s,0,1);e=np.where(e<=.0031308,12.92*e,1.055*e**(1/2.4)-.055)*255+np.random.default_rng(1).random(a.shape)-.5
    w('lm_'+k,np.clip(e,0,255).astype(np.uint8)[...,::-1],q);meta[k]=s
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import bpy
im=bpy.data.images.load(os.path.abspath('../out/pano.exr'));W,H=im.size;a=np.empty(W*H*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(H,W,4)[::-1,:,:3].copy()
b=cv2.resize(a,(512,256),interpolation=cv2.INTER_AREA);b=np.minimum(b,400);cv2.imwrite(O+'env.hdr',b[...,::-1]);meta['envUp']=[float(x) for x in b[:128].mean((0,1))]
# light arriving on the road, per track sample
import sys;sys.argv=['x','none']
from bake import N,TP,PPU,RW,RH,perrow
r=comp(np.load('../out/lm_road.npy'));L=[]
for i in range(N):
    row=int(min(i//perrow,5));x=int(12+(i-row*perrow)*PPU);y=int(row*RH+RH/2);L.append(r[y-34:y+34,max(0,x-10):x+10].mean((0,1)))
L=np.array(L);k=np.hanning(9);k/=k.sum();L=np.stack([np.convolve(np.r_[L[-4:,c],L[:,c],L[:4,c]],k,'valid') for c in range(3)],1)
meta['light']=[[round(float(v),3) for v in q] for q in L];json.dump(meta,open(O+'light.json','w'));print({k:v for k,v in meta.items() if k!='light'});print('L range',L.min(0),L.max(0),L.mean(0))
