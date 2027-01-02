import bpy,json,math,os,sys
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
H=os.path.dirname(os.path.abspath(__file__));T=H+'/../tex/';OUT=H+'/../out/'
M=json.load(open(H+'/model.json'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
# ---------- materials: (texture base, tile size m, tint, rough, metal)
MT=dict(render=('render',4.6,(.94,.97,1.0),.95),ashlar=('ashlar',4.2,(1,1,1),.9),granite=('ashlar',4.2,(.95,.95,.95),.9),mossy=('ashlar',4.2,(.72,.74,.62),.95),rubble=('stone_wall_04',2.4,(.95,.93,.88),.95),
 stack=('cement',3.1,(.62,.6,.56),.95),plinth=('cement',4.6,(1,1,1),.95),cement=('cement',4.6,(1,1,1),.95),limestone=('limestone',2.5,(1,1,1),.8),slate=('roof_slates_03',2.6,(.93,.95,1.0),.75),lead=('lead',3,(1,1,1),.55),plaster=(None,1,(.86,.84,.79),.92),
 white=(None,1,(.88,.87,.84),.45),ceiling=(None,1,(.92,.91,.88),.95),boards=('wood_floor',2.2,(.75,.62,.52),.55),flags=('flags',4.8,(1,1,1),.7),stone=('limestone',2.5,(.95,.93,.9),.7),
 cobble=('cobblestone_floor_08',2.2,(1,1,1),.9),door=(None,1,(.80,.79,.75),.4),doorext=(None,1,(.87,.87,.85),.4),glass=(None,1,(.75,.82,.84),.03),iron=(None,1,(.035,.035,.04),.5),terracotta=(None,1,(.62,.42,.28),.85))
MAT={}
def mat(n):
    if n in MAT: return MAT[n]
    b,s,t,r=MT[n];m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=r;p.inputs['Base Color'].default_value=(*t,1)
    if b:
        def tx(sf,cs):
            f=f'{T}{b}_{sf}.jpg'
            if not os.path.exists(f): return None
            i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(f,check_existing=True);i.image.colorspace_settings.name=cs;return i
        d=tx('diff','sRGB')
        if t==(1,1,1): nt.links.new(d.outputs[0],p.inputs['Base Color'])
        else:
            x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;nt.links.new(d.outputs[0],x.inputs[6]);x.inputs[7].default_value=(*t,1);nt.links.new(x.outputs[2],p.inputs['Base Color'])
        q=tx('nor_gl','Non-Color')
        if q: nm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(q.outputs[0],nm.inputs[1]);nt.links.new(nm.outputs[0],p.inputs['Normal'])
        q=tx('rough','Non-Color')
        if q: sp=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(q.outputs[0],sp.inputs[0]);nt.links.new(sp.outputs[1],p.inputs['Roughness'])
    if n=='glass': p.inputs['Alpha'].default_value=.28;p.inputs['Metallic'].default_value=.0;m.surface_render_method='BLENDED'
    MAT[n]=m;return m
# ---------- hierarchy
E={}
def empty(n,par=None):
    if n not in E: o=bpy.data.objects.new(n,None);sc.collection.objects.link(o);o.parent=par;E[n]=o
    return E[n]
root=empty('Coollattin')
def node(w,f): W=empty(w,root);return empty(f'{w}_{"Roof" if f=="Roof" else "L%s"%f if f!="Portico" else "Portico"}',W)
class B:   # mesh builder with world-scale uv
    def __init__(s,sub=False): s.sub=sub;s.v=[];s.f=[];s.m=[];s.uv=[];s.ms=[]
    def face(s,pts,m,uv=None):
        if len(pts)==4 and uv is None and s.sub:      # subdivide so baked light has somewhere to live
            if (Q:=SH_.grid(pts)): return [s._f(q,m) for q in Q] and None      # stairhall: one light grid for all upright faces
            P=[Vector(p) for p in pts];L=.8;nu=max(1,math.ceil(max((P[1]-P[0]).length,(P[2]-P[3]).length)/L));nv=max(1,math.ceil(max((P[3]-P[0]).length,(P[2]-P[1]).length)/L))
            if nu*nv>1:
                n=(P[1]-P[0]).cross(P[3]-P[0]);g=lambda a,c:P[0]*(1-a)*(1-c)+P[1]*a*(1-c)+P[2]*a*c+P[3]*(1-a)*c
                for i in range(nu):
                    for j in range(nv): s._f([g(i/nu,j/nv),g((i+1)/nu,j/nv),g((i+1)/nu,(j+1)/nv),g(i/nu,(j+1)/nv)],m)
                return
        if s.sub and uv is None and len(pts)!=4:      # long roof triangles: split so one shaded corner cannot darken a whole slope
            P=[Vector(p) for p in pts];st=[(P[0],P[i],P[i+1]) for i in range(1,len(P)-1)]
            while st:
                t=st.pop();e=[(t[(i+1)%3]-t[i]).length for i in range(3)];i=e.index(max(e))
                if e[i]>1.1: a,b_,c=t[i],t[(i+1)%3],t[(i+2)%3];q=(a+b_)/2;st+=[(a,q,c),(q,b_,c)]
                elif (t[1]-t[0]).cross(t[2]-t[0]).length>1e-6: s._f(t,m)
            return
        s._f(pts,m,uv)
    def _f(s,pts,m,uv=None):
        a=len(s.v);s.v+=[tuple(p) for p in pts];s.f.append(tuple(range(a,a+len(pts))))
        if m not in s.ms: s.ms.append(m)
        s.m.append(s.ms.index(m));k=MT[m][1]
        if uv is None:
            n=Vector((0,0,0));P=[Vector(p) for p in pts]
            for i in range(len(P)): n+=(P[i]-P[0]).cross(P[(i+1)%len(P)]-P[0])
            n.normalize()
            if abs(n.z)>.97: uv=[(p[0]/k,p[1]/k) for p in pts]
            else: u=Vector((-n.y,n.x,0)).normalized();v=n.cross(u);uv=[(p.dot(u)/k,p.dot(v)/k) for p in P]
        s.uv+=uv
    def box(s,o,u,v,w,m):  # corner + 3 edge vectors (right-handed)
        o,u,v,w=map(Vector,(o,u,v,w))
        if u.cross(v).dot(w)<0: u,v=v,u
        c=[o,o+u,o+u+v,o+v];t=[p+w for p in c];s.face(c[::-1],m);s.face(t,m)
        for i in range(4): j=(i+1)%4;s.face([c[i],c[j],t[j],t[i]],m)
    def prism(s,ext,holes,z0,z1,fm,top,bot):
        rs=[ext]+holes;ar=lambda r:sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(r,r[1:]+r[:1]))
        rs=[r if (ar(r)>0)==(i==0) else r[::-1] for i,r in enumerate(rs)];fl=[p for r in rs for p in r]
        for t in tessellate_polygon([[Vector((p[0],p[1],0)) for p in r] for r in rs]):
            p=[fl[i] for i in t]
            if (p[1][0]-p[0][0])*(p[2][1]-p[0][1])-(p[1][1]-p[0][1])*(p[2][0]-p[0][0])<0: p=p[::-1]
            if top: s.face([(x,y,z1) for x,y in p],top)
            if bot: s.face([(x,y,z0) for x,y in p[::-1]],bot)
        for r in rs:
            for a,b in zip(r,r[1:]+r[:1]):
                l=math.hypot(b[0]-a[0],b[1]-a[1])
                if l<1e-4: continue
                n=((b[1]-a[1])/l,-(b[0]-a[0])/l);mm=fm(((a[0]+b[0])/2,(a[1]+b[1])/2),n) if callable(fm) else fm
                if isinstance(mm,tuple):
                    lo,zc,hi=mm;zc=min(max(zc,z0),z1)
                    if zc>z0+.01: s.face([(*a,z0),(*b,z0),(*b,zc),(*a,zc)],lo)
                    if zc<z1-.01: s.face([(*a,zc),(*b,zc),(*b,z1),(*a,z1)],hi)
                else: s.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mm)
    def cyl(s,x,y,r0,r1,z0,z1,m,n=24,cap=True):
        a=[(math.cos(2*math.pi*i/n),math.sin(2*math.pi*i/n)) for i in range(n)]
        for i in range(n):
            c,d=a[i],a[(i+1)%n];s.face([(x+c[0]*r0,y+c[1]*r0,z0),(x+d[0]*r0,y+d[1]*r0,z0),(x+d[0]*r1,y+d[1]*r1,z1),(x+c[0]*r1,y+c[1]*r1,z1)],m)
        if cap: s.face([(x+c*r1,y+d*r1,z1) for c,d in a],m)
    def obj(s,name,par,origin=None,smooth=False):
        if not s.f: return
        me=bpy.data.meshes.new(name);o=Vector(origin or (0,0,0));me.from_pydata([Vector(v)-o for v in s.v],[],s.f)
        for m in s.ms: me.materials.append(mat(m))
        me.polygons.foreach_set('material_index',s.m);ul=me.uv_layers.new(name='UVMap');ul.data.foreach_set('uv',[c for u in s.uv for c in u])
        me.validate();
        if smooth: me.shade_smooth()
        ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob);ob.parent=par;ob.location=o;return ob
