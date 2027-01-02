"""Bake sky visibility + bounce per face-corner (Cycles/Metal), then export GLB."""
import bpy,time,os,numpy as np
S=(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/');t0=time.time()
bpy.ops.wm.open_mainfile(filepath=S+'out/house.blend');sc=bpy.context.scene
sc.render.engine='CYCLES';pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices()
for d in pr.devices: d.use=d.type!='CPU'
sc.cycles.device='GPU';sc.cycles.samples=int(os.environ.get('SPP','768'));sc.cycles.max_bounces=7;sc.cycles.diffuse_bounces=7;sc.cycles.use_denoising=False
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
# windowless rooms get a ceiling lamp each, about as bright as a poorly daylit room, so they can be walked and planned in
import json;M=json.load(open(S+'work/model.json'));lamps=0
def seg(p,a,b): a,b,p=map(np.array,(a,b,p));d=b-a;t=np.clip(((p-a)@d)/(d@d+1e-9),0,1);return np.hypot(*(p-a-d*t))
for r in M['rooms']:
    P=r['poly'];W=[x for x in M['windows'] if x['wing']==r['wing'] and x['floor']==r['floor'] and x.get('ext') and min(seg((np.array(x['ai'][:2])+x['bi'][:2])/2,P[i-1],P[i]) for i in range(len(P)))<.6]
    if W or r['area']<1.5 or r['wing'] not in('MainHouse','EastWing','WestWing'): continue
    l=bpy.data.lights.new('lamp','POINT');l.energy=min(60,6+1.1*r['area']);l.shadow_soft_size=.15;o=bpy.data.objects.new('Lamp',l);o.location=(*r['c'],r['z1']-.5);sc.collection.objects.link(o);lamps+=1
print('lamps',lamps)
OB=[o for o in bpy.data.objects if o.type=='MESH'];T=[o for o in OB if not(o.name.startswith('Terrain') or 'Glass' in o.name or '_col' in o.name)]
for o in T:                                       # joinery: door leaves take their own light, where they hang shut; each needs its own mesh for it
    if o.name.startswith('Door|') and o.data.users>1: o.data=o.data.copy()
for o in OB:
    if 'Glass' in o.name or '_col' in o.name or o.name.startswith('Door|'): o.hide_render=True
# one shrunken bake proxy so no sample point sits exactly on a wall junction
CO=[];NR=[];co=[];cm=[];ls=[];lt=[];mi=[];mats=[];off=0;nl=0
for o in T:
    m=o.data;n=len(m.vertices);c=np.empty(n*3,np.float32);m.vertices.foreach_get('co',c);mw=np.array(o.matrix_world,np.float32);c=c.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]
    L=len(m.loops);vi=np.empty(L,np.int32);m.loops.foreach_get('vertex_index',vi);p=len(m.polygons);a=np.empty(p,np.int32);b=np.empty(p,np.int32);k=np.empty(p,np.int32);m.polygons.foreach_get('loop_start',a);m.polygons.foreach_get('loop_total',b);m.polygons.foreach_get('material_index',k)
    q=c[vi];CO.append(q.copy());fid=np.repeat(np.arange(p),b);cen=np.zeros((p,3));np.add.at(cen,fid,q);cen/=b[:,None];d=cen[fid]-q;ln=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;# plaster (pl_) is read well clear of the rails and frames against it: their tight corners spread over the wall like soot
    pl_=np.array([x.name.startswith(('jw_','je_','jc_')) for x in m.materials]+[False])[np.minimum(k,len(m.materials))][fid][:,None];nr=np.empty(p*3,np.float32);m.polygons.foreach_get('normal',nr);nr=(nr.reshape(-1,3)@mw[:3,:3].T)[fid];lh=np.hypot(d[:,0],d[:,1])[:,None]+1e-9;q=q+d*np.where(pl_,np.where(np.abs(nr[:,2:])<.02,np.minimum(.45,.18/np.hstack([lh,lh,np.abs(d[:,2:])+1e-9])),np.minimum(.25,.18/ln)),np.minimum(.12,.05/ln))      # upright faces, across and up apart: on the low strip over a window the diagonal hardly left the frame, and the strip came out black
    kn=np.empty(L*3,np.float32);m.corner_normals.foreach_get('vector',kn);NR.append(kn.reshape(-1,3)@mw[:3,:3].T);q+=nr*.004
    cm.append(cen[fid]+(c[vi]-cen[fid])*.25+nr*.004);base=len(mats);mats+=[x for x in m.materials];co.append(q);ls.append(a+nl);lt.append(b);mi.append(k+base);nl+=L
