import sys;sys.argv=['x','none']
from bake import *
import cars,cv2
OUT='../public/assets/'
def exp(objs,fn):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.hide_set(False);o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=fn,use_selection=True,export_format='GLB',export_image_format='NONE',export_texcoords=True,export_normals=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_apply=False,export_animations=False,export_skins=False,export_yup=True,export_materials='EXPORT')
M,obs=make()
bpy.data.objects.remove(obs.pop('tmp'))
for o in obs.values():
    me=o.data;me.color_attributes.active_color=me.color_attributes['Col'];me.color_attributes.render_color_index=0
exp(list(obs.values()),'../out/world_raw.glb')
# dynamic brass
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
cm=cars.carmats();D=[]
for i,(x,y,z,r,n,s) in enumerate(DYN['gears']):
    m=MB();gear(m,r,n,.7,'metal',BR if i%2 else '#c98f35',T(ry=pi/2));lathe(m,[(r*.16,0),(r*.15,.5),(.001,.6)],16,'metal',ST,T(-.35,0,0,ry=-pi/2));D.append(m.obj('gear%d'%i,cm,32))
m=MB();tube(m,[(0,0,0),(0,0,-16.4)],.22,10,'metal',ST);lathe(m,[(.001,-.55),(1.5,-.5),(1.95,-.2),(2.0,0),(1.95,.2),(1.5,.5),(.001,.55)],44,'metal',BR,T(0,0,-18.4,ry=pi/2));lathe(m,[(1.2,.0),(1.15,.62),(.9,.66),(.001,.60)],36,'gloss',RD,T(0,0,-18.4,ry=pi/2));lathe(m,[(1.2,.0),(1.15,.62),(.9,.66),(.001,.60)],36,'gloss',RD,T(0,0,-18.4,ry=-pi/2));lathe(m,[(.001,-.9),(.5,-.8),(.5,.8),(.001,.9)],16,'metal',BR,T(ry=pi/2));D.append(m.obj('pend',cm,32))
m=MB();gear(m,.72,12,.22,'metal','#f0b840',None,hole=.2,spokes=0);lathe(m,[(.34,-.14),(.40,-.10),(.40,.10),(.34,.14)],20,'metal','#ffd777');D.append(m.obj('cog',cm,32))
json.dump(DYN,open(OUT+'dyn.json','w'))
allp=[]
for n in cars.NAMES:
    r,parts=cars.build(n,cm);allp+=[r]+parts
for o in allp+D:
    if o.type=='MESH': o.data.color_attributes.active_color=o.data.color_attributes['Col']
exp(allp+D,'../out/cars_raw.glb')
# contact shadows
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=160
w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=3.2
for o in D: o.hide_render=True
pm=MB();pm.add([(-3,-2.2,0),(3,-2.2,0),(3,2.2,0),(-3,2.2,0)],[[0,1,2,3]],'plain','#ffffff',[[(0,0),(1,0),(1,1),(0,1)]]);pl=pm.obj('pl',cm)
sheetim=[]
for n in cars.NAMES:
    for o in allp: o.hide_render=not o.name.startswith(n)
    im=bpy.data.images.new('ao'+n,192,140,float_buffer=True);nt=cm['plain'].node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=im;nt.nodes.active=t
    bpy.ops.object.select_all(action='DESELECT');pl.select_set(True);bpy.context.view_layer.objects.active=pl;bpy.ops.object.bake(type='AO',margin=0)
    a=np.empty(192*140*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(140,192,4)[::-1,:,0];sheetim.append(cv2.GaussianBlur(a,(0,0),1.3))
s=np.clip(1-np.vstack(sheetim),0,1);print('ao',s.max(),s.mean())
# fade to zero at the borders
yy,xx=np.mgrid[0:140,0:192];f=np.clip(np.minimum(np.minimum(xx,191-xx),np.minimum(yy,139-yy))/16,0,1);s*=np.vstack([f]*4)
cv2.imwrite(OUT+'shadow.png',(np.clip(s*1.1,0,1)*255).astype(np.uint8))