# ---------- interior/exterior test against footprints
FT={k:v for k,v in M['foot'].items() if k[:-1] in M['levels']}      # not the cuts in the ground (tunnel mouth, sunken area)
CUT=[p['ext'] for k,v in M['foot'].items() if k[:-1] not in M['levels'] for p in v]
def inside(r,x,y):
    c=False;j=len(r)-1
    for i in range(len(r)):
        a,b=r[i],r[j]
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: c=not c
        j=i
    return c
TOPZ={(k,i):max(b_ for a_,b_ in v.values()) for k,v in M['levels'].items() for i in '123'}
FL={}
for k,v in FT.items(): FL.setdefault(k[-1],[]).extend([(p['ext'],p['holes'],min(q[0] for q in p['ext']),max(q[0] for q in p['ext']),min(q[1] for q in p['ext']),max(q[1] for q in p['ext']),k[:-1]) for p in v])
def infoot(f,x,y):
    for e,h,a,b,c,d,ww in FL[str(f)]:
        if a<=x<=b and c<=y<=d and inside(e,x,y) and not any(inside(q,x,y) for q in h): return ww
    return None
EXT=dict(MainHouse='render',EastWing='ashlar',WestWing='ashlar',MiddleYard='ashlar',OuterYard='rubble')
bs={}
def bld(w,f,k):
    if (w,f,k) not in bs: bs[(w,f,k)]=B(k in('Walls','FloorSlab','CeilingSlab','Roof','Cornice','Trim','Coping','FlatRoof','Parapet','Portico','Pediment','Chimneys','Stairs','Joinery'))
    return bs[(w,f,k)]
