import sys,time,os;sys.argv=[sys.argv[0]]+sys.argv[1:]
from world import *
import world as W, cv2
ONLY=sys.argv[1].split(',');SC=float(sys.argv[2]) if len(sys.argv)>2 else 1
PPU=12;RW=2048;ROWS=6;HALF=8.0;RH=200;perrow=(RW-24)/PPU
SIZE=dict(road=(2048,1200),desk=(2048,1200),props=(2048,2048),room=(1024,1024))
SPP=dict(road=72,desk=64,props=80,room=64)
P2=TP[:,:2]
def roaduv(me):
    n=len(me.vertices);co=np.empty(n*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    s=np.empty(n);l=np.empty(n)
    for a in range(0,n,4000):
        c=co[a:a+4000];d=np.hypot(c[:,None,0]-P2[None,:,0],c[:,None,1]-P2[None,:,1])
        # avoid wrong level near jump: fine (planar)
        i=d.argmin(1);v=c[:,:2]-P2[i];s[a:a+4000]=i+np.clip((v*TT[i]).sum(1),-.6,.6);l[a:a+4000]=(v*TL[i]).sum(1)
    li=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',li);uv=np.empty((len(li),2))
    for p in me.polygons:
        q=li[p.loop_start:p.loop_start+p.loop_total];S=s[q]%N
        if S.max()-S.min()>N/2: S[S<N/2]+=N
        r=int(min(S.min(),N-1e-3)//perrow);r=min(r,ROWS-1)
        uv[p.loop_start:p.loop_start+p.loop_total,0]=(12+(S-r*perrow)*PPU)/RW
        uv[p.loop_start:p.loop_start+p.loop_total,1]=1-(r*RH+RH/2-np.clip(l[q],-HALF,HALF)*PPU)/1200
    return uv
def seg(m2):
    pass
def make():
    reset();M=mats();G['props'].join(KEYS)
    # temp ribbon over keys
    tk=MB();idx=[j for j in range(N) if SF[j]=='keys'];V=[]
    for j in idx: V+=[(TP[j][0],TP[j][1]+6.5,TP[j][2]+RZ+.12),(TP[j][0],TP[j][1]-6.5,TP[j][2]+RZ+.12)]
    tk.add(V,[[2*i,2*i+2,2*i+3,2*i+1] for i in range(len(idx)-1)],'plain','#cccccc')
    obs={}
    for k,m in list(G.items())+[('tmp',tk)]:
        if m.f:
            o=m.obj('W_'+k,M,32);obs[k]=o;l2=o.data.uv_layers.new(name='UV2')
            if k in('road','tmp'): l2.data.foreach_set('uv',roaduv(o.data).ravel())
            elif k in('desk','decal'):
                co=np.array([o.data.vertices[l.vertex_index].co[:2] for l in o.data.loops]);l2.data.foreach_set('uv',np.stack([co[:,0]/264+.5,co[:,1]/154+.5],1).ravel())
            elif k in('props','room'):
                o.data.uv_layers.active=l2;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
                bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');t=time.time()
                bpy.ops.uv.smart_project(angle_limit=math.radians(70),island_margin=.0008,area_weight=.3,margin_method='FRACTION' if 0 else 'SCALED');bpy.ops.object.mode_set(mode='OBJECT');print('uv',k,time.time()-t,flush=True)
    return M,obs
def denoise(a):
    import oidn
    a=np.ascontiguousarray(a.astype(np.float32));out=np.zeros_like(a)
    d=oidn.NewDevice();oidn.CommitDevice(d);f=oidn.NewFilter(d,'RT' if 0 else 'RTLightmap');oidn.SetSharedFilterImage(f,'color',a,oidn.FORMAT_FLOAT3,a.shape[1],a.shape[0]);oidn.SetSharedFilterImage(f,'output',out,oidn.FORMAT_FLOAT3,a.shape[1],a.shape[0]);oidn.CommitFilter(f);oidn.ExecuteFilter(f);print('oidn',oidn.GetDeviceError(d));return out
if __name__=='__main__':
    M,obs=make();lights();sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.use_denoising=False
    for k in('glass','glow','decal'): obs[k].hide_render=True
    if 'pano' in ONLY:
        for k in('glow','decal'): obs[k].hide_render=False
        obs['tmp'].hide_render=True
        cd=bpy.data.cameras.new('c');cd.type='PANO';cd.panorama_type='EQUIRECTANGULAR';co=bpy.data.objects.new('c',cd);sc.collection.objects.link(co);sc.camera=co;co.location=(0,-2,15);co.rotation_euler=(pi/2,0,-pi/2)
        sc.render.resolution_x=1024;sc.render.resolution_y=512;sc.cycles.samples=128;sc.cycles.use_denoising=True;sc.render.image_settings.file_format='OPEN_EXR';sc.render.filepath='../out/pano.exr';bpy.ops.render.render(write_still=True);sys.exit()
    for m in M.values():
        b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Metallic'].default_value=0;b.inputs['Coat Weight'].default_value=0
        for l in list(b.inputs['Normal'].links): m.node_tree.links.remove(l)
    sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=4;sc.cycles.glossy_bounces=1;sc.cycles.caustics_reflective=False;sc.cycles.sample_clamp_indirect=30
    for k in ONLY:
        w,h=[int(q*SC) for q in SIZE[k]];im=bpy.data.images.new('lm_'+k,w,h,float_buffer=True,alpha=True)
        sc.cycles.samples=int(SPP[k]*(SC if SC<1 else 1));t=time.time()
        targets=[obs[k]]+([obs['tmp']] if k=='road' else [])
        for m in M.values():
            nt=m.node_tree;n=nt.nodes.get('BK') or nt.nodes.new('ShaderNodeTexImage');n.name='BK';n.image=im;nt.nodes.active=n
        for i,o in enumerate(targets):
            obs['tmp'].hide_render=(o is not obs['tmp'])
            o.data.uv_layers.active=o.data.uv_layers['UV2'];bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
            bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=5,margin_type='EXTEND',use_clear=(i==0),uv_layer='UV2')
        a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(h,w,4)[::-1,:,:3].copy();np.save(f'../out/raw_{k}.npy',a);print('BAKED',k,w,h,time.time()-t,'max',a.max(),'p99',np.percentile(a,99),flush=True)
        try: d=denoise(a)
        except Exception as e: print('dn',e);d=a
        np.save(f'../out/lm_{k}.npy',d)
