"""blender -b -P work/probe.py -- x0 y0 z0 x1 y1 z1 : objects and materials with vertices or faces inside a box of the built model"""
import bpy,sys,os,collections,numpy as np
a=list(map(float,sys.argv[sys.argv.index('--')+1:]));H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bpy.ops.wm.open_mainfile(filepath=H+'/out/house.blend')
B=[a[i:i+6] for i in range(0,len(a),6)];O=[(o,np.array([o.matrix_world@v.co for v in o.data.vertices])) for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Terrain') and len(o.data.vertices)]
for b in B:
    print('BOX',b);lo,hi=np.array(b[:3]),np.array(b[3:])
    for o,V in O:
        if (V.max(0)<lo).any() or (V.min(0)>hi).any(): continue
        c=collections.Counter();zs=[]
        for p in o.data.polygons:
            q=V[list(p.vertices)]
            if (q.max(0)>=lo).all() and (q.min(0)<=hi).all(): c[o.data.materials[p.material_index].name]+=1;zs.append((q.min(0),q.max(0)))
        if c: print('  ',o.name,dict(c),np.min([z[0] for z in zs],0).round(2),np.max([z[1] for z in zs],0).round(2))