# ---------- detail modules (work/detail_<name>.py): skip(kind,item) silences the generic builder, build(g) draws
sys.path.insert(0,H);DM=[__import__(f[:-3]) for f in sorted(os.listdir(H)) if f.startswith('detail_') and f.endswith('.py')]
import detail_stone;MT.update(detail_stone.MT);skip=lambda k,i:any(m.skip(k,i) for m in DM);import detail_stairhall as SH_
for e in M['elements']:
    if skip('element',e): continue
    w,f,k,m=e['wing'],e['floor'],e['kind'],e['mat']
    b=bld(w,f,k)
    if k in('Walls','FloorSlab','CeilingSlab') and w!='SiteWalls':
        def fm(c,n,w=w,f=f):
            ex=detail_stone.extmat(w,f,c,n)
            h=infoot(f,c[0]+n[0]*.14,c[1]+n[1]*.14)
            if h is None: return ex
            if f==3 and (w=='WestWing' and c[0]>4.05 or w=='MainHouse' and n[1]>.8 and 3.4<c[0]<4.7 and c[1]>23.3): return ex      # both walls over the link's flat roof, and the joints in the first, are outdoors (owner, 2027-01-02)
            if h==w: return 'plaster'
            zt=M['levels'][h];zt=max(v[1] for v in zt.values());return ('plaster',zt,ex)
        cap='ashlar' if w=='SiteWalls' else 'plaster' if w=='MiddleYard' else 'ashlar' if w!='MainHouse' else 'cement'      # the yard range's wall tops show only indoors: ledges round the stairs, window boards (owner, 2027-01-02: they looked like marble)
        if w=='WestWing' and any(1.9<p[0]<4.2 and 23.5<p[1]<25.8 for p in e['ext']): cap='plaster'     # ledges beside the link stair
        fl='flags' if (f==1 or w=='OuterYard') else 'boards'
        if k=='Walls': b.prism(e['ext'],e['holes'],e['z0'],e['z1'],fm,cap,'plaster' if w!='OuterYard' and e['z0']>M['levels'][w][str(f)][0]+.1 else cap)   # lintel soffits are plastered
        else:
            b.prism(e['ext'],e['holes'],e['z0'],e['z1'],fm,'ceiling' if k=='CeilingSlab' else None,None)
            ccw=lambda c:c if sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(c,c[1:]+c[:1]))>0 else c[::-1]
            for c in e.get('top',[]): b._f([(x,y,e['z1']) for x,y in ccw(c)],fl)
            for c in e.get('bot',[]): b._f([(x,y,e['z0']) for x,y in ccw(c)[::-1]],'ceiling')
    else: b.prism(e['ext'],e['holes'],e['z0'],e['z1'],m or 'limestone',m or 'limestone',m or 'limestone')
for c in M['cylinders']:
  if not skip('cylinder',c): bld(c['wing'],2 if c['mat']=='white' else 'Portico','Columns').cyl(c['x'],c['y'],c['r'],c['r1'],c['z0'],c['z1'],c['mat'])
