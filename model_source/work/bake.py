"""Bake sky visibility + bounce per face-corner (Cycles/Metal), then export GLB."""
import bpy,time,os,numpy as np
S=(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/');t0=time.time()
bpy.ops.wm.open_mainfile(filepath=S+'out/house.blend');sc=bpy.context.scene
sc.render.engine='CYCLES';pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices()
for d in pr.devices: d.use=d.type!='CPU'
sc.cycles.device='GPU';sc.cycles.samples=int(os.environ.get('SPP','768'));sc.cycles.max_bounces=7;sc.cycles.diffuse_bounces=7;sc.cycles.use_denoising=False
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
OB=[o for o in bpy.data.objects if o.type=='MESH'];T=[o for o in OB if not(o.name.startswith(('Door|','Terrain')) or 'Glass' in o.name)]
for o in OB:
    if 'Glass' in o.name or o.name.startswith('Door|'): o.hide_render=True
# one shrunken bake proxy so no sample point sits exactly on a wall junction
CO=[];NR=[];co=[];ls=[];lt=[];mi=[];mats=[];off=0;nl=0
for o in T:
    m=o.data;n=len(m.vertices);c=np.empty(n*3,np.float32);m.vertices.foreach_get('co',c);c=c.reshape(-1,3)+np.array(o.matrix_world.translation,np.float32)
    L=len(m.loops);vi=np.empty(L,np.int32);m.loops.foreach_get('vertex_index',vi);p=len(m.polygons);a=np.empty(p,np.int32);b=np.empty(p,np.int32);k=np.empty(p,np.int32);m.polygons.foreach_get('loop_start',a);m.polygons.foreach_get('loop_total',b);m.polygons.foreach_get('material_index',k)
    q=c[vi];CO.append(q.copy());fid=np.repeat(np.arange(p),b);cen=np.zeros((p,3));np.add.at(cen,fid,q);cen/=b[:,None];d=cen[fid]-q;ln=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;q=q+d*np.minimum(.12,.05/ln);nr=np.empty(p*3,np.float32);m.polygons.foreach_get('normal',nr);nr=nr.reshape(-1,3)[fid];NR.append(nr);q+=nr*.004
    base=len(mats);mats+=[x for x in m.materials];co.append(q);ls.append(a+nl);lt.append(b);mi.append(k+base);nl+=L
CO=np.concatenate(CO);NR=np.concatenate(NR);co=np.concatenate(co).astype(np.float32);ls=np.concatenate(ls);lt=np.concatenate(lt);mi=np.concatenate(mi)
um=list(dict.fromkeys(mats));mp=np.array([um.index(x) for x in mats]);mi=mp[mi]
me=bpy.data.meshes.new('proxy');me.vertices.add(len(co));me.vertices.foreach_set('co',co.ravel());me.loops.add(len(co));me.loops.foreach_set('vertex_index',np.arange(len(co),dtype=np.int32));me.polygons.add(len(ls));me.polygons.foreach_set('loop_start',ls.astype(np.int32));me.polygons.foreach_set('loop_total',lt.astype(np.int32));
for x in um: me.materials.append(x)
me.polygons.foreach_set('material_index',mi.astype(np.int32));me.update(calc_edges=True);ca=me.color_attributes.new('bake','FLOAT_COLOR','CORNER');me.color_attributes.active_color=ca
px=bpy.data.objects.new('proxy',me);sc.collection.objects.link(px);px.visible_camera=px.visible_diffuse=px.visible_glossy=px.visible_shadow=px.visible_transmission=False
bpy.ops.object.select_all(action='DESELECT');px.select_set(True);bpy.context.view_layer.objects.active=px
sc.render.bake.target='VERTEX_COLORS';sc.render.bake.use_pass_direct=True;sc.render.bake.use_pass_indirect=True;sc.render.bake.use_pass_color=False
print('loops',len(co),'setup',round(time.time()-t0));bpy.ops.object.bake(type='DIFFUSE');print('baked',round(time.time()-t0))
v=np.empty(len(co)*4,np.float32);ca.data.foreach_get('color',v);v=v.reshape(-1,4);v[:,3]=1
# weld: average coincident, coplanar corners so light is smooth across the tiling
key=np.concatenate([np.round(CO*50),np.round(NR*8)],1).astype(np.int64);u,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();n=np.bincount(inv);v[:,:3]=np.stack([np.bincount(inv,v[:,c])/n for c in range(3)],1)[inv];print('weld',len(u));print('mean',v.mean(0),'pct',np.percentile(v[:,1],[1,10,50,90,99]))
np.save(S+'work/bake.npy',v.astype(np.float16));bpy.data.objects.remove(px)
off=0;jp=[];jc=[]
for o in T:
    m=o.data;L=len(m.loops);c=v[off:off+L].copy();off+=L
    if 'Joinery' in o.name: vi=np.empty(L,np.int32);m.loops.foreach_get('vertex_index',vi);p=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',p);jp.append(p.reshape(-1,3)[vi]);jc.append(c)
    c[:,:3]=np.sqrt(np.clip(c[:,:3],0,1))            # sqrt-encoded for 8-bit precision in the dark
    a=m.color_attributes.new('Color','BYTE_COLOR','CORNER');a.data.foreach_set('color',c.ravel());m.color_attributes.active_color=a;m.color_attributes.render_color_index=0
jp=np.concatenate(jp);jc=np.concatenate(jc)
for o in OB:
    if o.name.startswith('Door|'): p=np.array(o.matrix_world.translation);d=np.abs(jp-p-np.array([0,0,1])).max(1)<1.2;o['amb']=float(jc[d,1].mean()) if d.any() else .1
for o in OB: o.hide_render=False
bpy.ops.wm.save_as_mainfile(filepath=S+'out/house_baked.blend',compress=True)
for o in list(bpy.data.objects):
    if o.name.startswith('Terrain') or o.name=='Grounds': bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=S+'out/house_raw.glb',export_format='GLB',export_image_format='JPEG',export_image_quality=82,export_yup=True,export_extras=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
print('GLB MB',os.path.getsize(S+'out/house_raw.glb')/1e6,'total s',round(time.time()-t0))
