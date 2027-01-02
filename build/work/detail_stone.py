"""Exterior stonework and roofs of the Main House, East Wing and West Wing (module 'stone').
Metres, model frame. Sources: BA = joint solve of the owner's North Entrance, North Entrance_2, East Field, SW View and the south drone frame
(work/ba.py, +-2 to 7 cm); 4K = Coollattin Mansion video stills, frame 1 solved in work/f001.py; AIR = East View, North View and drone plan frames solved
against BA (work/aer.py, +-15 to 30 cm); PLAN = floorplans; C = Survey C; EST = judged by eye.
Stonework round openings follows model.json, so it moves with them."""
import math,os
import numpy as np
V=None
# ---------------------------------------------------------------- dimensions
MT={'render':('st_render',4.6,(1,1,1),.95),'rubbleg':('st_rubble',4.2,(1,1,1),.95),'yashlar':('st_yard',4.2,(1,1,1),.92),'setts':('st_setts',3.0,(1,1,1),.95),'mossy':('st_ashlarw',4.2,(.62,.66,.50),.95),'leadw':(None,1,(.15,.155,.165),.7),'renderE':('st_renderE',4.6,(1,1,1),.95),'cement':('st_cement',4.6,(1,1,1),.95),'plinth':('st_cement',4.6,(1,1,1),.95),'stack':('st_cement',3.1,(.72,.70,.66),.95),
 'ashlar':('st_ashlar',4.2,(1,1,1),.9),'ashlark':('st_ashlark',4.2,(1,1,1),.92),'ashlarw':('st_ashlarw',4.2,(1,1,1),.9),'granite':('st_ashlar',4.2,(.9,.9,.88),.9),'slate':('st_slate',3.6,(1,1,1),.75),
 'stonew':('st_granite',2.4,(1,1,1),.85),'stoneg':('st_granite',2.4,(.95,.95,.93),.85),'stoned':('st_granite',2.4,(.40,.39,.36),.9),'kerb':('st_granite',2.4,(.60,.58,.53),.9),'crest':('st_crest',1,(1,1,1),.9),'pipe':(None,1,(.74,.75,.75),.5),'pipered':(None,1,(.24,.085,.06),.7),
 'limewash':('st_cement',3.1,(1,.99,.94),.95),'concrete':('st_cement',3.1,(.95,.93,.9),.95),
 'pot':(None,1,(.70,.55,.40),.85),'potiron':(None,1,(.10,.10,.10),.7),'doorbd':(None,1,(.80,.80,.77),.6),'paint':(None,1,(.87,.87,.86),.4)}
MHX,MHY=23.82,23.64                      # PLAN
BRK=(5.38,18.50,.20)                     # south breakfront: x0,x1 BA; projection EST (C .3 by eye, architect's plan .28)
MH=dict(bed=12.36,       # bed: Survey C (my own solve gives 12.43 +-.04)
 str1=(3.97,4.10),str2=(3.31,3.59),sill1=(.69,.85))     # BA: cornice bed, upper string, second band, lower-floor sill course
#   cornice profiles: (projection,height above bed). MH and EW BA; WW nosing BA, small members EST
P_MH=[(0,0),(.05,.05),(.08,.15),(.09,.28),(.25,.28),(.26,.33),(.32,.37),(.33,.41),(.22,.45)]; P_MHL=[(.22,.45),(.21,.56),(-.05,.56)]
P_EW=[(0,0),(.04,.03),(.06,.07),(.07,.17),(.20,.17),(.21,.22),(.30,.28),(.30,.31),(.12,.35)]; P_EWB=lambda h:[(.12,.35),(.10,h-.04),(.13,h-.03),(.13,h),(-.10,h)]
P_WW=[(0,0),(.04,.03),(.06,.08),(.07,.19),(.22,.19),(.23,.24),(.33,.32),(.33,.38),(.15,.40)]
EWBED,WWBED=8.20,10.52                   # BA; WW mean of BA 10.48 and 4K 10.6
MOD=dict(MH=(.28,.115,.16,.15,.12),EW=(.293,.13,.12,.07,.10))  # spacing, width, depth, from bed, height: MH 4K, EW BA
EWR=[(23.84,23.66),(23.84,24.85),(26.04,27.02),(26.04,30.20),(23.84,32.42),(23.84,41.19),(22.78,41.19),(21.41,42.54),(18.79,42.54),(17.42,41.19),(16.35,41.19),(16.35,39.78),(11.27,39.78),(11.27,26.35)]  # PLAN
WWR=[(4.0,23.66),(4.0,41.49),(-9.60,41.49),(-9.60,23.09),(-.02,23.09)]   # PLAN
R_MH=dict(ridge=(4.20,4.15,19.65,19.45,15.34),well=(5.50,7.60,15.10,16.05,13.70),eave=(-.12,12.95),bowE=(22.23,11.72,15.21),bowW=(1.98,11.84,15.30))   # ridge BA, well AIR
R_EW=dict(xw=15.36,xe=19.68,y=35.68,z=11.26,c=(20.3,37.6,10.85),gut=(17.25,34.7,9.75),eave=8.92,bay=(21.80,28.72,11.20))      # AIR, heights BA
R_WW=dict(ridge=(-5.80,27.02,.32,38.25,12.88),well=(-3.85,29.2,-1.85,36.0,11.7),eave=10.90)      # AIR, ridge height BA; depth of the hidden valley EST
#   chimney stacks: wing, cx,cy, lx,ly, z0,z1, pots, kind            south pair BA; inner pair 4K and AIR; EW and WW AIR, tops +-.3 (mean of my readings and C)
STK=[('MainHouse',3.55,8.0,3.30,.90,12.6,17.00,6,'mh'),('MainHouse',19.82,8.0,3.30,.90,12.6,17.00,6,'mh'),('MainHouse',4.00,15.48,2.00,.90,12.6,16.80,2,'mh'),('MainHouse',19.60,15.48,2.00,.90,12.6,16.80,2,'mh'),
 ('MainHouse',4.25,23.0,3.75,.95,12.5,15.05,0,'mh'),('MainHouse',18.80,23.0,3.75,.95,12.5,15.05,0,'mh'),
 ('EastWing',19.70,25.70,1.60,.85,9.2,14.10,0,'ew'),('EastWing',19.70,31.85,1.60,.90,9.2,14.10,0,'ew'),('EastWing',19.70,34.20,1.60,.95,9.2,14.10,0,'ew'),
 ('WestWing',-4.35,35.70,1.00,3.80,11.0,14.95,4,'ww'),('WestWing',-4.15,28.80,1.05,3.80,11.0,14.90,6,'ww'),('WestWing',-1.05,36.20,3.70,1.00,11.0,14.85,8,'ww'),('WestWing',-.75,25.95,3.10,.90,11.0,14.85,0,'bell')]
#   downpipes: x,y, z0,z1, material     MH and WW west: rectified SW View; east: East Field; north: North Entrance and North View
PIPES=[(-.09,y,.2,12.4,'pipe') for y in(19.5,15.75,7.80,4.35,1.0)]+[(23.91,y,-.4,12.4,'pipe') for y in(5.55,7.70,15.78)]+[(-9.69,23.5,-.5,10.4,'pipered'),(-9.69,32.9,0,10.4,'pipered'),(-9.69,31.4,0,10.4,'stoned'),(-3.7,41.58,-.5,10.4,'pipered'),(4.09,41.25,-1.,10.4,'stoned'),(4.09,36.4,-1.,10.4,'stoned'),(16.95,41.28,-1.7,8.2,'pipered')]
#   louvred shutters (wing, floor, window centre, leaves -1 left +1 right as seen from outside): 4K and SW View
SHUT=[('WestWing',2,(-9.5,25.96),(-1,1)),('WestWing',2,(-9.5,29.85),(1,)),('WestWing',2,(-6.05,23.1),(-1,1))]
WDOOR=dict(x0=-3.14,x1=-1.93,y=23.0,z0=.94,z1=2.94,n=5,ground=-.10)       # West Wing garden door and steps, 4K frame 1
#   north portico, all BA (+-3 cm on x, +-6 cm on z)
NP=dict(cx=(17.83,18.62,21.73,22.53),cy=44.72,r=.238,rt=.215,ground=-1.77,pod=-1.10,ped=-.95,soff=2.70,wall=42.65,pod_x=(17.49,18.92,21.34,22.77),pod_y=45.13,
 frz=(2.99,3.27),cor=(3.35,3.55),blk=4.23,ent=(17.55,22.66,45.0),door=(19.24,20.86,-.93,1.65,2.42))
#   south porch, BA with 4K for the small parts; bottom step mostly level with the paving (C counts three)
SP=dict(cx=(10.69,13.12),cy=-1.5,r=.235,rt=.178,z0=3.55,soff=7.12,ent=(10.45,13.36,-1.72),frz=7.60,cor=7.78,corx=(10.20,13.50,-1.93),ridge=8.72,steps=((10.28,13.57,-1.95,3.55),(9.91,13.91,-2.22,3.39),(9.58,14.24,-2.52,3.23),(9.25,14.57,-2.82,3.07)),ground=2.88)
PED=dict(x0=5.43,x1=18.60,z=12.77,apex=15.28,cx=11.92,crest=(11.92,13.78,.67))      # pediment, BA; carving 4K
WING={'MainHouse','EastWing','WestWing'}
# ---------------------------------------------------------------- what the generic builder must leave to this module
def skip(kind,it):
    w=it.get('wing') if hasattr(it,'get') else None
    if kind in('roof','cylinder') : return (w in WING or w=='MiddleYard') and it.get('mat')!='white'
    if kind=='door': return lite(it)
    if kind=='chimney': return w in WING or w=='MiddleYard'
    if kind=='surround': return w in WING or w=='MiddleYard'
    if kind in('dentils','downpipes'): return True
    if kind=='element' and w=='SiteWalls': return it['z1'] in(4.0,4.12)
    if kind=='element' and w=='MiddleYard': return it['kind']=='Cornice'
    if kind=='element': return w in WING and (it['kind'] in('Portico','Cornice') or (it['kind']=='Trim' and w=='MainHouse'))
    return False
_LF={}
lite=lambda d:d['wing']=='MiddleYard' and d['ext'] and d['floor']==1 and math.dist(d['a'],d['b'])<1.9 and d['a'][1]>32 and not d.get('added')
TRZ=1.28      # underside of the light over the yard doors, same pictures as MYZ in model.py
def leaf(g,i,k,wd,ht):
    """Middle Yard outside doors: vertical boards; the narrower ones stop at a transom under a glazed light"""
    d=g['M']['doors'][i]
    if not d.get('plank') and (d['wing']!='MiddleYard' or not d['ext'] or d['a'][1]<32): return None
    ht=TRZ-d['z0'] if lite(d) else ht;q=(round(wd,2),round(ht,2))
    if q not in _LF:
        b=g['B']();n=max(2,round(wd/.14));b.box((0,-.02,.012),(wd,0,0),(0,.04,0),(0,0,ht-.02),'paint');b.box((wd-.07,-.045,1.0),(.03,0,0),(0,.09,0),(0,0,.10),'iron')
        for j in range(1,n): b.box((wd*j/n-.004,-.0205,.02),(.008,0,0),(0,.041,0),(0,0,ht-.05),'stoned')
        ob=b.obj('yarddoor',None);_LF[q]=ob.data;g['bpy'].data.objects.remove(ob)
    return _LF[q]
def lift(v,T):
    """bake corners that lie inside a neighbouring stone come out black and smear across the face: hold them at .3 of the face's brightest corner. Outside materials only"""
    off=0
    for o in T:
        m=o.data;L=len(m.loops);k=len(m.polygons);st=np.empty(k,np.int32);mi=st.copy();m.polygons.foreach_get('loop_start',st);m.polygons.foreach_get('material_index',mi)
        ok=np.array([bool(x) and x.name in MT for x in m.materials] or [False])[np.clip(mi,0,max(0,len(m.materials)-1))]
        if k and ok.any():
            c=v[off:off+L];n=np.diff(np.append(st,L));pk=np.maximum.reduceat(c[:,:3],st,axis=0);c[:,:3]=np.where(np.repeat(ok,n)[:,None],np.maximum(c[:,:3],np.maximum(np.repeat(pk,n,axis=0),np.percentile(pk[ok],75,axis=0))*.3),c[:,:3])
        off+=L
def extmat(w,f,c,n):
    """outside wall material: wing, floor, mid-point, outward normal"""
    if w=='WestWing' and f==3 and c[0]>4.05: return 'ashlarw'      # over the link's flat roof: outdoors (owner, 2027-01-02)
    if 1.9<c[0]<11.2 and 23.9<c[1]<25.76 or (14.4<c[0]<17.7 and 21.8<c[1]<23.3): return 'plaster'      # link stairwell and back stair window: inside faces
    if w=='MainHouse':
        if f==1: return 'renderE' if c[0]>20 and c[1]<23.2 and n[1]>-.8 else 'cement'
        if n[1]<-.8 and c[1]<.6: return 'render'
        if c[0]>20 and c[1]<23.2: return 'renderE'
        return 'cement'
    if w=='EastWing': return 'ashlark' if f==1 and n[1]>.7 and c[1]>39 and c[0]<16.6 else 'ashlar'
    if w=='MiddleYard': return 'yashlar'
    if w=='WestWing': return 'ashlarw'
    if w=='OuterYard': return 'cement' if c[1]>58.5 and c[0]>-79.8 else 'rubbleg'      # yard house is cement rendered, the ranges are pale coursed granite (tour "Stable yard")
    return 'ashlar'
