"""Registered plan -> structured building data. Writes work/plan{i}.json and a review image."""
import sys,json,re,colorsys;from geom import *
from shapely.geometry import MultiPoint,Point,MultiPolygon
from shapely.geometry.polygon import orient
from shapely.strtree import STRtree
from PIL import Image,ImageDraw
i=int(sys.argv[1]);w,L,T=load(i)
if i==3: w=w.intersection(box(-13,-2,40,60))       # yards on sheet 3 are roof plans
if i==2: w=w.intersection(unary_union([box(-46.6,-5,40,80),box(-85,56,-52,70)]))
polys=[g for g in getattr(w,'geoms',[w]) if g.area>.02];w=unary_union(polys)
def R(x0,y0,x1,y1): a=F[1](x0,y0);b=F[1](x1,y1);return box(min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1]))
COURTS=unary_union([R(173,342,234,461),R(214,455,238,520),Polygon([tuple(map(float,F[1](*p))) for p in [(214,476),(238,476),(238,505),(254,521),(360,521),(360,664),(320,664),(270,630),(240,580),(225,540),(214,500)]]),
  R(429,449,624,673),R(693,498,1068,637),R(1068,470,1092,637),R(390,345,700,381)]) if i==1 else Polygon()
lp=[p for wd,p in L if len(p)>1 and wd>.05];lt=[LineString(p) for p in lp];ltree=STRtree(lt)
segs=[]
for p in polys:
    p=orient(p.simplify(.03))
    for r in [p.exterior,*p.interiors]:
        c=np.array(r.coords)
        for a,b in zip(c,c[1:]):
            l=np.hypot(*(b-a))
            if .05<l<1.6: t=(b-a)/l;segs.append((a,b,l,np.array([t[1],-t[0]])))
