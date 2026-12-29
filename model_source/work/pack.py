import bpy
S=(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/'+'out/')
bpy.ops.wm.open_mainfile(filepath=S+'house_baked.blend');bpy.ops.file.pack_all()
sc=bpy.context.scene;s=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN'));s.data.energy=3;s.rotation_euler=(.8,0,-.45);sc.collection.objects.link(s)
c=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));c.location=(12,-42,6);c.rotation_euler=(1.57,0,0);c.data.clip_end=5000;sc.collection.objects.link(c);sc.camera=c
bpy.ops.wm.save_as_mainfile(filepath=S+'Coollattin.blend',compress=True);print('missing',[i.name for i in bpy.data.images if not i.packed_file and i.source=='FILE'])
