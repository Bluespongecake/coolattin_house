"""look.py -- views.json name...: quick Cycles stills of out/house.blend from inside (visual checks only)"""
import bpy,sys,json,math
from mathutils import Vector
S=(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/');a=sys.argv[sys.argv.index('--')+1:];SH=json.load(open(a[0]))
bpy.ops.wm.open_mainfile(filepath=S+'out/house.blend');sc=bpy.context.scene
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.85,.93,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=2.2
sc.render.engine='CYCLES';pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices()
for d in pr.devices: d.use=d.type!='CPU'
sc.cycles.device='GPU';sc.cycles.samples=96;sc.cycles.use_denoising=True;sc.cycles.max_bounces=8;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));sc.collection.objects.link(sun);sun.data.energy=5;sun.data.angle=.02;sun.rotation_euler=Vector((.35,.75,-.55)).to_track_quat('-Z','Y').to_euler()
for o in bpy.data.objects:
    if 'Glass' in o.name: o.hide_render=True
for n in a[1:]:
    s=SH[n];c=bpy.data.objects.new(n,bpy.data.cameras.new(n));sc.collection.objects.link(c);c.data.clip_start=.03;c.location=s['pos'];c.rotation_euler=(Vector(s['to'])-Vector(s['pos'])).to_track_quat('-Z','Y').to_euler();c.data.sensor_fit='HORIZONTAL';c.data.angle=math.radians(s.get('fov',75));sc.render.resolution_x,sc.render.resolution_y=s.get('res',[1200,760]);sc.view_settings.exposure=s.get('ev',.6)
    L=bpy.data.objects.new('L',bpy.data.lights.new('L','POINT'));L.data.energy=s.get('light',60);L.data.shadow_soft_size=.6;L.location=Vector(s['pos'])+Vector((0,0,.8));sc.collection.objects.link(L)
    sc.camera=c;sc.render.filepath=S+f'ren/{n}.jpg';sc.render.image_settings.file_format='JPEG';bpy.ops.render.render(write_still=True);bpy.data.objects.remove(L)
