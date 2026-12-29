import bpy,sys,json,math
from mathutils import Vector,Matrix
S=(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/')
a=sys.argv[sys.argv.index('--')+1:]          # shots.json name...
bpy.ops.wm.open_mainfile(filepath=S+'out/house.blend');sc=bpy.context.scene
SH=json.load(open(S+'work/'+a[0]))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;n=w.node_tree;e=n.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(S+'tex/sky.hdr');n.links.new(e.outputs[0],n.nodes['Background'].inputs[0]);n.nodes['Background'].inputs[1].default_value=.9
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));sc.collection.objects.link(sun);sun.data.energy=2.6;sun.data.angle=.02;sun.rotation_euler=Vector((.35,.75,-.75)).to_track_quat('-Z','Y').to_euler()
if not bpy.data.objects.get('Terrain'):
    me=bpy.data.meshes.new('g');me.from_pydata([(-200,-200,2.7),(200,-200,2.7),(200,0,2.7),(-200,0,2.7),(200,45,-1.6),(-200,45,-.1),(200,200,-6),(-200,200,-4)],[],[(0,1,2,3),(3,2,4,5),(5,4,6,7)]);g=bpy.data.objects.new('g',me);sc.collection.objects.link(g);m=bpy.data.materials.new('gg');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.10,.13,.05,1);me.materials.append(m)
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=24
try: sc.eevee.use_raytracing=True
except Exception: pass
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
for nme in a[1:]:
    s=SH[nme];c=bpy.data.objects.new(nme,bpy.data.cameras.new(nme));sc.collection.objects.link(c);c.data.clip_end=5000;c.data.clip_start=.05
    if 'R' in s: c.matrix_world=Matrix([[*s['R'][i],s['pos'][i]] for i in range(3)]+[[0,0,0,1]])
    else: c.location=s['pos'];c.rotation_euler=(Vector(s['to'])-Vector(s['pos'])).to_track_quat('-Z','Y').to_euler()
    c.data.sensor_fit='HORIZONTAL';c.data.angle=math.radians(s['fov']);sc.render.resolution_x,sc.render.resolution_y=s.get('res',[1200,760])
    if 'shift' in s: c.data.shift_x,c.data.shift_y=s['shift']
    if s.get('hide'):
        for o in bpy.data.objects:
            if any(h in o.name for h in s['hide']): o.hide_render=True
    if s.get('light'): 
        L=bpy.data.objects.new('L',bpy.data.lights.new('L','POINT'));L.data.energy=s['light'];L.location=c.location;sc.collection.objects.link(L)
    sc.camera=c;sc.render.filepath=S+f'ren/{nme}.png';bpy.ops.render.render(write_still=True)