mid=np.array([(a+b)/2 for a,b,_,_ in segs])
def inbow(c): return c[0]<.2 and 6<c[1]<18 or c[0]>23.6 or (c[1]>26 and c[0]>16) or (i==1 and c[1]>50 and -12<c[0]<6)
def info(q,u,wd):
    v=np.array([-u[1],u[0]]);c=np.array(q.centroid.coords[0]);sp=[];arc=0;hat=0
    for k in ltree.query(q.buffer(.05)):
        p=lp[k];e=p[-1]-p[0];l=np.hypot(*e)
        if l<1e-6: continue
        if len(p)<=3:
            al=abs(e@u)/l
            if al>.97 and .75*(wd-.3)<l<wd+.6 and lt[k].intersection(q.buffer(.05)).length>.6*l: sp.append(round(float((p[0]-c)@v),2))
            elif .25<al<.97 and l<1.2 and lt[k].within(q.buffer(.1)): hat+=1
        else:
            sag=max(abs(e[0]*(z-p[0])[1]-e[1]*(z-p[0])[0])/l for z in p)
            if len(p)>=8 and .15<sag/l<.4 and .35<l<2.2: arc+=1
            elif len(p)>=8 and lt[k].intersection(q.buffer(.05)).length>.5*wd: sp.append(round(float((p[len(p)//2]-c)@v),2))
    return sorted(set(sp)),arc,hat
cand=[];HAT=3
for x in range(len(segs)):
    d=np.hypot(*(mid-mid[x]).T)
    for y in np.nonzero((d>.4)&(d<3.6))[0]:
        if y<=x: continue
        u=(mid[y]-mid[x])/d[y];a,b=segs[x],segs[y];v=np.array([-u[1],u[0]])
        if a[3]@u<.72 or -(b[3]@u)<.72 or abs(a[3]@v-b[3]@v)>.3: continue
        if not inbow(mid[x]) and max(abs(u))<.996: continue
        mn,mx=min(a[2],b[2]),max(a[2],b[2])
        if mx>2.2*mn+.1: continue
        if d[y]>2.3 and mn<.3: continue
        # the wall must continue behind each jamb, in line with the opening
        st=.22 if mn<.25 else .3
        if not(w.contains(Point(mid[x]-u*st)) and w.contains(Point(mid[y]+u*st))): continue
        q=MultiPoint([a[0],a[1],b[0],b[1]]).convex_hull
        if q.area<.03 or q.intersection(w).area>.10*q.area: continue
        cand.append((d[y]+.6*(mx-mn)-.25*mn,x,int(y),float(d[y]),q,u))
cand.sort(key=lambda c:c[0]);used=set();ops=[]
def add(q,wd,dep,u):
    if any(q.intersection(o['q']).area>.15*min(q.area,o['q'].area) for o in ops): return False
    s,a,h=info(q,u,wd);ops.append(dict(q=q,w=wd,dep=dep,u=u,span=s,arc=a,hat=h));return True
for s,x,y,d,q,u in cand:
    if x in used or y in used: continue
    if add(q,d,max(segs[x][2],segs[y][2]),u): used|={x,y}
# second pass: a jamb facing the side of a crossing wall (door tight to a corner) - needs drawn door/window lines
for x,(a,b,l,n) in enumerate(segs):
    if x in used or l>1.25: continue
    if max(abs(n))<.996: continue
    hit=LineString([mid[x]+n*.03,mid[x]+n*2.4]).intersection(w)
    if hit.is_empty: continue
    dd=hit.distance(Point(mid[x]))
    if not .5<dd<2.3 or not w.contains(Point(mid[x]-n*.22)): continue
    q=Polygon([a,b,b+n*dd,a+n*dd]).buffer(0)
    if q.area<.03 or q.intersection(w).area>.15*q.area: continue
    s,ar,h=info(q,n,dd)
    if len(s)>=1 and (len(s)>=2 or ar): 
        if dd>1.6 and ar<2: continue                       # a leaf cannot span this: it is the far wall of a small room
        if add(q,dd,l,n): used.add(x)
sealed0=unary_union([w.buffer(.02)]+[o['q'].buffer(.04) for o in ops])
hull=sealed0.buffer(1.1,join_style=2).buffer(-1.1,join_style=2)
foot=unary_union([Polygon(g.exterior) for g in getattr(hull,'geoms',[hull]) if g.area>4]).difference(COURTS)
if i==1: foot=foot.difference(unary_union([R(352,100,420,310),R(690,330,1160,440),R(1062,420,1160,436),R(350,300,714,332.9)]))
# hand corrections, checked against the plan linework (overlay.py): (floor, x, y) -> why it is not an opening
DROP=[(2,-1.785,40.155,'bathroom taken out (owner)'),(2,-2.195,39.47,'same'),(2,-2.195,37.995,'same'),(3,4.06,24.31,'opens on to nothing: the stair MH-ST004 rises here'),(1,16.1,21.8,'store MH-L1007B read as a door'),(1,16.1,20.8,'same'),(3,10.0,18.0,'far wall of L3018, not a 3 m door'),(3,17.2,18.8,'WC cubicle, not an outside door'),
 (2,12.9,17.3,'open corridor'),(2,13.0,15.9,'open corridor'),(2,11.0,15.7,'cupboard back'),(2,13.0,17.8,'shallow nibs, no lintel'),(2,13.0,20.6,'shallow nibs, no lintel'),(2,11.2,21.2,'wash-basin alcove'),(2,10.8,19.1,'WC cubicle')]
DROP=[d for d in DROP if d[0]==i]
def dropped(o):
    c=o['q'].centroid
    return any(abs(c.x-d[1])<.16 and abs(c.y-d[2])<.16 for d in DROP)
_n=len(ops);ops=[o for o in ops if not dropped(o)];print('hand-dropped',_n-len(ops),'of',len(DROP))
out=[]
for o in ops:
    q=o['q'];u=o['u'];v=np.array([-u[1],u[0]]);c=np.array(q.centroid.coords[0]);r=o['dep']/2+.45
    out_=[not foot.contains(Point(c+s*v*r)) for s in(1,-1)];ext=any(out_) and not all(out_)
    if all(out_): kind='gap'
    elif o['hat']>=HAT and o['dep']>.2 and not o['arc']: kind='fire'
    elif ext: kind='extdoor' if o['arc'] else 'window'
    elif len(o['span'])>=4 and o['w']>1.5 and o['dep']>.6 and not o['arc']: kind='cased'      # treads in a wide opening
    elif len(o['span'])>=3 and not o['arc']: kind='intwindow'
    else: kind='door' if o['arc'] else 'cased'
    if kind in('cased','door','intwindow') and (o['dep']>1.35 or o['dep']<.09 or (kind=='cased' and o['w']<.55)): continue
    if kind=='intwindow' and o['dep']>.9: continue
    if kind=='window' and o['dep']<.12: continue
    o.update(kind=kind,c=c,side=(1 if out_[0] else -1) if ext else 0)
    out.append(dict(kind=kind,quad=np.round(np.array(q.exterior.coords)[:-1],3).tolist(),w=round(o['w'],3),dep=round(o['dep'],3),u=u.tolist(),out=(v*o['side']).tolist(),span=o['span'],arc=o['arc'],c=c.round(3).tolist()))
if i==2: w=w.difference(box(-3.46,37.9,-1.64,41.3))     # owner, 29 Dec 2026: small rooms WW-L2022 and its lobby (once a bathroom) were taken out; the corridor runs to the north window;polys=[g for g in getattr(w,'geoms',[w]) if g.area>.02]
sealed=unary_union([w.buffer(.02)]+[Polygon(o['quad']).buffer(.04) for o in out])     # only accepted openings divide rooms
rooms=[Polygon(r).buffer(-.02) for g in getattr(sealed,'geoms',[sealed]) for r in g.interiors]
rooms=[f for f in rooms if f.geom_type=='Polygon' and .6<f.area<420]
# room codes
lab=[];J=[t for t in T]
for t in J:
    m=re.match(r'^(MH|EW|WW|MY|OY)-(L?-?\w+)$',t[2])
    if m and len(m[2])>1: lab.append((t[0],t[1],t[2]))
    elif re.match(r'^(MH|EW|WW|MY|OY)-?$',t[2]):
        n=[(np.hypot(t[0]-z[0],t[1]-z[1]),z) for z in J if re.match(r'^(L\d{4}B?|ST\d+)',z[2])]
        n.sort(key=lambda z:z[0])
        if n and n[0][0]<2.2: lab.append(((t[0]+n[0][1][0])/2,(t[1]+n[0][1][1])/2,t[2].rstrip('-')+'-'+n[0][1][2]))
dims=[((a[0]+c[0])/2,a[1],f'{a[2]} x {c[2]}') for a,b,c in zip(T,T[1:],T[2:]) if b[2]=='x' and re.match(r'^[\d.]+$',a[2])]
R_=[]
for f in rooms:
    l=[z for z in lab if f.contains(Point(z[:2]))];dm=[z[2] for z in dims if f.contains(Point(z[:2]))]
    R_.append(dict(poly=np.round(f.simplify(.02).exterior.coords,3).tolist(),holes=[np.round(h.coords,3).tolist() for h in f.interiors],code=l[0][2] if l else '',printed=dm[0] if dm else '',area=round(f.area,2)))
# ---- move everything to the scanned wall positions: fill the openings, move the solid wall, cut the openings back in square
if i in XZ or i in YZ:
    W_=lambda x,y,z=None:warp(i,x,y)
    solid=transform(W_,unary_union([w]+[Polygon(o['quad']).buffer(.004,join_style=2) for o in out]).segmentize(.25)).buffer(0)
    for o in out:
        q=np.array(o['quad']);u=np.abs(o['u']);c=np.array(o['c']);n=np.array([float(v) for v in warp(i,*c)])
        if max(u)>.99:
            k=int(np.argmax(u));q2=q.copy();q2[:,k]+=n[k]-c[k];t=q.copy();t[:,k]=c[k];q2[:,1-k]=warp(i,t[:,0],t[:,1])[1-k]
        else: q2=np.column_stack(warp(i,q[:,0],q[:,1]))   # joinery: skewed openings (the bows) bend with their wall; a plain shift left sheets of wall across them
        o['quad']=np.round(q2,3).tolist();o['c']=n.round(3).tolist();o['dep']=round(float(np.ptp(q2@np.array([-o['u'][1],o['u'][0]]))),3)
    w=solid.difference(unary_union([Polygon(o['quad']).buffer(0) for o in out])).buffer(-.004,join_style=2).buffer(.004,join_style=2).simplify(.004)
    polys=[g for g in getattr(w,'geoms',[w]) if g.area>.02]
    for r in R_:
        g=transform(W_,Polygon(r['poly'],r['holes']).segmentize(.25)).buffer(0).difference(w).simplify(.01);g=max(getattr(g,'geoms',[g]),key=lambda p:p.area)
        r['poly']=np.round(g.exterior.coords,3).tolist();r['holes']=[np.round(h.coords,3).tolist() for h in g.interiors if Polygon(h).area>.01];r['area']=round(g.area,2)
    foot=transform(W_,foot.segmentize(.25)).buffer(0).simplify(.004)
wl=[dict(ext=np.round(g.simplify(.012).exterior.coords,3).tolist(),holes=[np.round(h.coords,3).tolist() for h in g.simplify(.012).interiors]) for g in polys if g.simplify(.012).geom_type=='Polygon']
ft=[dict(ext=np.round(g.exterior.coords,3).tolist(),holes=[np.round(h.coords,3).tolist() for h in g.interiors]) for g in getattr(foot,'geoms',[foot]) if g.area>4]
json.dump(dict(origin=[w.bounds[0]-1,w.bounds[3]+1],walls=wl,ops=out,rooms=R_,foot=ft),open(f'{HERE}/plan{i}.json','w'))
minx,miny,maxx,maxy=w.bounds;k=26;im=Image.new('RGB',(int((maxx-minx+2)*k),int((maxy-miny+2)*k)),'white');d=ImageDraw.Draw(im)
P=lambda p:[((x-minx+1)*k,(maxy+1-y)*k) for x,y in p]
for g in ft:
    d.polygon(P(g['ext']),fill=(232,232,225))
    for h in g['holes']: d.polygon(P(h),fill='white')
for n,r in enumerate(R_):
    d.polygon(P(r['poly']),fill=tuple(int(255*z) for z in colorsys.hsv_to_rgb(n*.618%1,.2,1)))
for g in wl:
    d.polygon(P(g['ext']),fill=(50,50,50))
    if g['holes']:
        for h in g['holes']:
            hp=Polygon(h);hit=[r for r in range(len(R_)) if Polygon(R_[r]['poly']).within(hp.buffer(.2))]
            d.polygon(P(h),fill=(245,245,240))
            for r in hit: d.polygon(P(R_[r]['poly']),fill=tuple(int(255*z) for z in colorsys.hsv_to_rgb(r*.618%1,.2,1)))
for g in wl:  # islands inside holes
    if Polygon(g['ext']).area<40 or not g['holes']: d.polygon(P(g['ext']),fill=(50,50,50)) if not g['holes'] else None
col=dict(window=(220,30,30),extdoor=(255,140,0),door=(30,90,230),cased=(20,160,60),intwindow=(200,0,200),fire=(120,60,0),gap=(0,200,200))
for p in lp: d.line(P(p),fill=(185,185,185))
for o in out: d.polygon(P(o['quad']),outline=col[o['kind']],width=5)
for r in R_:
    if r['code']: x,y=P([Polygon(r['poly']).representative_point().coords[0]])[0];d.text((x-25,y),r['code'],fill=(0,0,0))
im.save(f'{HERE}/plan{i}.png')
import collections;print(i,dict(collections.Counter(o['kind'] for o in out)),'rooms',len(R_),'coded',sum(bool(r['code']) for r in R_),'foot m2',round(foot.area),im.size)