# ---------- stairs
MT.setdefault('sh_mahog',SH_.MTS['sh_mahog']);WOOD=lambda nm:nm.startswith(('MH-ST03','MH-ST004'))      # white wooden balusters under a mahogany rail; the rest iron
def baluster(b,nm,p,z,h):
    if nm.startswith('MH-ST03'):                          # turned: square foot and head, a vase between
        for z0,z1,r0,r1 in ((0,.16,.021,.021),(.16,.30,.013,.024),(.30,h-.14,.024,.012),(h-.14,h,.021,.021)): b.cyl(p.x,p.y,r0,r1,z+z0,z+z1,'white',4 if r0==r1 else 8,False)
    else: e=.014 if WOOD(nm) else .009;b.box((p.x-e,p.y-e,z),(2*e,0,0),(0,2*e,0),(0,0,h),'white' if WOOD(nm) else 'iron')
for s in M['stairs']:
    if SH_.skip('stair',s): continue
    b=bld(s['wing'],s['floor'],'Stairs');a,c=Vector((*s['a'],0)),Vector((*s['b'],0));d=c-a;n=s['n'];g=d/n;l=Vector((-d.y,d.x,0)).normalized()*s['width'];r=(s['z1']-s['z0'])/n
    for i in range(n):
        o=a+g*i-l/2;zt=s['z0']+r*(i+1);zb=s['z0']-.02 if n<7 else max(s['z0']-.02 if i<2 else zt-r-.17,zt-r-.17)
        b.box((o.x,o.y,zb),g*1.02,l,(0,0,zt-zb),'stone')
    if s['wing']!='SiteWalls' and n>5 and 'top flight' not in s['name']:   # iron balustrade + mahogany rail, open side only where a well exists
        for sd in ((1,-1) if 'ST02' in s['name'] else (s.get('side',1),) if s.get('side',1) else ()):
            for i in range(n):
                for t in (.25,.75): p=a+g*(i+t)+l*sd*.46;z=s['z0']+r*(i+1);baluster(b,s['name'],p,z,.88+r*(t-.5))
            p=a+l*sd*.46;q=c+l*sd*.46;u=l.normalized()*.06;b.box((p.x-u.x/2,p.y-u.y/2,s['z0']+r*.5+.88),Vector((q.x-p.x,q.y-p.y,s['z1']-s['z0'])),u,(0,0,.05),'sh_mahog' if WOOD(s['name']) else 'iron')
# guards round the open wells of the two service stairs (web_int_service_stair_2026.jpg, Link_L2L3_flight1_E.jpg; plan lines: survey/stairs_L1_L3.md 5.1, 5.3)
for nm,w,f,z,x0,y0,x1,y1 in (('MH-ST03','MainHouse',2,3.5,15.53,18.38,15.53,21.52),('MH-ST03','MainHouse',2,3.5,15.53,21.52,16.46,21.52),('MH-ST03','MainHouse',2,3.5,15.53,18.38,16.16,18.38),('MH-ST03','MainHouse',3,8.5,15.52,18.58,17.44,18.58),
                             ('MH-ST004','EastWing',2,5.95,4.92,25.02,8.38,25.02),('MH-ST004','EastWing',2,5.95,4.88,23.97,4.88,25.02),*(('MY',w_,f_,z_,*a_,*b_) for w_,f_,a_,b_,z_ in M['rails'])):
    b=bld(w,f,'Balustrade');p,q=Vector((x0,y0,z)),Vector((x1,y1,z));d=q-p;k=max(2,round(d.length/.15));u=Vector((-d.y,d.x,0)).normalized()*.06
    for i in range(k+1): baluster(b,nm,p+d*i/k,z,.90)
    b.box(p-u/2+Vector((0,0,.90)),d,u,(0,0,.05),'sh_mahog' if WOOD(nm) else 'iron')