CO=np.concatenate(CO);NR=np.concatenate(NR);co=np.concatenate(co).astype(np.float32);cm=np.concatenate(cm).astype(np.float32);ls=np.concatenate(ls);lt=np.concatenate(lt);mi=np.concatenate(mi)
um=list(dict.fromkeys(mats));mp=np.array([um.index(x) for x in mats]);mi=mp[mi]
me=bpy.data.meshes.new('proxy');me.vertices.add(len(co));me.vertices.foreach_set('co',co.ravel());me.loops.add(len(co));me.loops.foreach_set('vertex_index',np.arange(len(co),dtype=np.int32));me.polygons.add(len(ls));me.polygons.foreach_set('loop_start',ls.astype(np.int32));me.polygons.foreach_set('loop_total',lt.astype(np.int32));
for x in um: me.materials.append(x)
me.polygons.foreach_set('material_index',mi.astype(np.int32));me.update(calc_edges=True);ca=me.color_attributes.new('bake','FLOAT_COLOR','CORNER');me.color_attributes.active_color=ca
px=bpy.data.objects.new('proxy',me);sc.collection.objects.link(px);px.visible_camera=px.visible_diffuse=px.visible_glossy=px.visible_shadow=px.visible_transmission=False
bpy.ops.object.select_all(action='DESELECT');px.select_set(True);bpy.context.view_layer.objects.active=px
sc.render.bake.target='VERTEX_COLORS';sc.render.bake.use_pass_direct=True;sc.render.bake.use_pass_indirect=True;sc.render.bake.use_pass_color=False
print('loops',len(co),'setup',round(time.time()-t0));bpy.ops.object.bake(type='DIFFUSE');print('baked',round(time.time()-t0))
v=np.empty(len(co)*4,np.float32);ca.data.foreach_get('color',v);v=v.reshape(-1,4);v[:,3]=1
# a corner tucked behind a cornice, a capital or a side panel gets no light at all, and the whole face went black: read those again near the middle of the face,
# and what is still dark near its foot (the steps inside an arch, open only along their lower edge)
lp=np.repeat(np.arange(len(ls)),lt);zl=np.minimum.reduceat(CO[:,2],ls)[lp];cl=cm.copy();cl[:,2]=np.minimum(cm[:,2],zl+.006)
for c_ in(cm,cl):
    bl=np.flatnonzero(v[:,:3].max(1)<1e-3);sel=np.zeros(len(ls),bool);sel[lp[bl]]=True;w_=sel[lp];c2=co.copy();c2[w_]=c_[w_];me.vertices.foreach_set('co',c2.ravel());me.update()
    bpy.ops.object.bake(type='DIFFUSE');v2=np.empty(len(co)*4,np.float32);ca.data.foreach_get('color',v2);v[bl,:3]=v2.reshape(-1,4)[bl,:3];print('dark corners read again',len(bl),'still dark',int((v[bl,:3].max(1)<1e-3).sum()),round(time.time()-t0))