_ST=None
def stain(P,N):
    """per-corner darkening, sampled from the owner's photographs (stain_ext.npz); 1 where no photo shows the wall"""
    global _ST
    if _ST is None: _ST=dict(np.load(os.path.dirname(os.path.abspath(__file__))+'/stain_ext.npz'))
    o=np.ones((len(P),3),np.float32)
    for k in [k for k in _ST if not k.endswith('_box')]:
        t=_ST[k];ax,c,u0,u1,z0,z1=_ST[k+'_box'];ax=int(ax);u=P[:,1-ax];sg=1 if k in('mhE','ewE','ewN') else -1
        bow=3.1 if k in('mhE','mhW') else .3
        m=(N[:,ax]*sg>.35)&(np.abs(N[:,2])<.3)&(u>u0)&(u<u1)&(P[:,2]>z0-1.2)&(P[:,2]<z1+.1)&((P[:,ax]-c)*sg>-.25)&((P[:,ax]-c)*sg<bow)
        if not m.any(): continue
        x=np.clip((u[m]-u0)/(u1-u0)*t.shape[1]-.5,0,t.shape[1]-1.001);y=np.clip((P[m,2]-z0)/(z1-z0)*t.shape[0]-.5,0,t.shape[0]-1.001);i,j=x.astype(int),y.astype(int);a,b=(x-i)[:,None],(y-j)[:,None]
        o[m]=(t[j,i]*(1-a)+t[j,i+1]*a)*(1-b)+(t[j+1,i]*(1-a)+t[j+1,i+1]*a)*b
    return o
# ---------------------------------------------------------------- geometry helpers
def offs(path,d,closed):
    n=len(path);out=[]
    for i,p in enumerate(path):
        ns=[]
        for a,b in ((i-1,i),(i,i+1)):
            if not closed and (a<0 or b>=n): continue
            a,b=path[a%n],path[b%n];l=math.dist(a,b)
            if l>1e-6: ns.append(((b[1]-a[1])/l,-(b[0]-a[0])/l))
        x,y=sum(q[0] for q in ns)/len(ns),sum(q[1] for q in ns)/len(ns);k=max(x*x+y*y,.25);out.append((p[0]+x/k*d,p[1]+y/k*d))
    return out
def sweep(b,path,prof,m,closed=False,base=0):
    L=[(offs(path,o,closed),base+z) for o,z in prof];n=len(path)
    for (A,za),(C,zc) in zip(L,L[1:]):
        for i in range(n if closed else n-1):
            j=(i+1)%n;q=[(*A[i],za),(*A[j],za),(*C[j],zc),(*C[i],zc)]
            if math.dist(q[0],q[1])>1e-4 or math.dist(q[2],q[3])>1e-4: b.face(q,m)
    if not closed:
        for i,s in ((0,1),(n-1,-1)):
            r=[(*A[i],z) for A,z in L]
            for a,c in zip(r,r[1:]):
                o=(*path[i],a[2]);e=(*path[i],c[2]);q=[o,a,c,e];q=[p for k,p in enumerate(q) if k==0 or math.dist(p,q[k-1])>1e-4]
                if len(q)>2: b._f(q[::-1] if s>0 else q,m)
CORE_=[]      # outlines (rings, holes included) of the ground that lies well inside the building on the principal floor
def _in(x,y): return sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for r in CORE_ for a,b in zip(r,r[1:]+r[:1]))%2==1
def cutpath(path,ops,z0,z1,mg=.1):
    """drop the stretches of a path that run inside the building (where another wing joins on), or that an opening interrupts between z0 and z1"""
    runs=[[]]
    for a,b in zip(path,path[1:]):
        n=max(1,math.ceil(math.dist(a,b)/.05));P=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(n+1)]
        for k in range(n):
            if _in((P[k][0]+P[k+1][0])/2,(P[k][1]+P[k+1][1])/2): runs+=[[]] if runs[-1] else []
            elif not runs[-1]: runs[-1]=[P[k],P[k+1]]
            elif k: runs[-1][-1]=P[k+1]
            else: runs[-1].append(P[1])
    return [q for l in runs if l for q in _cutpath(l,ops,z0,z1,mg)]
def _cutpath(path,ops,z0,z1,mg):
    out=[];cur=[path[0]]
    for a,b in zip(path,path[1:]):
        l=math.dist(a,b);u=((b[0]-a[0])/l,(b[1]-a[1])/l);iv=[]
        for o in ops:
            if o['z1']<z0 or o['z0']>z1: continue
            T=[((p[0]-a[0])*u[0]+(p[1]-a[1])*u[1],abs((p[0]-a[0])*u[1]-(p[1]-a[1])*u[0])) for p in (o['a'],o['b'])]
            if max(t[1] for t in T)<.45: s,e=min(T)[0]-mg,max(T)[0]+mg
            else: continue
            if e>0 and s<l: iv.append((max(s,0),min(e,l)))
        at=lambda t:(a[0]+u[0]*t,a[1]+u[1]*t)
        for s,e in sorted(iv):
            if s>.02: cur.append(at(s))
            if len(cur)>1: out.append(cur)
            cur=[at(e)]
        if math.dist(cur[-1],b)>.02: cur.append(b)
    if len(cur)>1: out.append(cur)
    return out
def up(b,P,m='slate'):
    """roof plane: wound so that it faces up; near-planar polygons only"""
    n=(V(P[1])-V(P[0])).cross(V(P[-1])-V(P[0]))
    b.face(P if n.z>0 else P[::-1],m)
def roll(b,p,q,w=.34,m='leadw',r=.045):
    p,q=V(p),V(q);d=q-p;s=d.cross(V((0,0,1)))
    if s.length<1e-5: return
    s=s.normalized();n=s.cross(d).normalized();f=[(-w/2,-.012),(-r,.02),(-r*.7,.02+r*1.2),(r*.7,.02+r*1.2),(r,.02),(w/2,-.012)]
    for (a,h),(c,k) in zip(f,f[1:]):
        F=[p+s*a+n*h,q+s*a+n*h,q+s*c+n*k,p+s*c+n*k];nn=(F[1]-F[0]).cross(F[3]-F[0]);b.face(F if nn.dot(n)>0 else F[::-1],m)
def clip(P,ax,v,keep):     # keep side: +1 -> coord>=v
    out=[]
    for a,b in zip(P,P[1:]+P[:1]):
        da,db=(a[ax]-v)*keep,(b[ax]-v)*keep
        if da>=0: out.append(a)
        if da*db<0: t=da/(da-db);out.append(tuple(a[i]+(b[i]-a[i])*t for i in range(3)))
    return out
def lathe(b,x,y,prof,m,n=32,cap=False):
    cs=[(math.cos(2*math.pi*i/n),math.sin(2*math.pi*i/n)) for i in range(n)]
    for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
        for i in range(n):
            c,d=cs[i],cs[(i+1)%n];b._f([(x+c[0]*r0,y+c[1]*r0,z0),(x+d[0]*r0,y+d[1]*r0,z0),(x+d[0]*r1,y+d[1]*r1,z1),(x+c[0]*r1,y+c[1]*r1,z1)],m)
    if cap: b._f([(x+c*prof[-1][0],y+d*prof[-1][0],prof[-1][1]) for c,d in cs],m)
def bx(b,x0,x1,y0,y1,z0,z1,m): b.box((min(x0,x1),min(y0,y1),z0),(abs(x1-x0),0,0),(0,abs(y1-y0),0),(0,0,z1-z0),m)
def doric(b,x,y,r,rt,z0,z1,m):
    """Tuscan-Doric column: torus base, shaft with entasis, neck ring, echinus, abacus"""
    s0,s1=z0+.24,z1-.33;pr=[(r*1.38,z0),(r*1.42,z0+.05),(r*1.40,z0+.10),(r*1.26,z0+.15),(r*1.24,z0+.17),(r*1.17,z0+.19),(r*1.05,s0)]
    for i in range(9): t=i/8;pr.append((r+(rt-r)*max(0,(t-.12)/.88)**1.6,s0+.01+(s1-s0-.01)*t))      # straight foot, then a gentle curve in
    pr+=[(rt+.02,s1+.005),(rt+.02,s1+.03),(rt,s1+.035),(rt,s1+.13),(rt+.025,s1+.135),(rt+.03,s1+.16),(rt+.075,s1+.215),(rt+.085,s1+.225)]
    lathe(b,x,y,pr,m);a=rt+.095;bx(b,x-a,x+a,y-a,y+a,s1+.225,z1,m)
def skin(b,x0,x1,z0,z1,y,yb,ops,m='render'):
    H=[(min(o['a'][0],o['b'][0]),max(o['a'][0],o['b'][0]),max(o['z0'],z0),min(o['z1'],z1)) for o in ops if o['z1']>z0 and o['z0']<z1];X=sorted({x0,x1,*[h[i] for h in H for i in(0,1)]});Z=sorted({z0,z1,*[h[i] for h in H for i in(2,3)]})
    for a,c in zip(X,X[1:]):
        for e,f in zip(Z,Z[1:]):
            if not any(h[0]<(a+c)/2<h[1] and h[2]<(e+f)/2<h[3] for h in H): b.face([(a,y,e),(c,y,e),(c,y,f),(a,y,f)],m)
    for a,c,e,f in H:
        b.face([(a,y,e),(a,y,f),(a,yb,f),(a,yb,e)],m);b.face([(c,y,e),(c,yb,e),(c,yb,f),(c,y,f)],m)
        if f<z1-.01: b.face([(a,y,f),(c,y,f),(c,yb,f),(a,yb,f)],m)
        if e>z0+.01: b.face([(a,y,e),(a,yb,e),(c,yb,e),(c,y,e)],m)
    b.face([(x0,y,z0),(x0,y,z1),(x0,yb,z1),(x0,yb,z0)],m);b.face([(x1,y,z0),(x1,yb,z0),(x1,yb,z1),(x1,y,z1)],m)
def mods(b,path,closed,bed,spec,m):
    """scrolled modillion blocks: an upright face with a curved underside"""
    sp,w,d,o,h=spec;n=len(path)
    for i in range(n if closed else n-1):
        a,c=path[i],path[(i+1)%n];l=math.dist(a,c)
        if l<.25: continue
        u=V(((c[0]-a[0])/l,(c[1]-a[1])/l,0));nn=V((u.y,-u.x,0));k=max(1,round(l/sp))
        for j in range(k):
            p=V((*a,bed+o))+u*(l*(j+.5)/k)+nn*.06-u*w/2;A=[p+nn*x+V((0,0,z)) for x,z in ((0,0),(d*.45,.02),(d*.8,h*.35),(d,h*.45),(d,h),(0,h))];C=[q+u*w for q in A]
            b._f(A,m);b._f(C[::-1],m)
            for q in range(4): b._f([A[q],C[q],C[q+1],A[q+1]],m)
# ---------------------------------------------------------------- builders
def tris(g): return sum(len(f)-2 for b in g['bs'].values() for f in b.f)
def build(g):
    n0=tris(g);_build(g)
    if os.environ.get('STONE_COL'): collision(g)
    print('stone triangles',tris(g)-n0+SMOOTH[0])