# ---------- gallery balustrade round the main stair well
# ---------- roofs
DC=M['dome']['c'];DR=M['dome']['r']
for r in [r for r in M['roofs'] if not skip('roof',r)]:
    b=bld(r['wing'],'Portico' if 'Portico' in r['name'] else 'Roof','Roof' if not r.get('gable') else 'Pediment')
    if r.get('gable'):
        x0,x1,y,n,z,h=r['x0'],r['x1'],r['y'],r['n'],r['z'],r['h'];m=(x0+x1)/2;t=.22
        A=[(x0,y,z),(x1,y,z),(m,y,z+h)];Bk=[(x,yy-n*t,zz) for x,yy,zz in A]
        f=A if n<0 else A[::-1];b.face(f,r['mat']);b.face([p for p in (Bk[::-1] if n<0 else Bk)],r['mat'])
        L=math.hypot(m-x0,h)
        for sx in (1,-1):   # raking cornice in two steps
            p=Vector((x0 if sx>0 else x1,y,z));d=Vector(((m-x0)*sx,0,h));up=Vector((-h*sx,0,m-x0)).normalized()
            for off,th,pr in ((-.02,.13,.16),(.11,.15,.36)):
                o=p+up*off+Vector((0,-n*t,0));b.box(o,d,Vector((0,n*(t+pr),0)),up*th,'limestone')
        if r.get('shield'):
            k=28;c=(m,y,z+h*.42)
            for R,dp,mm in ((.72,.05,'limestone'),(.6,.09,'plinth')):
                ring=[(c[0]+R*math.cos(2*math.pi*i/k),y-dp,c[2]+R*math.sin(2*math.pi*i/k)) for i in range(k)];b.face(ring,mm)
                for i in range(k): p,q=ring[i],ring[(i+1)%k];b.face([(p[0],y,p[2]),(q[0],y,q[2]),q,p],mm)
        elif r['wing']=='MiddleYard':
            k=20;c=(m,y+n*.02,z+h*.42);ring=[(c[0]+.33*math.cos(2*math.pi*i/k),c[1],c[2]+.33*math.sin(2*math.pi*i/k)) for i in range(k)];b.face(ring if n<0 else ring[::-1],'iron')
        continue
    V=r['v'];mm='slate' if r['mat']=='slate' else 'lead'
    for i,fc in enumerate(r['f']):
        P=[Vector(V[j]) for j in fc]
        if all(abs(p.z-P[0].z)<1e-6 for p in P):    # flat faces: soffit or lead well
            if r['name']=='Main hipped roof':        # leave the dome opening
                hole=[Vector((*q,P[0].z)) for q in SH_.roof_hole(1 if i else 0)];al=P+hole
                for t in tessellate_polygon([P,hole]):
                    q=[al[j] for j in t]
                    if ((q[1]-q[0]).cross(q[2]-q[0]).z>0)!=(i>0): q=q[::-1]
                    b.face(q,'lead' if i else 'ceiling')
            else: b.face(P,'lead' if i else 'limestone')
        else: b.face(P,detail_stone.extmat(r['wing'],1,P[0],(0,1)) if r['wing']=='OuterYard' and abs((P[1]-P[0]).cross(P[2]-P[0]).normalized().z)<.01 else mm)      # gable ends are walls
    if mm=='slate' and 'pediment' not in r['name']:   # lead rolls on hips and ridges
        ed={}
        for fc in r['f'][1:]:
            for a_,c_ in zip(fc,fc[1:]+fc[:1]): ed[frozenset((a_,c_))]=ed.get(frozenset((a_,c_)),0)+1
        zs=min(v[2] for v in V)
        for k_,n_ in ed.items():
            a_,c_=[Vector(V[j]) for j in k_]
            if ('bow' in r['name'] or 'bay' in r['name']) or n_<2 or max(a_.z,c_.z)-zs<.3 or (a_-c_).length<.5 or (len(V)>16 and ('bow' in r['name'] or 'bay' in r['name'])): continue
            d=c_-a_;sd=d.cross(Vector((0,0,1))).normalized()*.17;up=Vector((0,0,.07));b.box(a_-sd/2-up*.4,d,sd,up,'lead')
# ---------- dome
b=bld('MainHouse','Roof','DomeGlass');n=32;hr=[(DR+.12,.0),(DR*.93,.42),(DR*.72,.78),(DR*.42,1.0),(0.12,1.1)];z=13.25
gl=B();rb=bld('MainHouse','Roof','DomeRibs')
for i in range(0 if SH_.skip('dome',None) else n):
    a,c=2*math.pi*i/n,2*math.pi*(i+1)/n
    for (r0,h0),(r1,h1) in zip(hr,hr[1:]):
        p=lambda r,t,h:Vector((DC[0]+r*math.cos(t),DC[1]+r*math.sin(t),z+h));b.face([p(r0,a,h0),p(r0,c,h0),p(r1,c,h1),p(r1,a,h1)],'glass')
        if i%2==0: d=p(r1,a,h1)-p(r0,a,h0);t=Vector((-math.sin(a),math.cos(a),0))*.05;rb.box(p(r0,a,h0)-t/2,d,t,(0,0,.05),'white')
# ---------- chimneys
for c in [c for c in M['chimneys'] if not skip('chimney',c)]:
    b=bld(c['wing'],'Roof','Chimneys');x,y,l,d=c['x'],c['y'],c['lx']/2,c['ly']/2;m={'MainHouse':'stack'}.get(c['wing'],'ashlar')
    R=lambda e,z0,z1,mm:b.prism([[x-l-e,y-d-e],[x+l+e,y-d-e],[x+l+e,y+d+e],[x-l-e,y+d+e]],[],z0,z1,mm,mm,mm)
    R(0,c['z0'],c['z1']-.3,m);R(.07,c['z1']-.3,c['z1']-.18,'limestone');R(.13,c['z1']-.18,c['z1'],'limestone')
    for k in range(c['pots']):
        t=(k+.5)/c['pots'];px,py=(x-l+2*l*t,y) if l>=d else (x,y-d+2*d*t);b.cyl(px,py,.12,.09,c['z1'],c['z1']+.5,'terracotta' if c['wing']!='MainHouse' else 'iron',12)