# weld: average coincident, coplanar corners so light is smooth across the tiling
key=np.concatenate([np.round(CO*50),np.round(NR*8)],1).astype(np.int64);u,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();n=np.bincount(inv);v[:,:3]=np.stack([np.bincount(inv,v[:,c])/n for c in range(3)],1)[inv];print('weld',len(u));print('mean',v.mean(0),'pct',np.percentile(v[:,1],[1,10,50,90,99]))
np.save(S+'work/bake.npy',v.astype(np.float16));bpy.data.objects.remove(px)
# ---------- one light for each wall face, floor and ceiling
def broad(P,A,L,Q,s=1.5):                                   # area-weighted gaussian average of L (at P) seen from Q
    return np.concatenate([(lambda w:w@L/w.sum(1)[:,None])(np.exp(-((q[:,None]-P[None])**2).sum(2)/(2*s*s))*A) for q in np.array_split(Q,max(1,len(Q)//400))])
assert np.allclose(broad(np.array([[0,0,0],[1,0,0.]]),np.ones(2),np.ones((2,3)),np.array([[.5,0,0.]])),1)
_a=np.zeros((len(ls),3));_c=CO-CO[ls][lp];_n=np.roll(_c,-1,0);_n[ls+lt-1]=0;np.add.at(_a,lp,np.cross(_c,_n));AR=(np.linalg.norm(_a,axis=1)/2/lt)[lp]      # each corner's share of its face
def within(R,p):                                         # points of p inside ring R
    x,y=p.T;c=np.zeros(len(p),bool)
    for (xa,ya),(xb,yb) in zip(R,R[1:]+R[:1]): c^=((ya>y)!=(yb>y))&(x<(xb-xa)*(y-ya)/((yb-ya) or 1e-9)+xa)
    return c
assert list(within([[0,0],[2,0],[2,1],[0,1]],np.array([[1,.5],[3,.5]])))==[True,False]
# A wall is cut at its openings into separate pieces, a floor at every corner, and each little piece was lit for itself: panels over doors, wedges in ceilings and blotches on
# floors (owner, 2027-01-02). The light of every flat plastered, boarded or moulded surface is now one smooth function of the place on it: an area-weighted average, room by room
nm=np.array([x.name for x in um]);ZF=mi;FN=NR[ls];FC=np.stack([np.add.reduceat(CO[:,c],ls)/lt for c in range(3)],1);on=np.repeat([o.name.split('.')[0].endswith(('Mouldings_nocollide','_Joinery')) for o in T],[len(o.data.polygons) for o in T])
pl_=np.array([x.startswith(('jw_','je_','jc','jb_','j_cp','plaster','ceiling','boards','flags')) for x in nm])[ZF];rm=np.full(len(ls),-1)
J_=[(r['ring'],r['z0'],r['z1']) for r in json.load(open(S+'work/joinery.json'))['rooms']];J_+=[(r['poly'],r['z0'],r['z1']) for r in M['rooms'] if r['wing'] not in('MainHouse','EastWing','WestWing')]
for sh in [0,*range(1,13)]+[(x*k,y*k) for k in(.15,.4) for x in(-1,0,1) for y in(-1,0,1) if x or y]:      # by its middle, else by a corner, else (the floor of a doorway) the nearest room
    q=FC[:,:2]+FN[:,:2]*.1+np.array(sh) if isinstance(sh,tuple) or not sh else FC[:,:2]*.2+CO[ls+(sh-1)%lt][:,:2]*.8+FN[:,:2]*.1
    for i,(R,a,b) in enumerate(J_):
        x,y=np.array(R).T;k=np.flatnonzero((pl_|on)&(rm<0)&(q[:,0]>x.min())&(q[:,0]<x.max())&(q[:,1]>y.min())&(q[:,1]<y.max())&(FC[:,2]>a-.1)&(FC[:,2]<b+.1));k=k[within(R,q[k])] if len(k) else k;rm[k]=i
raw=v[:,:3].copy();sm=0;ob_=np.repeat(np.arange(len(T)),[len(o.data.polygons) for o in T]);rm=np.where(rm<0,-1-ob_,rm);up=np.round(NR[:,2]);rl=np.full(len(CO),-1)
lf=FC[lp];q=CO[:,:2]+NR[:,:2]*.1+(lf-CO)[:,:2]*np.minimum(1,.03/(np.linalg.norm(lf-CO,axis=1)+1e-9))[:,None]                   # and corner by corner: a floor cell lies across a doorway in two rooms, and took the light of one
for i,(R,a,b) in enumerate(J_):
    x,y=np.array(R).T;k=np.flatnonzero(pl_[lp]&(rl<0)&(q[:,0]>x.min())&(q[:,0]<x.max())&(q[:,1]>y.min())&(q[:,1]<y.max())&(CO[:,2]>a-.1)&(CO[:,2]<b+.1));k=k[within(R,q[k])] if len(k) else k;rl[k]=i
rl=np.where(rl<0,rm[lp],rl)
def smooth(F_,key,s,t=(1,1,1)):                                       # averaged over places near one another (s metres) that face the same way (within some 12 degrees): no grid or grouping of planes, so no seams
    global sm
    _,g=np.unique(key,axis=0,return_inverse=True);g=g.ravel();od=np.argsort(g,kind='stable');F_=F_[od];g=g[od]
    for w_ in np.split(F_,np.flatnonzero(np.diff(g))+1):
        Y=NR[w_]*t;X=np.hstack([CO[w_]/s,Y/.2]);_,k_=np.unique(np.round(np.hstack([CO[w_],Y])/.12),axis=0,return_inverse=True);k_=k_.ravel()
        A_=AR[w_]*(1e-6+(raw[w_].max(1)>2e-3))+1e-12;a_=np.bincount(k_,A_);av=lambda x:np.stack([np.bincount(k_,A_*x[:,c]) for c in range(x.shape[1])],1)/a_[:,None]      # a corner buried in another wall says nothing about the light
        u_,i_=np.unique(np.round(X,2),axis=0,return_inverse=True);v[w_,:3]=broad(av(X),a_,av(raw[w_]),u_,1.)[i_.ravel()];sm+=len(w_)
k=np.flatnonzero((pl_&~on)[lp]);smooth(k,np.column_stack([rl[k],up[k]]),.45)
k=np.flatnonzero((on&(rm>=0))[lp]);smooth(k,np.column_stack([rm[lp][k],up[k],np.round(FC[lp][k,2]*50)]),2.,(0,0,1));print('one light per surface',sm,'corners',round(time.time()-t0))
off=0;jp=[];jc=[]
import sys;sys.path.insert(0,S+'work');import detail_stone;detail_stone.lift(v,T);v[:,:3]*=detail_stone.stain(CO,NR)        # broad weathering of the real walls, from the owner's photographs
# flat-coloured surfaces (joinery_rooms.FLAT and the stair hall's cove): one even, neutral light for each room, so that no baked shading shows on them
import sys;sys.path.insert(0,S+'work');from joinery_rooms import FLAT
ql=np.repeat(mi,lt);RC=np.array([(*r['c'],r['z0'],r['z1']) for r in M['rooms'] if r['code'] in FLAT])
LT={}
def even(w_,t): v[w_,:3]=LT[t]=np.sort(v[w_,:3].mean(1))[len(w_)*3//4:].mean();print('flat',t,len(w_),'corners, light',round(float(v[w_[0],0]),3))      # mean of the brightest quarter, so that the paint keeps its stated colour
CZ=np.repeat(np.add.reduceat(CO[:,2],ls)/lt,lt)      # height of each face's middle: its corners can lie on a floor line, between two rooms
s_=np.flatnonzero(np.char.startswith(nm,'jq_')[ql]);g_=(np.hypot(CO[s_,None,0]-RC[None,:,0],CO[s_,None,1]-RC[None,:,1])+50*((CZ[s_,None]<RC[None,:,2])|(CZ[s_,None]>RC[None,:,3]+.2))).argmin(1)
for g in np.unique(g_): even(s_[g_==g],[r['code'] for r in M['rooms'] if r['code'] in FLAT][g])
s_=np.flatnonzero(np.char.startswith(nm,'sh_cove')[ql])
# the stair hall's yellow walls: light was read at the corners of many uneven cells and streaked above the arches and under the cornice. A broad average along each wall
# keeps the fall of the daylight (bright under the dome, dim under the flights) and drops the streaks
y_=np.flatnonzero(np.char.startswith(nm,'sh_yellow')[ql]);_,g_=np.unique(np.round(NR[y_,:2]),axis=0,return_inverse=True);g_=g_.ravel()
for g in np.unique(g_):
    w_=y_[g_==g];_,k_=np.unique(np.round(CO[w_]/.3),axis=0,return_inverse=True);k_=k_.ravel();a_=np.bincount(k_,AR[w_])+1e-9;av=lambda x:np.stack([np.bincount(k_,AR[w_]*x[:,c]) for c in range(3)],1)/a_[:,None]
    u_,i_=np.unique(np.round(CO[w_],2),axis=0,return_inverse=True);v[w_,:3]=broad(av(CO[w_]),a_,av(v[w_,:3]),u_)[i_.ravel()];print('hall wall',len(w_),'corners, light',v[w_,1].min().round(3),v[w_,1].max().round(3))
# their skirtings, rails and cornices: a bow is many short lengths, each baked for itself, so light and dark lengths alternated. One light along the room for each height and tilt of the moulding
import json
mo=np.repeat([o.name.split('.')[0].endswith(('Mouldings_nocollide','JoineryLinings_nocollide')) for o in T],[len(o.data.loops) for o in T]);CX=np.stack([np.repeat(np.add.reduceat(CO[:,k],ls)/lt,lt) for k in(0,1)],1)
for r in json.load(open(S+'work/joinery.json'))['rooms']:
    if r['code'] not in FLAT: continue
    w_=np.flatnonzero(mo&(CZ>r['z0']-.05)&(CZ<r['z1']+.05));w_=w_[within(r['ring'],CX[w_])]
    if not len(w_): continue
    _,g=np.unique(np.stack([np.round(CO[w_,2]*100),np.round(NR[w_,2]*4)],1),axis=0,return_inverse=True);g=g.ravel();c_=np.bincount(g);l_=np.bincount(g,v[w_,:3].mean(1))/c_;l_/=np.sort(l_[g])[len(w_)*3//4:].mean();v[w_,:3]=np.clip(l_,.72,1)[g][:,None]*LT[r['code']]
    if r['code'] in M['bows']:                               # upright trim round the openings of a bow: the faces turned aside a shade darker, so that its profile reads
        x,y,_=M['bows'][r['code']];d=np.stack([x-CO[w_,0],y-CO[w_,1]],1);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;up=np.abs(NR[w_,2])<.3;v[w_[up],:3]*=(.70+.30*np.abs((NR[w_,:2]*d).sum(1)))[up,None]
    print('mouldings',r['code'],len(w_))      # neutral, as bright as the walls and never under .72 of them: the profile still reads, the soot along the ceiling does not
if len(w_:=s_[CO[s_,1]>=25]): even(w_,'north stair panels')
# the cove round the dome: one flat light made it a white sheet like the sky (owner, 2027-01-02). In his photographs (Stairwell, family level) it is lightest just over the cornice, where it faces the
# dome, and darkens as it turns over to the flat; the groins show because neighbouring sides differ. Baked light, averaged between places near one another that face the same way, with that fall added
w_=s_[CO[s_,1]<25];Q_=np.hstack([CO[w_]/.7,NR[w_]/.35]);u_,i_=np.unique(np.round(Q_,2),axis=0,return_inverse=True);i_=i_.ravel();a_=np.bincount(i_,AR[w_])+1e-9
l_=broad(u_,a_,np.repeat((np.bincount(i_,AR[w_]*raw[w_].mean(1))/a_)[:,None],3,1),u_,1.)[i_,0];l_/=np.sort(l_)[len(l_)*3//4:].mean();h_=np.hypot(*NR[w_,:2].T);print('cove: baked',l_.min().round(2),l_.max().round(2),'turn',h_.min().round(2),h_.max().round(2))
v[w_,:3]=(np.sort(raw[w_].mean(1))[len(w_)*3//4:].mean()*np.clip(l_,.5,1.3)*(.62+.38*h_))[:,None]
for o in T:
    m=o.data;L=len(m.loops);c=v[off:off+L].copy();off+=L
    if 'Joinery' in o.name: k_=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('loop_total',k_);n_=np.empty(len(m.polygons)*3,np.float32);m.polygons.foreach_get('normal',n_);up_=np.repeat(np.abs(n_[2::3])<.1,k_);vi=np.empty(L,np.int32);m.loops.foreach_get('vertex_index',vi);p=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',p);jp.append(p.reshape(-1,3)[vi][up_]);jc.append(c[up_])
    c[:,:3]=np.sqrt(np.clip(c[:,:3],0,1))            # sqrt-encoded for 8-bit precision in the dark
    a=m.color_attributes.new('Color','BYTE_COLOR','CORNER');a.data.foreach_set('color',c.ravel());m.color_attributes.active_color=a;m.color_attributes.render_color_index=0
jp=np.concatenate(jp);jc=np.concatenate(jc)
for o in OB:
    if o.name.startswith('Door|'): p=np.array(o.matrix_world.translation);d=np.abs(jp-p-np.array([0,0,1])).max(1)<1.2;o['amb']=float(np.percentile(jc[d,1],90) if o.name.endswith('|ext') else jc[d,1].mean()) if d.any() else .1
for o in OB: o.hide_render=False
bpy.ops.wm.save_as_mainfile(filepath=S+'out/house_baked.blend',compress=True)
for o in list(bpy.data.objects):
    if o.name.startswith(('Terrain','Lamp')) or o.name=='Grounds': bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=S+'out/house_raw.glb',export_format='GLB',export_image_format='JPEG',export_image_quality=82,export_yup=True,export_extras=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
print('GLB MB',os.path.getsize(S+'out/house_raw.glb')/1e6,'total s',round(time.time()-t0))

#STONE
