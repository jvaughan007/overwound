"""renders the app icon"""
import sys;from cars import *
reset();M=carmats();sc=bpy.context.scene
root,_=build('hare',M);root.rotation_euler=(0,0,-.62)
m=MB();box(m,900,900,.1,'plain','#0f5c63',T(0,0,-.1));m.obj('floor',M)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.10,.34,.36,1);b.inputs[1].default_value=.9
for loc,e,s,c in(((-5,-6,8),1500,3,(1,.84,.64)),((7,3,6),500,3,(.7,.85,1)),((2,-7,2),180,2,(1,.8,.6))):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=s;l.color=c;o=bpy.data.objects.new('l',l);o.location=loc;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
cd=bpy.data.cameras.new('c');cd.lens=92;co=bpy.data.objects.new('c',cd);co.location=(.35,-8.4,3.6);co.rotation_euler=(Vector((.10,0,.80))-co.location).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(co);sc.camera=co
sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.use_denoising=True;sc.render.resolution_x=sc.render.resolution_y=512;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.render.filepath='../out/icon.png';bpy.ops.render.render(write_still=True)