# ---------- modillions under the Main House cornice; downpipes on the garden fronts (positions read off the photographs)
from collections import defaultdict
db=bld('MainHouse','Roof','Dentils')
for f in [] if skip('dentils',{}) else M['foot']['MainHouse3']:
    r=f['ext'];ar=sum(a[0]*b_[1]-b_[0]*a[1] for a,b_ in zip(r,r[1:]+r[:1]));r=r if ar>0 else r[::-1];ac=.2
    for a,c in zip(r,r[1:]+r[:1]):
        a,c=Vector((*a,0)),Vector((*c,0));l=(c-a).length
        if l<1e-4: continue
        t=(c-a)/l;n=Vector((t.y,-t.x,0))
        while ac<l:
            p=a+t*ac
            if not(p.y>23.3 and p.x<24.2): db.box(p+n*.04-t*.09+Vector((0,0,12.13)),t*.18,n*.3,(0,0,.17),'limestone')
            ac+=.46
        ac-=l
tb=bld('MainHouse','Roof','Downpipes')
for x,ys in () if skip('downpipes',{}) else ((-.09,(19.9,16.2,7.9,4.35)),(23.9,(15.9,7.6))):
    for y in ys: tb.cyl(x,y,.055,.055,1.2 if x<0 else .9,12.0,'lead',10)
# ---------- sash windows
for w in M['windows']:
    if skip('window',w): continue
    fb=bld(w['wing'],w['floor'],'Windows');gb=bld(w['wing'],w['floor'],'Glass');a,c=Vector((*w['a'],0)),Vector((*w['b'],0));u=c-a;W=u.length;u/=W;o=Vector((*w['out'],0)).normalized();o=(o-u*o.dot(u)).normalized();h=w['z1']-w['z0'];z0=w['z0']
    dep=(Vector((*w['ai'],0))-a).length;ins=min(.13,dep*.4);p0=a-o*ins
    if w.get('dummy'): q=a+o*.004;fb.face([q+Vector((0,0,z0)),q+u*W+Vector((0,0,z0)),q+u*W+Vector((0,0,w['z1'])),q+Vector((0,0,w['z1']))],'iron');p0=a+o*.03
    def bar(s0,s1,t0,t1,d0=.0,d1=.05,m='white'):   # s along width, t height, d depth inward
        fb.box(p0+u*s0-o*d1+Vector((0,0,z0+t0)),u*(s1-s0),o*(d1-d0),(0,0,t1-t0),m)
    f=.065;R=W/2;hs=h-R if w['arch'] else h
    bar(0,f,0,hs,-.02,.09);bar(W-f,W,0,hs,-.02,.09);bar(0,W,0,f*1.2,-.02,.09)
    nc=2 if W<.75 else 3 if W<1.75 else 4;rows=max(2,round(h/.52));rows+=rows%2 if h>1.5 else 0
    if not w['arch']: bar(0,W,h-f,h,-.02,.09)
    else:
        k=14;P=[(W/2-R*math.cos(math.pi*i/k),hs+R*math.sin(math.pi*i/k)) for i in range(k+1)]
        for (s0,t0),(s1,t1) in zip(P,P[1:]):
            q0=p0+u*s0+Vector((0,0,z0+t0));q1=p0+u*s1+Vector((0,0,z0+t1));ce=p0+u*W/2+Vector((0,0,z0+hs));fb.box(q0-o*.08,q1-q0,o*.1,(ce-(q0+q1)/2).normalized()*f,'white')
    bar(f,W-f,h*.5-.025,h*.5+.025,.0,.075)
    for i in range(1,nc): s=f+(W-2*f)*i/nc;tp=(hs+math.sqrt(max(0,R*R-(s-W/2)**2)) if w['arch'] else h)-f*.5;bar(s-.0125,s+.0125,f,tp,.015,.05)
    for j in range(1,rows):
        t=h*j/rows
        if j*2==rows: continue
        if w['arch'] and t>hs: continue
        bar(f,W-f,t-.0125,t+.0125,.015,.05)
    q=p0-o*.035
    if w['arch']: gb.face([q+u*s+Vector((0,0,z0+t)) for s,t in [(0,0),(W,0)]+P[::-1]],'glass')
    else: gb.face([q+Vector((0,0,z0)),q+u*W+Vector((0,0,z0)),q+u*W+Vector((0,0,z0+h)),q+Vector((0,0,z0+h))],'glass')
    if w['ext'] and not skip('surround',w):
        tb=bld(w['wing'],w['floor'],'Trim');tb.box(a-u*.1-o*ins+Vector((0,0,z0-.13)),u*(W+.2),o*(ins+.09),(0,0,.13),'limestone')
        if w['wing']=='MainHouse' and w['floor']>1 and w['a'][0]>.4:   # splayed white keystone lintels
            lh=.36;L=[a-u*.04+Vector((0,0,z0+h)),c+u*.04+Vector((0,0,z0+h)),c+u*.2+Vector((0,0,z0+h+lh)),a-u*.2+Vector((0,0,z0+h+lh))]
            F=[p+o*.035 for p in L];nn=(F[1]-F[0]).cross(F[2]-F[0]).dot(o)
            tb.face(F if nn>0 else F[::-1],'white')
            for i in range(4): j=(i+1)%4;qf=[L[i],L[j],F[j],F[i]];tb.face(qf if nn<0 else qf[::-1],'white')