SMOOTH=[0]
def _build(g):
    global V
    V=g['Vector'];M,bld=g['M'],g['bld'];CORE_[:]=M['core'];OP=[dict(a=k['a'],b=k['b'],z0=k['z0'],z1=k['z1'],wing=k['wing'],floor=k['floor']) for k in M['windows']+M['doors'] if k['ext']]
    def arc(side):       # best circle through the plan's bow points
        R=[p for f in M['foot']['MainHouse3'] for p in f['ext'] if (p[0]>24.1 if side>0 else p[0]<-.3) and p[1]<17];A=np.array([[2*x,2*y,1] for x,y in R]);c=np.linalg.lstsq(A,np.array([x*x+y*y for x,y in R]),rcond=None)[0];r=math.sqrt(c[2]+c[0]**2+c[1]**2);X=MHX if side>0 else 0;dy=math.sqrt(r*r-(X-c[0])**2);a=math.atan2(dy,(X-c[0]))
        k=18;return [(c[0]+r*math.cos(t),c[1]+r*math.sin(t)) for t in ([-a+2*a*i/k for i in range(k+1)] if side>0 else [a+(2*math.pi-2*a)*i/k for i in range(k+1)])]
    aE,aW=arc(1),arc(-1);x0,x1,pj=BRK
    front=[(0,0),(x0,0),(x0,-pj),(x1,-pj),(x1,0),(MHX,0)];MHR=front+aE+[(MHX,MHY),(0,MHY)]+aW          # full ring, counter-clockwise
    low=[(0,MHY)]+aW+front+aE+[(MHX,MHY)];mho=[o for o in OP if o['wing']=='MainHouse'];so=[o for o in mho if abs(o['a'][1])<.1 and x0<o['a'][0]<x1]
    # ---- Main House: breakfront skin, strings, sill course, cornice
    b=bld('MainHouse',2,'Trim')
    for u0,u1,yy,oo in ((x0,x1,-pj,so),(-.012,x0,-.036,[o for o in mho if abs(o['a'][1])<.1 and o['a'][0]<x0]),(x1,MHX+.012,-.036,[o for o in mho if abs(o['a'][1])<.1 and o['a'][0]>x1])):
        skin(bld('MainHouse',3,'Trim'),u0,u1,4.10,MH['bed'],yy,0,oo);skin(b,u0,u1,3.45,4.10,yy,0,[o for o in oo if o['z0']<4]);skin(b,u0,u1,2.4,3.45,yy,0,[],'granite')
    fo=[dict(o,a=(o['a'][0],-pj),b=(o['b'][0],-pj)) if o in so else o for o in mho]
    for prof,z in (([(0,0),(.07,.02),(.07,.10),(.02,.15),(0,.15)],MH['str1'][0]),([(0,0),(.05,.0),(.05,.24),(0,.28)],MH['str2'][0])):
        for p in cutpath(low,fo,z,z+.13): sweep(b,p,prof,'stoneg',base=z)
    for path,m in (([(MHX,0)]+aE+[(MHX,MHY)],'renderE'),(aW+[(0,0)],'cement')):      # wall between the strings: the walls' own corners sit behind the lower string, so the bake made this band black
        for p in cutpath(path,fo,3.6,3.96): sweep(b,p,[(.012,3.595),(.012,3.965)],m)
    for p in cutpath([(MHX,3.0)]+aE+[(MHX,21.5)],mho,.6,.8,.0)+cutpath([(0,21.9)]+aW+[(0,1.6)],mho,.6,.8,.0): sweep(b,p,[(0,0),(.07,.01),(.08,.13),(0,.17)],'stoneg',base=MH['sill1'][0])
    c=bld('MainHouse','Roof','Cornice');sweep(c,MHR,P_MH,'stoneg',True,MH['bed']);sweep(c,MHR,P_MHL,'lead',True,MH['bed'])
    for path,m in ((front,'render'),([(MHX,0)]+aE+[(MHX,MHY)],'renderE'),([(MHX,MHY),(0,MHY)]+aW+[(0,0)],'cement')): sweep(c,path,[(.012,-.62),(.012,0)],m,base=MH['bed'])      # wall between the L3 ceiling and the cornice
    mods(bld('MainHouse','Roof','Dentils'),MHR,True,MH['bed'],MOD['MH'],'stoneg')
    # ---- wings: set-off ledges, cornices, blocking courses
    ewo=[o for o in OP if o['wing']=='EastWing'];wwo=[o for o in OP if o['wing']=='WestWing'];b=bld('EastWing',2,'Trim');led=[(0,-.10),(.07,-.08),(.07,0),(0,.07)]
    for z in (4.01,3.17):
        for p in cutpath(EWR,ewo,z-.05,z+.1): sweep(b,p,led,'stoned' if p[0][1]>39.5 and p[-1][0]<16.4 else 'stoneg',base=z)
    c=bld('EastWing','Roof','Cornice');sweep(c,EWR,P_EW,'stoneg',base=EWBED);sweep(c,EWR[:11],P_EWB(.74),'ashlar',base=EWBED);sweep(c,EWR[10:],P_EWB(.58),'ashlar',base=EWBED);mods(c,EWR,False,EWBED,MOD['EW'],'stoneg')
    b=bld('WestWing',2,'Trim')
    for z in (4.06,3.2):
        for p in cutpath(WWR,wwo,z-.05,z+.1): sweep(b,p,led,'stoneg',base=z)
    c=bld('WestWing','Roof','Cornice');sweep(c,WWR,P_WW,'stoneg',base=WWBED);sweep(c,WWR,[(.33,.24),(.40,.26),(.41,.36),(.34,.38)],'lead',base=WWBED);mods(c,WWR,False,WWBED,(.29,.12,.12,.09,.10),'stoneg')
    # East bay glazed door: stone threshold across the reveal, level with the floor (P web_ext_eastwing_2026.jpg)
    ew=next(d for d in M['doors'] if d['wing']=='EastWing' and d['floor']==1 and d['ext'] and math.dist(((d['a'][0]+d['b'][0])/2,(d['a'][1]+d['b'][1])/2),(25.91,28.591))<.3)
    ea,ec=V((*ew['a'],0)),V((*ew['b'],0));eu=(ec-ea).normalized();eo=V((*ew['out'],0)).normalized()
    ed=(V((*ew['ai'],0))-ea).length;ewid=(ec-ea).length
    tb=bld('EastWing',1,'Trim')
    tb.box(ea-eo*.22+V((0,0,ew['z0']-.35)),eu*ewid,eo*.46,V((0,0,.358)),'stoneg')   # outer stone sill, just under the bottom of the leaves, covering the floorboards
    surrounds(g);roofs(g,MHR,aE,aW);stacks(g);pediment(g);north_portico(g);south_porch(g);plaque(g);garden_door(g);court(g);terrace(g);gsteps(g);yard(g);laundry(g);tunnel(g)
    ex=[p[0] for p in aE];ey=[p[1] for p in aE]
    for x,y,z0,z1,m in PIPES+YPIPES:
        if x>MHX and ey[0]<y<ey[-1]: x=float(np.interp(y,ey[:len(ey)//2+1],ex[:len(ex)//2+1]) if y<ey[len(ey)//2] else np.interp(y,ey[len(ey)//2:],ex[len(ex)//2:]))+.09      # pipes at the bow junctions follow the curve
        b=bld('MiddleYard' if (x,y,z0,z1,m) in YPIPES else 'MainHouse' if y<23.05 else 'EastWing' if x>10 else 'WestWing','Roof','Downpipes');b.cyl(x,y,.05,.05,z0,z1-.25,m,10);b.cyl(x,y,.065,.11,z1-.25,z1-.05,m,10)
        for k in range(int((z1-z0)/1.9)): z=z0+.6+k*1.9;b.cyl(x,y,.064,.064,z,z+.07,m,10)
def surrounds(g):
    M,bld=g['M'],g['bld']
    for k in M['windows']:
        if not k['ext'] or k['wing'] not in WING: continue
        a,c=V((*k['a'],0)),V((*k['b'],0));u=c-a;W=u.length;u/=W;o=V((*k['out'],0));o=(o-u*o.dot(u)).normalized();f=k['floor'];mh=k['wing']=='MainHouse';b=bld(k['wing'],f,'Trim');mid=(a+c)/2;south=mh and abs(k['a'][1])<.1 and abs(k['out'][1])>.8
        if south: off=BRK[2] if BRK[0]<k['a'][0]<BRK[1] else .036;a=a+o*off;c=c+o*off  # S1 fix: all south flank lintels sit proud of y=-0.036 render skin
        z0,z1=V((0,0,k['z0'])),k['z1'];s='stonew' if south else 'stoneg';dep=(V((*k['ai'],0))-V((*k['a'],0))).length;ins=min(.13,dep*.4)       # only the south lintels are painted white
        if f==1 and (mh and mid[0]<.5 or k['wing']=='WestWing' and (abs(mid[1]-23.1)<.3 or abs(mid[1]-41.5)<.3) or k['wing']=='EastWing' and abs(mid[1]-26.25)<.1):      # white bars: fly1_001 (west side, West Wing south), tour ext_westwing_court_wall (north court), ext_court_between_wings_link_north_wall_4k (link)
            n=round(W/.14);h=k['z1']-k['z0']
            for i in range(1,n): b.box(a+u*(W*i/n-.011)+o*.015+z0,u*.022,o*.022,V((0,0,h)),'paint')
            for t in (.25,.75): b.box(a+o*.012+z0+V((0,0,h*t)),u*W,o*.028,V((0,0,.035)),'paint')
        if mh and k['a'][1]>23.3: continue        # yard side: plain openings in the cement, no surround
        if not(mh and f==1): b.box(a-u*.09-o*ins+z0-V((0,0,.16)),u*(W+.18),o*(ins+.10),V((0,0,.16)),'stoneg' if not k['arch'] else 'stoned')     # sill, BA: 16 cm deep
        if mh:      # splayed lintel, BA: 38 cm deep, 13 cm splay each side
            h=.38;F=[a-u*.05+V((0,0,z1)),c+u*.05+V((0,0,z1)),c+u*.19+V((0,0,z1+h)),a-u*.19+V((0,0,z1+h))];G=[p+o*.035 for p in F];r=(G[1]-G[0]).cross(G[2]-G[0]).dot(o)>0
            b.face(G if r else G[::-1],s)
            for i in range(4): j=(i+1)%4;q=[F[i],F[j],G[j],G[i]];b.face(q if r else q[::-1],s)
        for w,fl,p,sd in SHUT:
            if w==k['wing'] and fl==f and math.dist(p,mid[:2])<.6:
                rt=V((0,0,1)).cross(o);A=min((a,c),key=lambda q:q.dot(rt));lw=W*.5;h=z1-k['z0']
                for e in sd:
                    q=A+rt*(-lw-.03 if e<0 else W+.03)+o*.02+z0;b.box(q,rt*.06,o*.04,V((0,0,h)),'paint');b.box(q+rt*(lw-.06),rt*.06,o*.04,V((0,0,h)),'paint')
                    for t,th in ((0,.12),(h*.42,.09),(h-.08,.08)): b.box(q+V((0,0,t)),rt*lw,o*.036,V((0,0,th)),'paint')
                    n=int(h/.075)
                    for i in range(2,n): b.box(q+rt*.06+V((0,0,i*h/n)),rt*(lw-.12),o*.028,V((0,0,.05)),'paint')
def roofs(g,MHR,aE,aW):
    bld=g['bld'];M=g['M'];b=bld('MainHouse','Roof','Roof');X0,Y0,X1,Y1,zr=R_MH['ridge'];x0,y0,x1,y1,zw=R_MH['well'];e,ze=R_MH['eave'];E=[(e,e,ze),(MHX-e,e,ze),(MHX-e,MHY-e,ze),(e,MHY-e,ze)];R=[(X0,Y0,zr),(X1,Y0,zr),(X1,Y1,zr),(X0,Y1,zr)];Wl=[(x0,y0,zw),(x1,y0,zw),(x1,y1,zw),(x0,y1,zw)]
    for i in range(4): j=(i+1)%4;up(b,[E[i],E[j],R[j],R[i]]);up(b,[R[i],R[j],Wl[j],Wl[i]]);roll(b,E[i],R[i]);roll(b,R[i],R[j]);roll(b,R[i],Wl[i],.4,r=.01)
    # lead well with the kerb opening for the stairhall dome (position and size from model.json)
    dc,dr=__import__('detail_stairhall').DOME[:2],2.03;hole=[(dc[0]+dr*math.cos(2*math.pi*i/32),dc[1]+dr*math.sin(2*math.pi*i/32)) for i in range(32)];b.prism([p[:2] for p in Wl],[hole],zw-.05,zw,'lead','lead','lead')
    for y in np.arange(y0+1.2,y1-.5,1.5):       # standing rolls in the lead, kept clear of the dome
        h=math.sqrt(max(0,(dr+.25)**2-(y-dc[1])**2))
        for a,c in ((x0,dc[0]-h),(dc[0]+h,x1)) if h else ((x0,x1),): bx(b,a,c,y-.025,y+.025,zw,zw+.05,'lead')
    for A,ap,rx in ((aE,R_MH['bowE'],X1),(aW,R_MH['bowW'],X0)):      # bows: half cone on a short ridge
        P=[(*p,ze) for p in offs(A,.12,False)];r=(rx,ap[1],ap[2])
        for p,q in zip(P,P[1:]): up(b,[p,q,ap])
        for f in (P[0],P[-1]): up(b,[f,ap,r]);roll(b,f,r,.4,r=.01)
        roll(b,r,ap)
    cx,x_0,x_1=PED['cx'],PED['x0'],PED['x1'];z=PED['z'];yf=-BRK[2]-.33;ap=(cx,yf,PED['apex']);bk=(cx,Y0+.1,PED['apex'])      # pediment roof running back into the south slope
    for f,q in (((x_0,yf,z),(x_0,Y0+.1,z)),((x_1,yf,z),(x_1,Y0+.1,z))): up(b,[f,q,bk,ap])
    roll(b,ap,bk);yv=e+(z-ze)/(zr-ze)*(Y0-e)
    for f in (x_0,x_1): roll(b,(f,yv+.05,z+.03),(cx,Y0,zr),.4,r=.01)
    for u0,u1,k0,k1,sd in ((6.54,7.57,.30,.62,'S'),(9.55,10.45,.18,.55,'S'),(9.35,10.2,.33,.72,'E')):     # rooflights on the inner slopes: AIR, form EST
        if sd=='S': t=lambda k:(Y0+(y0-Y0)*k,zr+(zw-zr)*k);(ya,za),(yb,zb)=t(k0),t(k1);o=V((u0,yb,zb));u=V((u1-u0,0,0));v=V((0,ya-yb,za-zb))
        else: t=lambda k:(X1+(x1-X1)*k,zr+(zw-zr)*k);(ya,za),(yb,zb)=t(k0),t(k1);o=V((yb,u0,zb));u=V((0,u1-u0,0));v=V((ya-yb,0,za-zb))
        n=u.cross(v).normalized();n=n if n.z>0 else -n;b.box(o-n*.03,u,v,n*.13,'paint');f=[o+u*a+v*c+n*.105 for a,c in ((.08,.05),(.92,.05),(.92,.95),(.08,.95))];b.face(f if (f[1]-f[0]).cross(f[2]-f[0]).dot(n)>0 else f[::-1],'iron')
    # ---- East Wing: two north-south ranges, joined at the north, with a lead valley between
    b=bld('EastWing','Roof','Roof');q=R_EW;xw,xe,yr,zr,C,ze=q['xw'],q['xe'],q['y'],q['z'],q['c'],q['eave'];ys=MHY+.02;gx,gy,gz=q['gut'];L,Rr=11.42,23.69;A=(xe,yr,zr);B_=(xw,yr,zr);nw,ne=(16.5,41.04,ze),(Rr,41.04,ze);J=(16.5,39.63,ze);zs=8.76
    b.prism(EWR+[(11.27,23.66)],[],8.55,8.70,'lead','lead',None)
    up(b,[(L,ys,zs),(L,39.63,zs),B_,(xw,ys,zr)]);up(b,[(L,39.63,zs),J,A,B_]);up(b,[(xw,ys,zr),B_,(gx,gy,gz),(gx,ys,gz)]);up(b,[(xe,ys,zr),A,(gx+.5,gy,gz),(gx+.5,ys,gz)]);up(b,[B_,A,(gx+.5,gy,gz),(gx,gy,gz)]);up(b,[(gx,ys,gz),(gx+.5,ys,gz),(gx+.5,gy,gz),(gx,gy,gz)],'lead')
    up(b,[J,nw,C]);up(b,[J,C,A]);up(b,[nw,ne,C]);up(b,[ne,(Rr,ys,ze),(xe,ys,zr),A]);up(b,[ne,A,C])
    for a,c in ((B_,(xw,ys,zr)),(A,(xe,ys,zr)),(A,B_),(A,C),(C,nw),(C,ne),(B_,(L,39.63,zs))): roll(b,a,c)
    for a,c in ((J,A),(B_,(gx,gy,gz)),(A,(gx+.5,gy,gz))): roll(b,a,c,.4,r=.01)
    P=[(x,y,ze) for x,y in offs(EWR[1:5],-.12,False)];ap=q['bay'];r=(xe,ap[1],ap[2])
    for p,s in zip(P,P[1:]): up(b,[p,s,ap]);roll(b,tuple((i+j)/2 for i,j in zip(p,s)),ap,.2)       # each facet has a lead roll up its middle as well
    for f in (P[0],P[-1]): up(b,[f,ap,r]);roll(b,f,r,.4,r=.01)
    for p in P[1:-1]: roll(b,p,ap)
    roll(b,r,ap);bx(b,4.05,11.2,26.12,26.40,8.5,8.82,'ashlar')       # low parapet on the link's yard edge
    # ---- West Wing: hipped ring round a hidden valley; cut back to the Main House wall (snag 22)
    b=bld('WestWing','Roof','Roof');X0,Y0,X1,Y1,zr=R_WW['ridge'];x0,y0,x1,y1,zw=R_WW['well'];ze=R_WW['eave'];E=[(-9.72,22.97,ze),(4.12,22.97,ze),(4.12,41.61,ze),(-9.72,41.61,ze)];R=[(X0,Y0,zr),(X1,Y0,zr),(X1,Y1,zr),(X0,Y1,zr)];W=[(x0,y0,zw),(x1,y0,zw),(x1,y1,zw),(x0,y1,zw)]
    for i in range(4):
        j=(i+1)%4;Q0=[E[i],E[j],R[j],R[i]]
        for Q in (clip(Q0,0,-.03,-1),clip(clip(Q0,0,-.03,1),1,MHY+.02,1)):
            if len(Q)>2: up(b,Q)
        up(b,[R[i],R[j],W[j],W[i]]);roll(b,R[i],R[j]);roll(b,R[i],W[i],.4,r=.01)
        if i!=1: roll(b,E[i],R[i])
    t=(MHY+.05-E[1][1])/(R[1][1]-E[1][1]);roll(b,tuple(E[1][k]+(R[1][k]-E[1][k])*t for k in range(3)),R[1]);up(b,W,'lead')
def stacks(g):
    bld=g['bld']
    for w,x,y,lx,ly,z0,z1,n,k in STK:
        b=bld(w,'Roof','Chimneys');m='stack' if k=='mh' else 'ashlar' if k=='ew' else 'ashlarw';R=lambda e:[(x-lx/2-e,y-ly/2-e),(x+lx/2+e,y-ly/2-e),(x+lx/2+e,y+ly/2+e),(x-lx/2-e,y+ly/2+e)];zt=z1-.44
        if k!='bell': sweep(b,R(0),[(0,z0),(0,zt)],m,True)
        else:       # bellcote: a stack pierced by a pointed-round arch with the bell hung in it (seen through from both sides, 4K)
            hw,s,c=.34,13.0,13.75;K=10;F=[(x-hw,s)]+[(x-hw*math.cos(math.pi*i/K),c+hw*math.sin(math.pi*i/K)) for i in range(K+1)]+[(x+hw,s)]
            for yy,sg in ((y-ly/2,1),(y+ly/2,-1)):
                f=lambda q:b.face([(u,yy,v) for u,v in (q if sg>0 else q[::-1])],m);f([(x-lx/2,z0),(x+lx/2,z0),(x+lx/2,s),(x-lx/2,s)]);f([(x-lx/2,s),(x-hw,s),(x-hw,zt),(x-lx/2,zt)]);f([(x+hw,s),(x+lx/2,s),(x+lx/2,zt),(x+hw,zt)])
                for p,q in zip(F[1:-1],F[2:-1]): f([p,q,(q[0],zt),(p[0],zt)])
            for p,q in zip(F,F[1:]):
                if math.dist(p,q)>1e-6: b.face([(p[0],y-ly/2,p[1]),(p[0],y+ly/2,p[1]),(q[0],y+ly/2,q[1]),(q[0],y-ly/2,q[1])],m)
            bx(b,x-hw,x+hw,y-ly/2,y+ly/2,s-.02,s,m)
            for sx in(-1,1): X=x+sx*lx/2;q=[(X,y-ly/2,z0),(X,y+ly/2,z0),(X,y+ly/2,zt),(X,y-ly/2,zt)];b.face(q if sx>0 else q[::-1],m)
            lathe(b,x,y,[(.20,13.2),(.19,13.24),(.13,13.40),(.11,13.55),(.04,13.62)],'iron',16,True);b.cyl(x,y,.02,.02,13.6,14.08,'iron',8)
        # cap, 4K: bead, small cove, square nosing, then a plain block course with a weathered top
        sweep(b,R(0),[(0,zt),(.03,zt+.02),(.03,zt+.06),(.05,zt+.10),(.13,zt+.17),(.14,zt+.22),(.01,zt+.24),(.01,zt+.37),(-.14,z1)],'stoneg' if k!='mh' else 'stack',True);b.face([(*q,z1) for q in R(-.14)],'stoned')
        for i in range(n):
            t=(i+.5)/n;px,py=(x-lx/2+lx*t,y) if lx>ly else (x,y-ly/2+ly*t)
            if k=='mh':      # 4K: iron-dark pots with a crown of flared spikes and a wire cage; the last one on the south stacks is plain
                pl=n==6 and i==5;lathe(b,px,py,[(.15,z1-.03),(.13,z1+.16),(.145,z1+.17),(.145,z1+.20),(.125,z1+.21),(.13,z1+.25)],'potiron',12,True)
                if not pl:
                    for j in range(8): a=math.pi*j/4;u=V((math.cos(a),math.sin(a),0));s_=V((-u.y,u.x,0))*.035;p=V((px,py,z1+.22))+u*.13;q=p+u*.07+V((0,0,.17));b._f([p-s_,p+s_,q],'potiron');b._f([p+s_,p-s_,q],'potiron')
                for j in range(6): a=math.pi*j/3;u=V((math.cos(a),math.sin(a),0));p=V((px,py,z1+.25))+u*.09;s_=V((-u.y,u.x,0))*.004;q=V((px,py,z1+.55));b._f([p-s_,p+s_,q],'potiron');b._f([p+s_,p-s_,q],'potiron')
            else: lathe(b,px,py,[(.15,z1-.02),(.14,z1+.05),(.115,z1+.09),(.105,z1+.30),(.13,z1+.33),(.13,z1+.37),(.09,z1+.37)],'pot',14,True)
def rake(b,x0,x1,cx,z,za,y,prof,m,f=1):
    """raking cornice: profile (projection towards -y, height square to the slope) along both slopes"""
    for xa,s in ((x0,1),(x1,-1)):
        d=V((cx-xa,0,za-z)).normalized();n=V((-d.z*s,0,abs(d.x)))
        def at(o,h,e): p=V((xa,y-o*f,z))+n*h;t=((cx if e else xa)-p.x)/d.x;return p+d*t
        for (o0,h0),(o1,h1) in zip(prof,prof[1:]):
            q=[at(o0,h0,0),at(o0,h0,1),at(o1,h1,1),at(o1,h1,0)];b.face(q if s*f>0 else q[::-1],m)
def pediment(g):
    b=g['bld']('MainHouse','Roof','Pediment');x0,x1,z,za,cx=(PED[k] for k in('x0','x1','z','apex','cx'));yt=-BRK[2]-.012
    b.face([(x0+.3,yt,z-.02),(x1-.3,yt,z-.02),(cx,yt,za-.12)],'render')
    P=[(0,-.42),(.05,-.40),(.08,-.32),(.09,-.20),(.24,-.20),(.25,-.15),(.32,-.10),(.32,-.05),(.34,0),(.0,-.02)]        # same members as the eaves cornice
    rake(b,x0,x1,cx,z,za,yt,P,'stoneg');k=int(math.hypot(cx-x0,za-z)/MOD['MH'][0])
    for s in (1,-1):       # raking modillions
        d=V((s*(cx-x0),0,za-z));u=d.normalized();n=V((-u.z*s,0,abs(u.x)))
        for i in range(2,k): b.box(V((x0 if s>0 else x1,yt-.05,z))+d*(i/k)-n*.31-u*.055,u*.115,V((0,-.16,0)),n*.11,'stoneg')
    # arms in the tympanum: outline from the solve, carving carried by a texture cut from the 4K still (1.6 x 1.72 m)
    X,Z,r=PED['crest'];K=48;sc=lambda x,zz:((x-X)/1.6+.5,(zz-(Z-.72))/1.72)
    disc=[(X+r*math.cos(2*math.pi*i/K),yt-.055,Z+r*math.sin(2*math.pi*i/K)) for i in range(K)];b._f(disc,'crest',[sc(p[0],p[2]) for p in disc])
    rim=[(r,.0),(r,.085),(r-.05,.10),(r-.07,.055)]
    for (r0,o0),(r1,o1) in zip(rim,rim[1:]):
        for i in range(K):
            f=lambda q,o,t:(X+q*math.cos(t),yt-o,Z+q*math.sin(t));a,c=2*math.pi*i/K,2*math.pi*(i+1)/K;b._f([f(r0,o0,a),f(r0,o0,c),f(r1,o1,c),f(r1,o1,a)][::-1],'stoneg')
    F=[(X+u,yt-.12,Z+v) for u,v in ((-.27,.44),(.27,.44),(.29,.66),(.20,.78),(-.20,.78),(-.29,.66))];b._f(F,'crest',[sc(p[0],p[2]) for p in F])
    for a,c in zip(F,F[1:]+F[:1]): b._f([(a[0],yt,a[2]),(c[0],yt,c[2]),c,a],'stoneg')
def north_portico(g):
    q=NP;b=g['bld']('EastWing','Portico','Portico');cb=g['B']();m='stoneg';w=q['wall'];a0,a1,a2,a3=q['pod_x'];py=q['pod_y'];gd=q['ground'];cy=q['cy']
    bx(b,a0,a1,w,py,gd-.4,q['pod'],'granite');bx(b,a2,a3,w,py,gd-.4,q['pod'],'granite');n=4;h=(q['ped']-gd)/n      # podium each side; platform and three steps between
    for i in range(n):
        y1=py-.03-i*.33;zt=gd+h*(i+1);bx(b,a1,a2,w,y1-.02,gd-.4 if i==0 else zt-h,zt-.05,m);bx(b,a1,a2,w,y1,zt-.05,zt,m)
    bx(b,a0+.02,a1,w,py-1.05,q['pod'],q['ped'],m);bx(b,a2,a3-.02,w,py-1.05,q['pod'],q['ped'],m)
    for x in q['cx']: bx(b,x-.34,x+.34,cy-.34,cy+.34,q['pod'],q['ped'],m);doric(cb,x,cy,q['r'],q['rt'],q['ped'],q['soff'],m)
    def pil(x0,x1,y0,y1):      # square antae and door pilasters: plinth, base, shaft, moulded cap
        z=q['ped'];sweep(b,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[(.05,z),(.05,z+.10),(.03,z+.14),(.0,z+.18),(0,2.36),(.02,2.37),(.02,2.40),(0,2.41),(0,2.50),(.06,2.60),(.07,2.61),(.07,q['soff'])],m,True)
    for x0,x1 in ((17.60,18.02),(22.32,22.74)): pil(x0,x1,w-.02,w+.36)
    for x0,x1 in ((18.36,18.84),(21.45,21.93)): pil(x0,x1,w-.05,w+.07)
    for x0,x1 in ((18.05,18.33),(18.85,18.955),(21.96,22.29)): bx(b,x0,x1,w-.01,w+.03,q['ped'],2.55,m)      # wall in the slits beside the pilasters: its own corners are hidden, so it baked black
    e0,e1,ef=q['ent'];z0=q['soff'];f0,f1=q['frz'];c0z,c1z=q['cor'];ring=[(e1,w),(e1,ef),(e0,ef),(e0,w)]        # runs so that outside is on its right
    sweep(b,ring,[(0,z0),(0,z0+.13),(.012,z0+.13),(.012,f0-.05),(.04,f0-.05),(.04,f0),(0,f0),(0,f1),(.05,f1+.01),(.09,c0z-.01),(.36,c0z),(.37,c0z+.07),(.43,c1z-.05),(.43,c1z),(.06,c1z+.05)],m)
    d=.46;zs=z0+.16;bx(b,e0,e1,ef-d,ef,z0,z0+.02,m);bx(b,e0,e0+d,w,ef-d,z0,z0+.02,m);bx(b,e1-d,e1,w,ef-d,z0,z0+.02,m)        # beams over the columns, then the plain soffit between
    b.face([(e0+d,w,zs),(e0+d,ef-d,zs),(e1-d,ef-d,zs),(e1-d,w,zs)],'ceiling');b.face([(e1-d,ef-d,z0),(e0+d,ef-d,z0),(e0+d,ef-d,zs),(e1-d,ef-d,zs)][::-1],m)
    b.face([(e0+d,w,z0),(e0+d,ef-d,z0),(e0+d,ef-d,zs),(e0+d,w,zs)][::-1],m);b.face([(e1-d,w,z0),(e1-d,ef-d,z0),(e1-d,ef-d,zs),(e1-d,w,zs)],m)
    def trig(p,u,o):          # triglyph over each column with its row of guttae
        for s in(-.10,-.0,.10): b.box(p+u*(s-.035)+V((0,0,f0)),u*.07,o*.022,V((0,0,f1-f0-.03)),m)
        b.box(p-u*.145+V((0,0,f1-.03)),u*.29,o*.03,V((0,0,.03)),m);b.box(p-u*.14+V((0,0,f0-.085)),u*.28,o*.045,V((0,0,.035)),m)
        for i in range(6): b.box(p+u*(-.125+i*.046)+V((0,0,f0-.125)),u*.03,o*.04,V((0,0,.04)),m)
    for x in q['cx']: trig(V((x,ef,0)),V((1,0,0)),V((0,1,0)))
    for y in (cy,w+.25): trig(V((e1,y,0)),V((0,1,0)),V((1,0,0)));trig(V((e0,y,0)),V((0,1,0)),V((-1,0,0)))
    c0,c1,cf=17.60,22.70,45.04;zb,zt=c1z,q['blk'];rg=[(c1,w),(c1,cf),(c0,cf),(c0,w)];sweep(b,rg,[(0,zb),(0,zt-.14),(.02,zt-.13),(.06,zt-.09),(.06,zt-.01),(.0,zt)],m);T=rg;Ti=offs(rg,-.30,False)      # blocking course as a parapet round a lead flat
    for i in range(3): up(b,[(*T[i],zt),(*T[i+1],zt),(*Ti[i+1],zt),(*Ti[i],zt)],m);b.face([(*Ti[i],zb+.1),(*Ti[i+1],zb+.1),(*Ti[i+1],zt),(*Ti[i],zt)][::-1],m)
    fl=[(22.6,41.40),(22.27,41.64),(21.69,42.22),(21.30,42.60)]      # round the canted bay above: a plain rectangle came up through that room's floor
    b.prism([(22.6,cf-.1),(17.6+.1,cf-.1)]+[(40.2-x,y) for x,y in fl]+fl[::-1],[],zb+.10,zb+.12,'lead','lead','lead')
    for s in(-1,1): X=lambda x:20.1+s*(x-20.1);slab(b,[(X(x),y) for x,y in ((22.78,41.1),(22.78,w),(21.3,w),(21.3,42.3))],3.15,zb+.13,'ashlar','lead')      # the wall's flat pieces beside the canted bay stopped .45 under the lead: a hole from both sides (owner, 2027-01-02)
    for x0,x1 in ((17.56,17.96),(18.35,18.73),(21.48,21.89),(22.29,22.74)): bx(b,x0,x1,cf-.02,cf+.05,zb,zt-.12,m);bx(b,x0-.03,x1+.03,cf,cf+.12,zt-.12,zt+.005,m)      # pedestals over the columns
    for y0,y1 in ((44.45,44.99),(w+.02,w+.42)):
        for X,s in ((c0,-1),(c1,1)): bx(b,X,X+s*.05,y0,y1,zb,zt-.12,m);bx(b,X,X+s*.12,y0-.03,y1+.03,zt-.12,zt+.005,m)
    def frame(p,u,o,l,h):     # raised fillet round each sunk panel
        for s,t,a,c in ((0,0,l,.03),(0,h-.03,l,.03),(0,0,.03,h),(l-.03,0,.03,h)): b.box(p+u*s+V((0,0,t)),u*a,o*.02,V((0,0,c)),m)
    for x0,x1 in ((18.05,18.27),(18.84,21.37),(21.98,22.20)): frame(V((x0,cf,zb+.17)),V((1,0,0)),V((0,1,0)),x1-x0,.32)
    for X,s in ((c0,-1),(c1,1)): frame(V((X,w+.55,zb+.17)),V((0,1,0)),V((s,0,0)),1.15,.32)
    for X in (17.80,22.55):      # side balustrades between the antae and the front columns, BA: rail top -.15, baluster foot -.72
        y0,y1=w+.36,cy-.30;bx(b,X-.14,X+.14,y0,y1,q['ped'],-.80,m);bx(b,X-.12,X+.12,y0,y1,-.80,-.72,m);bx(b,X-.10,X+.10,y0,y1,-.28,-.22,m);bx(b,X-.15,X+.15,y0,y1,-.22,-.15,m);k=7
        for i in range(k): lathe(cb,X,y0+(y1-y0)*(i+.5)/k,[(.060,-.72),(.060,-.695),(.035,-.68),(.05,-.64),(.068,-.58),(.060,-.52),(.036,-.44),(.030,-.38),(.048,-.355),(.036,-.335),(.055,-.31),(.06,-.28)],'stonew',14)
    # doorcase and door
    d0,d1,dz,tr,dt=q['door'];J=g['bld']('EastWing',1,'Walls')
    for x0,x1 in ((18.70,d0),(d1,21.42),(d0,d1)): bx(J,x0,x1,w-.42,w-.39,-.98 if x0!=d0 else dt,3.2,'plaster')      # plastered on the hall's side: no longer hidden by the pair of doors the owner took out, 2027-01-02
    for x0,x1 in ((18.70,d0),(d1,21.42)): bx(J,x0,x1,w-.39,w-.001,-.98,3.2,'ashlar')      # the plan leaves a 2.4 m gap here: jambs closed to the photographed width
    bx(J,d0,d1,w-.39,w-.001,dt,3.2,'ashlar')
    for x0,x1 in ((17.42,18.71),(21.41,22.78)): bx(J,x0,x1,w-.30,w-.002,-.98,3.2,'ashlar')       # flat wall each side; the plan shows the bay's canted walls here
    for x0,x1,s in ((d0-.24,d0,-1),(d1,d1+.24,1)):
        bx(b,x0,x1,w,w+.05,dz,dt+.24,m);xo=x0 if s<0 else x1;bx(b,xo-.035,xo+.035,w,w+.085,dz,dt+.24,m);bx(b,xo+(s*.12)-.10,xo+(s*.12)+.10,w,w+.075,dt-.22,dt+.26,m)      # eared architrave
    bx(b,d0-.24,d1+.24,w,w+.05,dt,dt+.24,m);bx(b,d0-.40,d1+.40,w,w+.10,dt+.17,dt+.25,m);bx(b,d0-.02,d1+.02,w-.40,w+.06,q['ped'],dz+.03,m)
    j=g['bld']('EastWing',1,'Joinery');yy=w-.16
    for x0,x1,z_0,z_1 in ((d0,d0+.06,tr,dt),(d1-.06,d1,tr,dt),(d0,d1,dt-.09,dt),(d0,d1,tr,tr+.11)): bx(j,x0,x1,yy-.06,yy+.08,z_0,z_1,'paint')
    for x0,x1,z_0,z_1 in ((d0+.06,d0+.17,tr+.11,dt-.09),(d1-.17,d1-.06,tr+.11,dt-.09),(d0+.06,d1-.06,tr+.11,tr+.19),(d0+.06,d1-.06,dt-.17,dt-.09)): bx(j,x0,x1,yy-.02,yy+.04,z_0,z_1,'paint')
    g['bld']('EastWing',1,'Glass').face([(d1-.1,yy,tr+.15),(d0+.1,yy,tr+.15),(d0+.1,yy,dt-.12),(d1-.1,yy,dt-.12)],'glass')
    smooth(cb,'EastWing_Portico_Columns',g['node']('EastWing','Portico'))
def south_porch(g):
    q=SP;b=g['bld']('MainHouse','Portico','Portico');cb=g['B']();m='stoneg';pb=-BRK[2]
    for i,(x0,x1,y,z) in enumerate(q['steps']): bx(b,x0+.02,x1-.02,y+.02,pb,0.0,z-.04,m);bx(b,x0,x1,y,pb,z-.04,z,m)  # S2 fix: solid masonry plinth down to z=0.0 so steps never float
    for ax0,ax1,ay0,ay1 in ((0.0,5.42,-0.52,0.04),(5.38,18.52,pb-0.52,pb+0.04),(18.48,24.0,-0.52,0.04)): bx(b,ax0,ax1,ay0,ay1,q['ground']-.08,q['ground']+.03,'granite')  # S2 fix: slim 0.52m paved granite apron strip on graded driveway
    bx(b,11.1,12.7,pb,.3,3.3,3.545,m)       # threshold across the breakfront's depth
    for x in q['cx']: doric(cb,x,q['cy'],q['r'],q['rt'],q['z0'],q['soff'],'stonew');bx(b,x-.20,x+.20,pb-.10,pb,q['z0'],q['soff'],m);bx(b,x-.25,x+.25,pb-.14,pb,q['soff']-.14,q['soff'],m);bx(b,x-.24,x+.24,pb-.13,pb,q['z0'],q['z0']+.16,m)
    x0,x1,y=q['ent'];z=q['soff'];sweep(b,[(x0,pb),(x0,y),(x1,y),(x1,pb)],[(0,z),(0,z+.06),(.02,z+.07),(.02,z+.10),(0,z+.11),(0,q['frz']-.03),(.05,q['frz']),(.07,q['frz']+.04),(.20,q['frz']+.05),(.21,q['frz']+.12),(.25,q['cor']),(0,q['cor'])],m)
    b.face([(x0,y,z),(x0,pb,z),(x1,pb,z),(x1,y,z)],m);k=46
    for i in range(k): b.box(V((x0+(x1-x0)*(i+.25)/k,y,z+.12)),V(((x1-x0)/k*.5,0,0)),V((0,-.012,0)),V((0,0,q['frz']-z-.16)),m)       # fluted frieze
    for X,s in ((x0,-1),(x1,1)):
        for i in range(24): b.box(V((X,y+(pb-y)*(i+.25)/24,z+.12)),V((0,(pb-y)/24*.5,0)),V((s*.012,0,0)),V((0,0,q['frz']-z-.16)),m)
    c0,c1,cy=q['corx'];cx=(c0+c1)/2;b.face([(c0+.25,y-.01,q['cor']),(c1-.25,y-.01,q['cor']),(cx,y-.01,q['ridge']-.25)],m)
    rake(b,c0,c1,cx,q['cor']+.05,q['ridge']-.06,y,[(0,-.24),(.05,-.22),(.06,-.17),(.17,-.16),(.18,-.09),(.23,-.04),(.23,0)],m)
    for i in range(40): x=c0+.28+(c1-c0-.56)*i/39;b.box(V((x-.022,y-.07,q['frz']-.005)),V((.044,0,0)),V((0,-.05,0)),V((0,0,.05)),m)        # dentils, level and raking
    zr,ze=q['ridge'],q['cor']+.04
    for s in (1,-1):
        d=V((s*(cx-c0),0,zr-.06-q['cor']-.05));u=d.normalized();n=V((-u.z*s,0,abs(u.x)))
        for i in range(4,22): b.box(V((c0 if s>0 else c1,y-.06,q['cor']+.05))+d*(i/22)-n*.225-u*.02,u*.04,V((0,-.05,0)),n*.05,m)
    for xx in (c0-.04,c1+.04): up(b,[(xx,cy-.05,ze),(cx,cy-.05,zr),(cx,pb,zr),(xx,pb,ze)],'lead');f=[(xx,cy-.05,ze),(cx,cy-.05,zr),(cx,cy-.05,zr-.07),(xx,cy-.05,ze-.05)];b.face(f if xx>cx else f[::-1],'lead')
    roll(b,(cx,cy-.05,zr),(cx,pb,zr))
    lx,ly=11.86,-1.2;s=.11;b.prism([(lx-s,ly-s),(lx+s,ly-s),(lx+s,ly+s),(lx-s,ly+s)],[],6.02,6.36,'pot','iron','iron');lathe(b,lx,ly,[(.20,6.36),(.05,6.52),(.012,6.54),(.012,z)],'iron',8)       # hanging lantern, 4K
    for X in(-s,s):
        for Y in(-s,s): bx(b,lx+X-.012,lx+X+.012,ly+Y-.012,ly+Y+.012,6.0,6.37,'iron')
    smooth(cb,'MainHouse_Portico_Columns',g['node']('MainHouse','Portico'))
def plaque(g):
    b=g['bld']('EastWing',1,'Trim');y=39.78;m='stoned'       # inscribed panel under a stepped hood between the arched windows, BA; the lettering cannot be read
    bx(b,13.84,14.82,y,y+.03,1.39,2.15,m);bx(b,13.67,15.03,y,y+.10,2.20,2.31,m);bx(b,11.27,16.35,y,y+.06,-1.9,-1.34,m)
    for x0,x1 in ((13.67,13.78),(14.92,15.03)): bx(b,x0,x1,y,y+.08,1.60,2.20,m)
    for x0,x1 in ((11.30,13.67),(15.03,16.33)): bx(b,x0,x1,y,y+.08,1.46,1.60,m)
def garden_door(g):
    """West Wing south side: half-glazed double door up five steps. Fixed: the floor level behind it is not known, so the wall is left closed."""
    q=WDOOR;b=g['bld']('WestWing',1,'Trim');x0,x1,y,z0,z1=(q[k] for k in('x0','x1','y','z0','z1'));yf=y-.02;h=(z0-q['ground'])/q['n']
    for i in range(q['n']): k=q['n']-1-i;bx(b,x0-.25-.0*i,x1+.25,y-.45-.30*k,y,q['ground']-.3 if i==0 else q['ground']+h*i,q['ground']+h*(i+1),'stoneg')
    bx(b,x0,x1,yf-.03,y,z0,z1,'paint');mx=(x0+x1)/2
    for s0,s1 in ((x0+.05,mx-.02),(mx+.02,x1-.05)):
        w=s1-s0;bx(b,s0+.07,s1-.07,yf-.036,yf-.03,z0+.72,z1-.12,'iron')
        for i in range(1,2): bx(b,s0+w/2-.012,s0+w/2+.012,yf-.045,yf-.03,z0+.72,z1-.12,'paint')
        for i in range(1,4): z=z0+.72+(z1-z0-.84)*i/4;bx(b,s0+.07,s1-.07,yf-.045,yf-.03,z-.012,z+.012,'paint')
        bx(b,s0+.09,s1-.09,yf-.042,yf-.03,z0+.14,z0+.56,'paint')
    bx(b,mx-.02,mx+.02,yf-.05,yf-.03,z0,z1,'paint')
def slab(b,P,z0,z1,m,mt=None):
    """prism from an open or closed ring given counter-clockwise or not"""
    if sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(P,P[1:]+P[:1]))<0: P=P[::-1]
    b.prism([list(p) for p in P],[],z0,z1,m,mt or m,mt or m)
#   screen wall: pier corner and heights solved from North Entrance (+-6 cm) and North View; curve from the plan; arch proportions from the two 2026 web photographs (+-.2)
SW_=dict(outer=[(12.15,39.78),(12.15,41.40),(7.23,41.40),(7.23,43.05),(7.08,44.53),(6.70,46.68),(6.34,48.10),(5.90,49.50),(5.22,51.20),(4.45,52.81),(3.71,54.12),(2.85,55.45),(1.94,56.63),(1.06,57.67),(-.38,59.15),(-2.11,60.63),(-3.89,61.90),(-4.95,62.55),(-5.50,62.63)],t=.62,ground=-1.75,string=1.55,top=2.19,gate=(-8.95,-6.15,.55,.65))
CT=dict(top=.55,ground=-1.80,door=(-8.65,-7.70,.25))      # court wall north of the West Wing, North View +-.25
def gates(ir,x0,x1,y,zg,top):
    """pair of plain iron gates with a ring frieze at the foot; top(x) gives the rail height"""
    cx=(x0+x1)/2;hw=(x1-x0)/2-.05;n=round(hw/.12)
    for s in (-1,1):
        xs=[cx+s*(.02+(hw-.02)*i/n) for i in range(n+1)]
        for i,x in enumerate(xs): t=.022 if i in(0,n) else .011;bx(ir,x-t,x+t,y-t,y+t,zg,top(x),'iron')
        for a,c in zip(xs,xs[1:]):
            ir.box((a,y-.014,top(a)-.03),(c-a,0,top(c)-top(a)),(0,.028,0),(0,0,.03),'iron');m=(a+c)/2
            for t in np.arange(0,2*math.pi,math.pi/6): bx(ir,m+.055*math.cos(t)-.008,m+.055*math.cos(t)+.008,y-.008,y+.008,zg+.08+.055*math.sin(t)-.008,zg+.08+.055*math.sin(t)+.008,'iron')
        for z in (zg,zg+.14,zg+1.25): bx(ir,min(xs[0],xs[-1]),max(xs[0],xs[-1]),y-.014,y+.014,z,z+.03,'iron')
def court(g):
    """curved screen wall with its gateway, court wall and plank door, wedge store, north door of the West Wing"""
    bld=g['bld'];q=SW_;b=bld('SiteWalls',1,'Walls');c=bld('SiteWalls',1,'Coping');z0,zs,zt=q['ground']-.6,q['string'],q['top'];O=q['outer']
    prof=[(.05,z0),(.05,q['ground']+.28),(0,q['ground']+.32),(0,zs)];top=[(0,zs),(.05,zs+.02),(.07,zs+.07),(.13,zs+.12),(.13,zs+.17),(.02,zs+.20)];cap=[(.02,zs+.20),(.02,zt-.13),(.07,zt-.12),(.07,zt-.02),(.03,zt)]
    I=offs(O,-q['t'],False);I[0]=(12.15-q['t'],39.78);k=3;sweep(b,O[:k],prof,'ashlark');sweep(b,O[k-1:],prof,'ashlarw');sweep(c,O,top,'stoneg');sweep(c,O,cap,'mossy')
    for i in range(len(O)-1): b.face([(*I[i+1],z0),(*I[i],z0),(*I[i],zt),(*I[i+1],zt)],'ashlarw');up(c,[(*offs(O,.03,False)[i],zt),(*offs(O,.03,False)[i+1],zt),(*I[i+1],zt+.03),(*I[i],zt+.03)],'mossy')
    xa,xb,sp,rs=q['gate'];yo,yi=62.63,62.63-q['t'];K=16;A=[(xa+(xb-xa)*(1-math.cos(math.pi*i/K))/2,sp+rs*math.sin(math.pi*i/K)) for i in range(K+1)];xl=-9.62      # gateway: elliptical arch between pilasters
    for yy,s in ((yo,-1),(yi,1)):
        f=lambda P:b.face([(x,yy,z) for x,z in (P if s>0 else P[::-1])],'ashlarw')
        f([(xl,z0),(xa,z0),(xa,zt),(xl,zt)]);f([(xb,z0),(-5.5,z0),(-5.5,zt),(xb,zt)])
        for p,r in zip(A,A[1:]): f([p,r,(r[0],zt),(p[0],zt)])
        for p,r in zip(A,A[1:]):      # plain raised archivolt
            n=lambda a,d:(a[0]+(a[0]-(xa+xb)/2)/1.4*d,a[1]+(a[1]-sp)/rs*d+(0 if a[1]>sp else 0));P=[p,r,n(r,.2),n(p,.2)];yq=yy-s*.025;c.face([(x,yq,z) for x,z in (P if s>0 else P[::-1])],'stoneg')
    for p,r in zip(A,A[1:]): b.face([(p[0],yi,p[1]),(p[0],yo,p[1]),(r[0],yo,r[1]),(r[0],yi,r[1])][::-1],'ashlarw')
    for X,s in ((xa,1),(xb,-1)): F=[(X,yi,z0),(X,yo,z0),(X,yo,sp),(X,yi,sp)];b.face(F[::-1] if s>0 else F,'ashlarw')
    gt=[(-5.5,yo),(xl,yo)];sweep(c,gt,top,'stoneg');sweep(c,gt,cap,'mossy');up(c,[(-5.5,yo+.03,zt),(xl,yo+.03,zt),(xl,yi,zt),(-5.5,yi,zt)],'mossy')
    for x0,x1 in ((xl,xa+.02),(xb-.02,-5.5)):      # pilasters with a small cap, granite wheel guards at the foot
        bx(b,x0,x1,yo,yo+.09,z0,zs-.22,'ashlarw');bx(c,x0-.02 if x0>xl else x0,x1+.04,yo,yo+.14,zs-.22,zs-.06,'stoneg');bx(b,x0,x1,yo,yo+.05,zs-.06,zs,'stoneg')
    for X in (xa+.10,xb-.10): lathe(c,X,yo+.05,[(.20,z0),(.19,q['ground']+.35),(.13,q['ground']+.52),(.05,q['ground']+.58)],'stoneg',12,True)
    cx=(xa+xb)/2;gates(bld('SiteWalls',1,'Gates'),xa,xb,yi+.2,q['ground']+.06,lambda x:max(sp+.02,sp+rs*math.sqrt(max(0,1-((x-cx)/1.4)**2))-.10))
    # court wall and plank door
    bld('WestWing',1,'Trim').face([(-9.65,30.40,1.80),(-9.65,23.02,1.80),(-9.65,23.02,3.05),(-9.65,30.40,3.05)],'ashlarw')      # over the yard corridor's lean-to roof the wall is outside again: stone, not plaster
    d0,d1,dz=CT['door'];gd,ct=CT['ground'],CT['top'];w=bld('WestWing',1,'Trim')
    for x0,x1,z_0 in ((-9.60,d0,gd-.5),(d1,-2.38,gd-.5),(d0,d1,dz)): bx(w,x0,x1,45.70,46.22,z_0,ct-.10,'ashlark')
    bx(w,-9.60,-2.38,45.62,46.30,ct-.10,ct,'mossy');bx(w,d0-.1,d1+.1,45.68,46.26,dz,dz+.16,'stoned');bx(w,d0,d1,45.70,46.22,gd-.5,-1.62,'stoneg')      # the gate hangs here: model.py, WestWing-L1-extdoor-gate
    P=[(4.12,41.5),(4.12,44.06),(2.4,46.2),(-2.40,46.2),(-2.40,42.60)];sweep(w,P,[(.035,gd-.6),(.035,.0),(0,.03)],'ashlark')
    slab(bld('SiteWalls',1,'Roof'),[(8.6,39.80),(11.6,39.80),(11.6,40.85),(8.6,40.85)],2.0,2.12,'ashlarw','mossy');bx(b,8.6,9.05,39.80,41.0,z0,2.0,'ashlarw')       # the pier is the end of a small roofed lobby, North View
    # wedge store behind the screen wall: outline North View +-.5, with two glazed ridges
    rf=bld('SiteWalls',1,'Roof');back=[(2.35,55.0),(1.0,56.75),(-.75,58.55),(-2.35,59.95)];fr=[(-3.2,58.5),(-1.9,57.4),(-1.1,56.2),(-.35,55.5),(.0,55.7),(1.35,54.2)];P=back+fr;slab(rf,P,gd-.4,1.55,'ashlarw','lead')
    fr2=[back[-1]]+fr+[back[0]];sweep(rf,fr2[::-1] if False else fr2,[(0,1.5),(0,1.78),(-.28,1.78),(-.28,1.5)],'stoneg')
    for x,y in ((-1.35,58.05),(-.35,57.1)): lathe(rf,x,y,[(.55,1.55),(.55,1.75),(.02,2.05)],'glass' if False else 'leadw',4)
# ---------------------------------------------------------------- Middle Yard. C = Survey C (solved owner photo, +-7 cm in the yard; E = by eye); PLAN for wall planes
YL=dict(set=-.10,band=(2.37,2.67),bed=6.0,top=6.43,ridge=8.10,sill=(3.90,5.30),wall=1.30)
YF=dict(Sin=('y',1,38.55,-38.76,-17.18,'yashlar'),Ein=('x',-1,-17.18,38.55,64.28,'yashlar'),Win=('x',1,-38.76,38.55,64.28,'yashlar'),Smid=('y',-1,30.66,-38.95,-17.05,'yashlar'),SgW=('y',-1,30.36,-46.60,-38.95,'yashlar'),SgE=('y',-1,30.36,-17.05,-9.60,'yashlar'),
 Eout=('x',1,-9.50,41.52,64.28,'rubbleg'),Wout=('x',-1,-46.60,30.36,64.28,'rubbleg'),NgE=('y',1,64.28,-17.18,-9.50,'yashlar'),NgW=('y',1,64.28,-46.60,-38.76,'yashlar'))      # facing axis, sign, plane, from, to, stone
YB=[('Sin',-23.10,1.09,*YL['sill']),('Sin',-32.80,1.09,*YL['sill']),('Ein',58.6,1.09,*YL['sill']),('Win',58.5,1.09,*YL['sill']),('NgE',-11.45,1.15,.2,2.1),('NgE',-15.05,1.15,.2,2.1),('Wout',33.0,1.1,*YL['sill'])]       # blind panels, C
YPIPES=[(x,30.56 if -38.9<x<-17.1 else 30.26,1.5,6.0,'pipered') for x in(-38.75,-24.4,-17.25,-9.8)]+[(-27.0,38.54,-1.1,6.0,'pipered'),(-17.22,38.58,-1.1,6.0,'pipe'),(-38.72,38.58,-1.1,6.0,'pipe'),(-17.19,61.0,-1.1,6.0,'pipe'),(-17.19,49.0,-1.1,6.0,'pipered'),(-17.19,63.9,-1.1,6.0,'pipe'),(-38.75,48.8,-1.1,6.0,'pipe'),(-38.75,49.15,-1.1,6.0,'pipe'),(-9.41,52.0,-1.6,6.0,'stoned'),(-9.41,52.4,-1.6,6.0,'stoned'),(-46.62,44.6,-.6,6.0,'pipered'),(-46.62,53.0,-.6,6.0,'pipered')]
YSTK=[(x,y,lx,ly,z,n) for x,p in((-13.30,(2,3,0,2)),(-42.68,(2,2,0,3))) for (y,lx,ly,z),n in zip(((63.5,1.25,.75,9.55),(53.6,1.25,.75,9.55),(47.4,2.0,.85,9.0),(41.3,1.3,.85,11.25)),p)]+[(-39.0,34.55,.85,1.3,11.25,2),(-17.0,34.55,.85,1.3,11.25,4)]       # x,y,size,cap z,pots; sizes EST from SW View
YGATE=dict(x0=-31.80,x1=-27.40,pw=1.06,y=(63.17,63.80),wall=1.30,pier=1.45)       # C +-.3; wall line from the plan
def yard(g):
    M,bld=g['M'],g['bld'];YL['set']=M['ground']['courts']['middle']+.03;OPS=M['windows']+M['doors'];wl=bld('MiddleYard',1,'Cladding');wu=bld('MiddleYard',2,'Cladding');tr=bld('MiddleYard',2,'Trim');t1=bld('MiddleYard',1,'Trim');rf=bld('MiddleYard','Roof','Roof');co=bld('MiddleYard','Roof','Cornice')
    def F(b,P,o,m):
        n=(V(P[1])-V(P[0])).cross(V(P[-1])-V(P[0]));b.face(P if n.dot(V(o))>0 else P[::-1],m)
    for name,(ax,s,pl,u0,u1,m) in YF.items():
        i=0 if ax=='y' else 1;pt=lambda u,d,z:(u,d,z) if ax=='y' else (d,u,z);out=pt(0,s,0) if ax=='y' else (s,0,0);ue=(1,0,0) if ax=='y' else (0,1,0);H=[]
        for o in OPS:
            if abs(o['out'][1-i])<.7: continue
            d=(o['a'][1-i]+o['b'][1-i])/2;c=(o['a'][i]+o['b'][i])/2
            if (abs(d-pl)<.75 or abs(d-pl)<1.1 and o['wing']=='MiddleYard') and u0<c<u1 and (o['wing'] in('MiddleYard','OuterYard') or o['name'].endswith('leanto')): H.append((min(o['a'][i],o['b'][i]),max(o['a'][i],o['b'][i]),o['z0'],o['z1'],d,0,o))
        H.sort(key=lambda h:abs(h[4]-pl));H=[h for n,h in enumerate(H) if not any(abs(h[0]+h[1]-k[0]-k[1])<1 and h[2]<k[3] and h[3]>k[2] for k in H[:n])]      # inner splays of the same opening
        for f,c,w_,a,e in YB:
            if f==name: H.append((c-w_/2,c+w_/2,a,e,pl-s*.09,1,None))
        for lo,hi,b in ((-1.75,3.30,wl),(3.30,YL['bed']+.02,wu)):
            U=sorted({u0,u1,*([-12.62] if name=='SgE' else [37.2,43.64] if name=='Wout' else [52.3] if name=='Eout' else []),*[h[j] for h in H for j in(0,1) if u0<h[j]<u1]});Z=sorted({lo,hi,*([1.85] if name=='SgE' and lo<1.85 else [3.7] if name=='Wout' and hi>3.7 else []),*[h[j] for h in H for j in(2,3) if lo<h[j]<hi]})
            for a,c in zip(U,U[1:]):
                for e,f in zip(Z,Z[1:]):
                    if name=='SgE' and b is wl and a>-12.7 and f<1.9: continue      # the yard corridor runs on through here to the kitchen passage, up to its low roof
                    if name=='Wout' and 37.2<(a+c)/2<43.64 and f<3.75: continue      # the laundry house stands against it
                    if not any(h[0]<(a+c)/2<h[1] and h[2]<(e+f)/2<h[3] for h in H): F(b,[pt(a,pl,e),pt(c,pl,e),pt(c,pl,f),pt(a,pl,f)],out,'yashlar' if name=='Eout' and (b is wu or a<52.2) else m)       # Eout: ashlar above and along the south part, slaty rubble below in the north part (tour ext_westwing_court_yardrange, ext_north_arch_yardrange)
        for a,c,e,f,d,bl,o in H:
            b=wu if e>3.2 else wl;e=max(e,-1.75)
            for P,n in (([pt(a,pl,e),pt(a,pl,f),pt(a,d,f),pt(a,d,e)],ue),([pt(c,pl,e),pt(c,pl,f),pt(c,d,f),pt(c,d,e)],[-q for q in ue]),([pt(a,pl,f),pt(c,pl,f),pt(c,d,f),pt(a,d,f)],(0,0,-1)),([pt(a,pl,e),pt(c,pl,e),pt(c,d,e),pt(a,d,e)],(0,0,1))): F(b,P,n,'stoneg')
            if bl: F(b,[pt(a,d,e),pt(c,d,e),pt(c,d,f),pt(a,d,f)],out,'yashlar')
            if e>-1.0: T=tr if e>3.2 else t1;T.box(V(pt(a-.09,min(pl,pl+s*.08),e-.15)),V(ue)*(c-a+.18),V(pt(0,.08+.0,0)),V((0,0,.15)),'stoneg')
    # cart bays: one granite lintel band, square granite piers between the openings (centres from the openings themselves)
    y=YF['Sin'][2];z0,z1=YL['band'];bx(t1,-38.76,-17.18,y,y+.06,z0,z1,'stoneg')
    D=sorted((min(o['a'][0],o['b'][0]),max(o['a'][0],o['b'][0])) for o in M['doors'] if o['wing']=='MiddleYard' and o['ext'] and o['floor']==1 and o['out'][1]>.8 and 37<o['a'][1]<39)
    for p,r in zip(D,D[1:]): bx(t1,p[1],r[0],y,y+.04,-1.75,z0,'stoneg')
    bx(t1,-38.76,-17.18,y+.02,y+1.1,YL['set']-.3,YL['set']+.03,'kerb')       # flagged strip along the bays
    # cornice round everything, gables, roofs
    P=[(-9.50,41.52),(-9.50,64.28),(-17.18,64.28),(-17.18,38.55),(-38.76,38.55),(-38.76,64.28),(-46.60,64.28),(-46.60,30.36),(-38.95,30.36),(-38.95,30.66),(-17.05,30.66),(-17.05,30.36),(-9.60,30.36)]
    h=YL['top']-YL['bed'];sweep(co,P,[(0,0),(.03,.02),(.05,.09),(.05,.17),(.13,.23),(.21,.31),(.22,.40),(.14,h)],'stoneg',base=YL['bed']);sweep(co,P,[(.14,h),(.13,h+.02),(-.2,h+.05)],'leadw',base=YL['bed'])
    ze,zr=YL['top'],YL['ridge'];xw,xe=(-46.60-38.76)/2,(-17.07-9.55)/2;yr=(30.66+38.55)/2
    for x,a,c in ((xw,-46.68,-38.69),(xe,-17.25,-9.40)):
        ya,yb=30.20,64.36;up(rf,[(a,ya,ze),(x,ya,zr),(x,yb,zr),(a,yb,ze)]);up(rf,[(c,ya,ze),(c,yb,ze),(x,yb,zr),(x,ya,zr)]);roll(rf,(x,ya,zr),(x,yb,zr))
    up(rf,[(-38.69,30.50,ze),(-17.25,30.50,ze),(xe,yr,zr),(xw,yr,zr)]);up(rf,[(-38.69,38.61,ze),(xw,yr,zr),(xe,yr,zr),(-17.25,38.61,ze)]);roll(rf,(xw,yr,zr),(xe,yr,zr))
    for p,q in (((-38.69,30.5,ze),(xw,yr,zr)),((-17.25,30.5,ze),(xe,yr,zr)),((-38.69,38.61,ze),(xw,yr,zr)),((-17.25,38.61,ze),(xe,yr,zr))): roll(rf,p,q,.36,r=.01)
    for x in (-22.3,-25.4,-33.2,-35.6): k0,k1=.38,.62;f=lambda k:(yr+(38.61-yr)*k,zr+(ze-zr)*k);(ya,za),(yb,zb)=f(k0),f(k1);rf.box((x,yb,zb+.02),(.62,0,0),(0,ya-yb,za-zb),(0,0,.09),'paint');up(rf,[(x+.06,yb-.06,zb+.13),(x+.56,yb-.06,zb+.13),(x+.56,ya+.06,za+.10),(x+.06,ya+.06,za+.10)],'iron')      # small rooflights, C (count and spacing EST)
    pr=[(0,-.34),(.04,-.32),(.05,-.22),(.13,-.16),(.21,-.09),(.22,0),(.16,.03),(-.15,.03)]
    for x0,x1,y,s,kind in ((-46.60,-38.95,30.36,1,'spokes'),(-17.05,-9.60,30.36,1,'blind'),(-17.18,-9.50,64.28,-1,'dark'),(-46.60,-38.76,64.28,-1,'blind')):
        cx=(x0+x1)/2;za=8.45;F(co,[(x0,y,ze),(x1,y,ze),(cx,y,za-.1)],(0,-s,0),'yashlar');rake(co,x0-.16,x1+.16,cx,ze+.06,za,y,pr,'stoneg',s);zc,r=7.22,.42;K=28;c=lambda q,o,i:(cx+q*math.cos(2*math.pi*i/K),y-s*o,zc+q*math.sin(2*math.pi*i/K))
        for (r0,o0),(r1,o1) in zip([(r+.14,0),(r+.14,.04),(r+.02,.05),(r,.01)],[(r+.14,.04),(r+.02,.05),(r,.01)]):
            for i in range(K): F(co,[c(r0,o0,i),c(r0,o0,i+1),c(r1,o1,i+1),c(r1,o1,i)],(0,-s,.0) if o0!=0 else (math.cos(2*math.pi*i/K),0,math.sin(2*math.pi*i/K)),'stoneg')
        F(co,[c(r,.012,i) for i in range(K)],(0,-s,0),'iron' if kind!='blind' else 'yashlar')
        if kind=='spokes':
            for i in range(6): t=math.pi*i/3;d=V((math.cos(t),0,math.sin(t)));n=V((-d.z,0,d.x))*.022;co.box(V((cx,y-.035,zc))-n/2,d*r,V((0,.02,0)),n,'paint')
    for x,y,lx,ly,zc,n in YSTK:
        b=bld('MiddleYard','Roof','Chimneys');R=lambda e:[(x-lx/2-e,y-ly/2-e),(x+lx/2+e,y-ly/2-e),(x+lx/2+e,y+ly/2+e),(x-lx/2-e,y+ly/2+e)];zt=zc-.36
        sweep(b,R(0),[(0,6.6),(0,zt)],'yashlar',True);sweep(b,R(0),[(0,zt),(.03,zt+.05),(.11,zt+.13),(.12,zt+.19),(.01,zt+.21),(.01,zt+.30),(-.10,zc)],'stoneg',True);b.face([(*q,zc) for q in R(-.10)],'stoned')
        for i in range(n):
            t=(i+.5)/n;px,py=(x-lx/2+lx*t,y) if lx>ly else (x,y-ly/2+ly*t);lathe(b,px,py,[(.13,zc-.05),(.12,zc+.05),(.10,zc+.36),(.125,zc+.39),(.125,zc+.45),(.08,zc+.45)],'pot',14,True)
    for d in [d for d in M['doors'] if lite(d)]:      # frame, transom and light, two rows of four
        jb,gl=bld('MiddleYard',1,'Joinery'),bld('MiddleYard',1,'Glass');a,c=V((*d['a'],d['z0'])),V((*d['b'],d['z0']));u=c-a;W=u.length;u/=W;o=V((*d['out'],0));o=(o-u*o.dot(u)).normalized();dep=(V((*d['ai'],0))-V((*d['a'],0))).length;p=a-o*min(dep*.5,.25);h=d['z1']-d['z0'];Z=V((0,0,1));t=TRZ-d['z0']
        for q in (0,W-.05): jb.box(p+u*q-o*.05,u*.05,o*.10,Z*h,'paint')
        for q,w_ in ((t,.08),(h-.05,.05)): jb.box(p-o*.05+Z*q,u*W,o*.10,Z*w_,'paint')
        for q in (.25,.5,.75): jb.box(p+u*(W*q-.011)-o*.02+Z*t,u*.022,o*.04,Z*(h-t),'paint')
        jb.box(p-o*.02+Z*((t+h)/2),u*W,o*.04,Z*.022,'paint');F(gl,[p+Z*t,p+u*W+Z*t,p+u*W+Z*h,p+Z*h],o,'glass')
    # north wall, piers and iron gates
    q=YGATE;y0,y1=q['y'];sw=bld('SiteWalls',1,'Walls');sc_=bld('SiteWalls',1,'Coping');gd=YL['set']
    for x0,x1 in ((-38.76,q['x0']-q['pw']),(q['x1']+q['pw'],-17.18)): bx(sw,x0,x1,y0,y1,gd-.7,q['wall']-.12,'yashlar');bx(sc_,x0,x1,y0-.05,y1+.05,q['wall']-.12,q['wall'],'mossy')
    ym=(y0+y1)/2;h=q['pw']/2
    for x in (q['x0']-h,q['x1']+h):
        bx(sw,x-h,x+h,ym-h,ym+h,gd-.7,q['pier']-.16,'yashlar');bx(sc_,x-h-.05,x+h+.05,ym-h-.05,ym+h+.05,q['pier']-.16,q['pier'],'stoneg');R=[(x-h,ym-h),(x+h,ym-h),(x+h,ym+h),(x-h,ym+h)]
        for a,c in zip(R,R[1:]+R[:1]): up(sc_,[(*a,q['pier']),(*c,q['pier']),(x,ym,q['pier']+.07)],'stoneg')
    cx=(q['x0']+q['x1'])/2;gates(bld('SiteWalls',1,'Gates'),q['x0'],q['x1'],ym,gd+.07,lambda x:gd+1.35+.55*(abs(x-cx)/2.2)**2);bx(sc_,q['x0'],q['x1'],ym-.6,ym+.6,gd-.25,gd+.02,'stoneg')
    # setts in panels, granite kerb lines to the corners, drain
    pv=bld('SiteWalls',1,'Paving');z=gd;X0,X1,Y0,Y1=-38.76,-17.18,38.55,63.2;mx,my=-28.0,50.8
    for a,c in (((X0,Y0),(X1,Y0)),((X1,Y0),(X1,Y1)),((X1,Y1),(X0,Y1)),((X0,Y1),(X0,Y0))): pv.face([(*a,z+.005),(*c,z+.005),(mx,my,z+.005)],'setts')
    for p in ((X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)): roll(pv,(*p,z+.01),(mx,my,z+.01),.10,'kerb',r=.004)
    bx(pv,mx-.3,mx+.3,my-.3,my+.3,z-.07,z+.007,'iron')
    # garden door on the stair's half landing: hood on two brackets, bridge over the sunken area up to the lawn (tour picture ext_yard_south_door_bridge, upper-floor plan)
    y=30.66;d=next(d for d in M['doors'] if d['wing']=='MiddleYard' and d['ext'] and d['floor']==1 and d['a'][1]<32);zs,zh=d['z0'],d['z1'];cx=(d['a'][0]+d['b'][0])/2;w=abs(d['a'][0]-d['b'][0])/2
    bx(t1,cx-w-.22,cx+w+.22,y-.42,y,zh+.14,zh+.26,'stoneg')
    for x in (cx-w-.12,cx+w): t1.box((x,y,zh-.14),(.12,0,0),(0,-.28,.26),(0,0,.09),'stoneg')
    # tour picture: nearly level, far end about 2.7 m out at z 1.0 +-.15. ponytail: stops at the lawn, which stands 1.3 m too high there until land.py lowers the strip
    yb=28.65;sc_.box((cx-w-.15,y,zs-.17),(2*w+.3,0,0),(0,yb-y,1.03-zs),(0,0,.16),'stoneg')
    for x in (cx-w-.33,cx+w+.15): sc_.box((x,y,zs-.17),(.18,0,0),(0,yb-y,1.03-zs),(0,0,.62),'stoneg')
    bx(t1,-9.50,-9.44,46.55,47.95,.60,.90,'stoneg')        # lintel of the doorway beside the court wall, tour ext_westwing_court_yardrange; the way through is in model.py (NDY)
    # two-leaf sash count is joinery's; low recess frame of the outer west door comes from the opening itself
def laundry(g):
    """outer yard, south range: coped gables standing above the lower roof at each step (OYS in model.py). fly2_047, fly2_067, tour "Stable yard"""
    M=g['M'];R={r['name'][-1]:r['v'] for r in M['roofs'] if r['name'].startswith('South range roof')};b=g['bld']('OuterYard','Roof','Gables');T=.30
    for x0,x1 in ((-73.98,-73.12),(-56.83,-55.96)):       # past the .2 overhang of the high roof, so its edge stays inside the gable
        v=R['C'];y0,y1,ze=v[0][1]+.17,v[2][1]-.17,v[0][2];ym,zr=v[4][1],v[4][2];k=(zr-ze)/(ym-v[0][1]);zs=ze+.17*k;P=[(y0,4.0 if x0>-60 else 3.2),(y1,4.0 if x0>-60 else 3.2),(y1,zs+T-.1),(ym,zr+T-.1),(y0,zs+T-.1)]
        P[0]=(y0,P[0][1]-.6);P[1]=(y1,P[1][1]-.6)
        b.face([(x1,y,z) for y,z in P],'rubbleg');b.face([(x0,y,z) for y,z in P[::-1]],'rubbleg')
        for (ya,za),(yb,zb) in zip(P,P[1:]+P[:1]): b.face([(x0,ya,za),(x1,ya,za),(x1,yb,zb),(x0,yb,zb)][::-1],'rubbleg')
        for ya in (y0,y1):      # coping slabs on both slopes
            s=1 if ya<ym else -1;b.box((x0-.03,ya-s*.05,zs+T-.1-.05*k),(x1-x0+.06,0,0),(0,ym-ya+s*.05,(ym-ya+s*.05)*s*k),(0,0,.08),'mossy')
def tunnel(g):
    """Vaulted, limewashed passage under the lawn from the yard corridor to the laundry house. Outline and the seven slits: plan (TUN in model.py). Heights, slits high in the
    north wall, channel along it, rail with a pipe along the south wall: photograph web_int_kitchen_windows_and_tunnel_2026. Inside faces only: earth lies round it."""
    M=g['M'];q=M['tunnel'];b=g['bld']('SiteWalls',1,'Walls');vt=g['B'](True);z0,zs,ri=q['z'],q['spring'],q['rise'];s0,s1=zs-.25,zs+.40;W=.217;ye=26.1;Y1=ye+.05;gl=g['bld']('SiteWalls',1,'Glass')
    # stations: each a line across the passage, from the outer side (south, then west) to the inner side (north, then east)
    X=sorted([q['xe'],q['x1']]+[x+d for x in q['slits'] for d in(-W,W)],reverse=True);S=[((x,q['y0']),(x,q['y1'])) for x in X]+[((q['x0'],q['y0']),(q['x1'],q['y1'])),((q['x0'],q['yn']),(q['x1'],q['yn']))]
    arc=lambda z:.5+.5*math.sqrt(max(0,1-((z-zs)/ri)**2))
    R=[(1,z0-.09),(1,s0),(1,zs),(arc(zs+.2),zs+.2),(arc(s1),s1)]+[(.5+.5*math.cos(t),zs+ri*math.sin(t)) for t in [math.asin(.40/ri)+(math.pi-math.asin(.40/ri))*i/12 for i in range(1,12)]]+[(0,zs),(0,z0)]
    P=lambda k,r:(S[k][0][0]+(S[k][1][0]-S[k][0][0])*r[0],S[k][0][1]+(S[k][1][1]-S[k][0][1])*r[0],r[1])
    def F(P,o,m):
        n=(V(P[1])-V(P[0])).cross(V(P[2])-V(P[0]));vt.face(P if n.dot(V(o))>0 else P[::-1],m)
    for k in range(len(S)-1):
        slit=any(abs((S[k][0][0]+S[k+1][0][0])/2-x)<.01 for x in q['slits'])
        for i,(r,t) in enumerate(zip(R,R[1:])):
            if slit and s0<=r[1]<s1 and i<4:
                for j,f in ((k,-1),(k+1,1)): F([P(j,r),P(j,t),(S[j][0][0],Y1,t[1]),(S[j][0][0],Y1,r[1])],(f,0,0),'limewash')
                continue
            vt.face([P(k,r),P(k,t),P(k+1,t),P(k+1,r)],'limewash')
        if slit:
            a,c=S[k][0][0],S[k+1][0][0];n=(a+c)/2
            F([(a,q['y1'],s0),(a,Y1,s0),(c,Y1,s0),(c,q['y1'],s0)],(0,0,1),'limewash');ya=P(k,R[4])[1];F([(a,ya,s1),(c,ya,s1),(c,Y1,s1),(a,Y1,s1)],(0,0,-1),'limewash')
            gy=ye-.05      # owner, 2027-01-02: real windows on the sunk strip outside: a fixed light of four panes in each
            gl.face([(c,gy,s0),(a,gy,s0),(a,gy,s1),(c,gy,s1)],'glass');zm=(s0+s1)/2
            for x0,x1,z_0,z_1 in ((a,a+.03,s0,s1),(c-.03,c,s0,s1),(a,c,s0,s0+.03),(a,c,s1-.03,s1),(n-.01,n+.01,s0,s1),(a,c,zm-.01,zm+.01)): bx(b,x0,x1,gy-.02,gy+.02,z_0,z_1,'paint')
            bx(b,a-.08,c+.08,ye,Y1+.06,s0-.10,s0-.003,'stoneg');bx(b,a-.10,c+.10,Y1-.02,Y1+.02,s1+.003,s1+.20,'stoneg')
            if 'bpy' in g:      # the strip outside is narrow and deep: a lamp in each window's mouth helps the bake's daylight (bake.py removes everything called Lamp)
                l=g['bpy'].data.lights.new('slit','AREA');l.shape='RECTANGLE';l.size=.38;l.size_y=.55;l.energy=TUNW;o=g['bpy'].data.objects.new('Lamp slit',l);o.location=(n,ye-.25,(s0+s1)/2);o.rotation_euler=(math.pi/2,0,math.pi);g['sc'].collection.objects.link(o)
        for r,t,m in (((0,z0),(.88,z0),'concrete'),((.88,z0),(.88,z0-.09),'stoned'),((.88,z0-.09),(1,z0-.09),'stoned')): b.face([P(k,r),P(k,t),P(k+1,t),P(k+1,r)],m)
    y=q['yn']-.03;d=next(d for d in M['doors'] if d['wing']=='OuterYard' and d['z0']<z0+.01);da,db=sorted((d['a'][0],d['b'][0]))      # end wall round the laundry house door
    for x0,x1,a,c in ((q['x0'],da,z0,d['z1']),(db,q['x1'],z0,d['z1']),(q['x0'],q['x1'],d['z1'],zs+ri)): b.face([(x0,y,a),(x1,y,a),(x1,y,c),(x0,y,c)],'limewash')
    # casing: keeps sun and sky from leaking in at the foot of the walls; stays under the turf (work/test_ground.py asks for lawn at 1.55 or more here)
    X0,X1,XE,Y0,YN=q['x0']-.3,q['x1']+.0,q['xe'],q['y0']-.3,q['yn'];top=zs+ri+.08;C=[(XE,Y0),(XE,Y1),(X1+.03,Y1),(X1+.03,YN),(X0,YN),(X0,Y0)]
    for p,r in list(zip(C,C[1:]+C[:1]))[2:3]+[(C[4],C[5]),(C[5],C[0])]: b.face([(*p,z0-.3),(*r,z0-.3),(*r,top),(*p,top)],'rubbleg')
    U=[XE]+[x+d for x in sorted(q['slits'],reverse=True) for d in(W,-W)]+[X1+.03]      # the face towards the yard range, open at the windows
    for i,(p,r) in enumerate(zip(U,U[1:])):
        for lo,hi in ((z0-.3,s0),(s1,top)) if i%2 else ((z0-.3,top),): b.face([(p,Y1,lo),(r,Y1,lo),(r,Y1,hi),(p,Y1,hi)],'rubbleg')
    b.face([(X0,Y0,top),(XE,Y0,top),(XE,Y1,top),(X0,Y1,top)],'rubbleg');b.face([(X0,Y1,top),(X1+.03,Y1,top),(X1+.03,YN,top),(X0,YN,top)],'rubbleg')
    for r,t in zip(R,R[1:]):      # wall over the arch at the yard corridor's end
        if min(r[1],t[1])>zs-.01: (_,ya,za),(_,yb,zb)=P(0,r),P(0,t);b.face([(XE,yb,zb),(XE,ya,za),(XE,ya,top),(XE,yb,top)],'limewash')
    bx(b,q['x0'],q['xe'],q['y0'],q['y0']+.035,zs-.10,zs+.04,'doorbd');bx(b,q['x0'],q['xe'],q['y0'],q['y0']+.07,zs+.04,zs+.09,'iron');smooth(vt,'SiteWalls_L1_Vault',g['node']('SiteWalls',1))
TUNW=6
def terrace(g):
    """ashlar walls running out from both ends of the south front; tops solved from the drone frame, +-.1"""
    b=g['bld']('SiteWalls',1,'Walls');c=g['bld']('SiteWalls',1,'Coping')
    for x0,x1,y0,y1 in ((-8.6,-.02,.18,.64),(MHX+.02,31.5,0,.45)): bx(b,x0,x1,y0,y1,-.8,3.86,'mossy');bx(c,x0-.05,x1+.05 if x1>1 else x1,y0-.07,y1+.07,3.86,3.99,'mossy')
def gsteps(g):
    """garden steps beside the West Wing's south wall: line, wall and two piers from both plans. Under shrubs in fly1_001, where nothing stands above z 1.7 +-.3 at the east end: heights EST, kept low"""
    s=next(s for s in g['M']['stairs'] if s['name']=='West Wing garden steps');b=g['bld']('SiteWalls',1,'Walls');c=g['bld']('SiteWalls',1,'Coping');(x0,y),(x1,_)=s['a'],s['b'];ys=y-s['width']/2;yn=y+s['width']/2;z0,z1=s['z0'],s['z1'];D=(x1-x0,0,z1-z0)
    b.box((x0,ys-.32,z0+.2),D,(0,.32,0),(0,0,.22),'rubbleg');c.box((x0,ys-.36,z0+.42),D,(0,.40,0),(0,0,.09),'stoneg')
    for q in (ys-.32,yn-.05): b.face([(x0,q+.02,z0-.6),(x1,q+.02,z0-.6),(x1,q+.02,z1+.2),(x0,q+.02,z0+.2)][::1 if q>y else -1],'rubbleg')      # closed below the treads
    bx(b,x1-.5,x1,ys-.32,yn,z0-.6,z1,'stoneg')      # top landing, down to the ground
    bx(g['bld']('SiteWalls',1,'Paving'),x0-.6,-.1,ys-.1,yn+.05,z0-1.1,z0+.01,'stoneg')      # flags along the wall between these steps and the garden door's: fly1_001
    for a,z in ((x0+.02,z0+.75),(x1-.5,z1+.45)): bx(b,a,a+.5,ys-.55,ys-.05,z0-.6,z,'stoneg');bx(c,a-.05,a+.55,ys-.6,ys,z,z+.1,'stoneg')
def collision(g):
    """simple stand-ins for walking into: boxes for columns, ramps for steps. Written only with STONE_COL=1, because today's viewer would draw them:
    it must first hide *_col, collide with *_col, and stop colliding with the detailed *_Portico objects."""
    b=g['bld']('SiteWalls',1,'Stone_col');m='stoneg';q=NP;gd=q['ground'];a0,a1,a2,a3=q['pod_x'];py=q['pod_y'];w=q['wall']
    def ramp(x0,x1,ya,za,yb,zb,back): b.face([(x0,ya,za),(x1,ya,za),(x1,yb,zb),(x0,yb,zb)] if yb>ya else [(x1,ya,za),(x0,ya,za),(x0,yb,zb),(x1,yb,zb)],m);bx(b,x0,x1,min(yb,back),max(yb,back),za-.3,zb,m)
    ramp(a1,a2,py+.30,gd,py-1.05,q['ped'],w);bx(b,a0,a1,w,py,gd,q['ped'],m);bx(b,a2,a3,w,py,gd,q['ped'],m)
    for x in q['cx']: bx(b,x-.24,x+.24,q['cy']-.24,q['cy']+.24,q['ped'],q['soff'],m)
    q=SP;st=q['steps'];ramp(st[0][0],st[0][1],st[-1][2]-.2,q['ground'],st[0][2],st[0][3],0)
    for x in q['cx']: bx(b,x-.24,x+.24,q['cy']-.24,q['cy']+.24,q['z0'],q['soff'],m)
def smooth(b,name,par):
    import bmesh
    SMOOTH[0]+=sum(len(f)-2 for f in b.f);o=b.obj(name,par);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.to_mesh(o.data);bm.free();o.data.shade_smooth();o.data.set_sharp_from_angle(angle=math.radians(38));return o
if __name__=='__main__':      # self-check without Blender
    p=[(0,0),(10,0),(10,5)];assert [len(s) for s in cutpath(p,[dict(a=(4,0),b=(5,0),z0=0,z1=2)],1,1.1)]==[2,3];CORE_[:]=[[(3,-1),(7,-1),(7,2),(3,2)]];q=cutpath(p,[],1,1.1);CORE_[:]=[];assert [round(l[0][0],2) for l in q]==[0,7] and [len(l) for l in q]==[2,3],q
    assert offs([(0,0),(1,0),(1,1),(0,1)],1,True)[0]==(-1,-1);assert len(clip([(0,0,0),(2,0,0),(2,2,0),(0,2,0)],0,1,1))==4;print('ok')