# ---------- doors: every leaf is its own node pivoted on the hinge (viewer animates it)
D=M['doors'];leafmesh={}
def leaf(wd,ht,m):
    k=(round(wd,2),round(ht,2),m)
    if k in leafmesh: return leafmesh[k]
    b=B();b.box((0,-.02,.012),(wd,0,0),(0,.04,0),(0,0,ht-.02),m)
    st=.1;rl=[(.1,.36),(.42,.62),(.67,.95)] if ht>1.9 else [(.08,.46),(.53,.94)]
    cols=2 if wd>.62 else 1;pw=(wd-st*(cols+1))/cols
    for sgn in (1,-1):
        for r0,r1 in rl:
            for c in range(cols):
                x=st+c*(pw+st);b.box((x,.02*sgn,ht*r0),(pw,0,0),(0,.012*sgn,0),(0,0,ht*(r1-r0)),m)
        b.box((wd-.09,.02*sgn,1.0),(.05,0,0),(0,.05*sgn,0),(0,0,.05),'iron')
    ob=b.obj('leafmesh',None);me=ob.data;bpy.data.objects.remove(ob);leafmesh[k]=me;return me
for i,d in enumerate(D):
    is_jib=(d['name']=='MainHouse-L2-cased-3')
    a,c=Vector((*d['a'],0)),Vector((*d['b'],0));u=c-a;W=u.length;u/=W;o=Vector((*d['out'],0));o=(o-u*o.dot(u)).normalized();dep=(Vector((*d['ai'],0))-a).length;p=a-o*(dep-.021 if d.get('jib') else min(dep*.5,.25));h=d['z1']-d['z0'];par=empty(f"{d['wing']}_L{d['floor']}_Doors",node(d['wing'],d['floor']))
    sk=skip('door',d);fb=B() if sk else bld(d['wing'],d['floor'],'Joinery');f=.05;m='doorext' if d['ext'] else 'door';hf=h   # skipped: the frame goes to a scrap builder, the leaves below still hang
    if d['fan']:
        hf=2.55;fb.box(p-o*.05+Vector((0,0,d['z0']+hf)),u*W,o*.1,(0,0,.09),'white');gb=B() if sk else bld(d['wing'],d['floor'],'Glass');gb.face([p+Vector((0,0,d['z0']+hf)),p+u*W+Vector((0,0,d['z0']+hf)),p+u*W+Vector((0,0,d['z1'])),p+Vector((0,0,d['z1']))],'glass')
        for k in range(1,8): t=math.pi*k/8;q=p+u*W/2+Vector((0,0,d['z0']+hf+.05));e=u*math.cos(t)*W*.48+Vector((0,0,math.sin(t)*(h-hf-.08)));fb.box(q,e,o*.03,e.cross(o).normalized()*.02,'white')
    for s in (0,W-f): fb.box(p+u*s-o*.07+Vector((0,0,d['z0'])),u*f,o*.14,(0,0,h),'white')
    fb.box(p-o*.07+Vector((0,0,d['z1']-f)),u*W,o*.14,(0,0,f),'white')
    if not d['ext'] and d['wing'] in('MainHouse','EastWing') and dep>.05:   # architraves both faces
        for base,oo in ((a,o),(a-o*dep,-o)):
            for s in (-.12,W): fb.box(base+u*s+Vector((0,0,d['z0'])),u*.12,oo*.03,(0,0,h+.12),'white')
            fb.box(base-u*.16+Vector((0,0,d['z0']+h)),u*(W+.32),oo*.045,(0,0,.14),'white')
    n=2 if d['dbl'] else 1;lw=1.045 if is_jib else (W-2*f)/n
    for k in range(n):
        lh=2.25 if is_jib else hf-(0 if d['fan'] else f);lh=next((x.ew_bay_levels(d)[0] for x in DM if hasattr(x,'ew_bay_levels') and x.ew_bay_door(d)),lh);me=next((q for q in (x.leaf(globals(),i,k,lw,lh) for x in DM if hasattr(x,'leaf')) if q),None) or leaf(lw,lh,m);ob=bpy.data.objects.new(f"Door|{d['wing']}|{d['floor']}|{i}|{k}|{'ext' if d['ext'] else 'int'}",me);sc.collection.objects.link(ob);ob.parent=par
        hp=Vector((15.880,7.355,d['z0'])) if is_jib else p+u*(f if k==0 else W-f)+Vector((0,0,d['z0']));x=Vector((-1,0,0)) if is_jib else (u if k==0 else -u);zz=Vector((0,0,1));y=zz.cross(x);ob.matrix_local=Matrix(((x.x,y.x,0,hp.x),(x.y,y.y,0,hp.y),(0,0,1,hp.z),(0,0,0,1)))
# ---------- gallery rail
b=bld('MainHouse',3,'Balustrade')
def rail(p,q,z):
    p,q=Vector((*p,z)),Vector((*q,z));d=q-p;n=max(2,int(d.length/.13));sd=Vector((-d.y,d.x,0)).normalized()
    for i in range(n+1): t=p+d*i/n;b.box(t-Vector((.009,.009,0)),(.018,0,0),(0,.018,0),(0,0,.95),'iron')
    b.box(p-sd*.03+Vector((0,0,.95)),d,sd*.06,(0,0,.05),'iron')
h3=[e for e in M['elements'] if e['wing']=='MainHouse' and e['floor']==3 and e['kind']=='FloorSlab'];o=[(446,837),(494,837),(592,837),(592,750),(562,750),(562,710)]
import re
pl=[-10.845900773290277, 42.47959855485962];X=lambda p:(pl[0]+p[0]/26,pl[1]-p[1]/26)
if not SH_.skip('rail',None): rail(X((494,837)),X((592,837)),8.5);rail(X((592,837)),X((592,750)),8.5);rail(X((592,750)),X((564,750)),8.5)
for x in DM: x.build(globals())
cnt=0
for (w,f,k),b in bs.items():
    ob=b.obj(f'{w}_{"L%s_"%f if isinstance(f,int) else f+"_"}{k}',node(w,f));cnt+=len(b.f)
print('faces',cnt,'objects',len(bpy.data.objects))
# ---------- grounds (inner patch in the .blend; the viewer builds its own from the same data)
Lnd=json.load(open(OUT+'land.json'));gm=bpy.data.materials.new('Ground');gm.use_nodes=True;gi=gm.node_tree.nodes.new('ShaderNodeTexImage');gi.image=bpy.data.images.load(OUT+'ground.jpg');gm.node_tree.links.new(gi.outputs[0],gm.node_tree.nodes['Principled BSDF'].inputs['Base Color']);gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1
gr=empty('Grounds');c0=Lnd['cover']
for nm in(('inner','detail','outer') if Lnd.get('detail') else ('inner','outer')):
    g=Lnd[nm];nx,ny=g['n'];st=g['step'];V=[(g['x0']+i*st,g['y0']+j*st,-3.2 if nm in('inner','detail') and (infoot(1,g['x0']+i*st,g['y0']+j*st) or any(inside(c,g['x0']+i*st,g['y0']+j*st) for c in CUT)) else g['z'][j*nx+i]) for j in range(ny) for i in range(nx)];I=Lnd['inner'];ix0,iy0,ix1,iy1=I['x0'],I['y0'],I['x0']+I['n'][0]-1,I['y0']+I['n'][1]-1
    F=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1) if (nm=='detail'
         or nm=='inner' and not(Lnd.get('detail') and Lnd['detail']['x0']<=g['x0']+i*st<Lnd['detail']['x0']+(Lnd['detail']['n'][0]-1)*Lnd['detail']['step'] and Lnd['detail']['y0']<=g['y0']+j*st<Lnd['detail']['y0']+(Lnd['detail']['n'][1]-1)*Lnd['detail']['step'])
         or nm=='outer' and not(ix0<=g['x0']+i*st<ix1 and iy0<=g['y0']+j*st<iy1))]
    fo_=[]
    me=bpy.data.meshes.new('Terrain_'+nm);me.from_pydata(V,[],F);uv=me.uv_layers.new();uv.data.foreach_set('uv',[c for l in me.loops for c in((V[l.vertex_index][0]-c0[0])/(c0[2]-c0[0]),(V[l.vertex_index][1]-c0[1])/(c0[3]-c0[1]))]);me.materials.append(gm);me.shade_smooth();o=bpy.data.objects.new('Terrain_'+nm,me);sc.collection.objects.link(o);o.parent=gr
bpy.ops.wm.save_as_mainfile(filepath=OUT+'house.blend',compress=True)

#STONE
