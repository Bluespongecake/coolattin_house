"""model.json -> STEP for Fusion 360: one component per wing > floor/roof > element, plus a re-import check."""
import json,math,time,sys;from collections import defaultdict
from shapely.ops import unary_union
from build123d import *
from shapely.geometry import Polygon,box as sbox
S=(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/');M=json.load(open(S+'work/model.json'));t0=time.time();T=defaultdict(lambda:defaultdict(lambda:defaultdict(list)));bad=[]
fl=lambda f:f if isinstance(f,str) else f'L{f}'
def polys(g): return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>1e-3]
def wire(r):
    c=[tuple(q) for q in r];c=[a for a,b in zip(c,c[1:]+c[:1]) if math.dist(a,b)>1e-5];return Wire.make_polygon([(*a,0) for a in c],close=True)
LOST=[]
def prism(p,z0,z1,d=0):
    ex=lambda r,a,b:(lambda f:Solid.extrude(f if f.normal_at().Z>0 else -f,Vector(0,0,b-a)).moved(Location((0,0,a))))(Face(wire(r.coords)))
    try:
        o=ex(p.exterior,z0,z1)
        if p.interiors: o=o.cut(*[ex(h,z0-.1,z1+.1) for h in p.interiors])
        ss=o.solids()
        if abs(sum(s.volume for s in ss)-p.area*(z1-z0))<.01*p.area*(z1-z0)+1e-4 and all(s.is_valid for s in ss): return list(ss)
    except Exception: pass
    if d>12: LOST.append((p.area,z1-z0));return []
    x0,y0,x1,y1=p.bounds;v=x1-x0>y1-y0;m=(x0+x1)/2+.0137 if v else (y0+y1)/2+.0137      # awkward outline: halve it and retry
    A,B=(sbox(x0-1,y0-1,m,y1+1),sbox(m,y0-1,x1+1,y1+1)) if v else (sbox(x0-1,y0-1,x1+1,m),sbox(x0-1,m,x1+1,y1+1))
    return [s for g in(A,B) for q in polys(p.intersection(g)) for s in prism(q,z0,z1,d+1)]
def put(w,f,k,s,l):
    if isinstance(s,list):
        for q in s: put(w,f,k,q,l)
        return
    if not s.is_valid: bad.append((w,f,k,l))
    s.label=l;T[w][fl(f)][k].append(s)
G=defaultdict(list)
for e in M['elements']: G[(e['wing'],e['floor'],e['kind'],round(e['z0'],3),round(e['z1'],3),e['kind'] if e['kind']=='Walls' else str(e.get('name')))].append(Polygon(e['ext'],e['holes']).buffer(0))
for (w,f,k,a,b,n),g in G.items():
    u=unary_union(g).buffer(.002,join_style=2).buffer(-.002,join_style=2).simplify(.002)
    for p in polys(u): put(w,f,k,prism(p,a,b),f'{k} z{a:.2f}-{b:.2f}' if k=='Walls' or n=='None' else n)
for r in M['roofs']:
    if 'v' not in r: # gable / pediment wall panel
        th=.3;y=r['y']+(th if r['n']<0 else 0);m=(r['x0']+r['x1'])/2;f=Face(Wire.make_polygon([(r['x0'],y,r['z']),(r['x1'],y,r['z']),(m,y,r['z']+r['h'])],close=True))
        put(r['wing'],'Roof','Pediment',Solid.extrude(f,Vector(0,-th,0)),r['name']);continue
    fs=[]
    for f in r['f']:
        P=[Vector(*r['v'][i]) for i in f];n=(P[1]-P[0]).cross(P[2]-P[0]).normalized();flat=all(abs((q-P[0]).dot(n))<1e-4 for q in P)
        for t in ([P] if flat else [[P[0],P[i],P[i+1]] for i in range(1,len(P)-1)]): fs.append(Face(Wire.make_polygon(t,close=True)))
    put(r['wing'],'Roof','Roof',Solid(Shell(fs)),r['name'])
for c in M['cylinders']:
    z=c['z1']-c['z0'];s=Solid.make_cylinder(c['r'],z) if abs(c['r']-c['r1'])<1e-4 else Solid.make_cone(c['r'],c['r1'],z);put(c['wing'],'Portico' if c['wing'] in('MainHouse','EastWing') and c['z0']<4.5 else c.get('floor','Roof'),'Columns',s.moved(Location((c['x'],c['y'],c['z0']))),'Column part')
for i,c in enumerate(M['chimneys']): put(c['wing'],'Roof','Chimneys',Solid.make_box(c['lx'],c['ly'],c['z1']-c['z0']).moved(Location((c['x']-c['lx']/2,c['y']-c['ly']/2,c['z0']))),f'Stack {i+1}')
def panel(d,t0_,t1): # slab across an opening, t0_..t1 = depth fractions outer->inner
    q=lambda p,r,t:(p[0]+(r[0]-p[0])*t,p[1]+(r[1]-p[1])*t);return Polygon([q(d['a'],d['ai'],t0_),q(d['b'],d['bi'],t0_),q(d['b'],d['bi'],t1),q(d['a'],d['ai'],t1)]).convex_hull
for kind,L in (('Windows',M['windows']),('Doors',M['doors'])):
    for d in L:
        if d.get('dummy'): continue
        p=panel(d,.3,.42)
        if p.area>1e-3: put(d['wing'],d['floor'],kind,prism(p,d['z0'],d['z1']),d['name'])
for s in M['stairs']:
    a,b=Vector(*s['a']),Vector(*s['b']);d=b-a;L=d.length;d=d/L;n=Vector(-d.Y,d.X,0);k=s['n'];g=L/k;r=(s['z1']-s['z0'])/k;w=s['width']/2;pts=[(0,0)]
    for i in range(k): pts+=[(i*g,(i+1)*r),((i+1)*g,(i+1)*r)]
    pts+=[(L,max(k*r-.25,0)),(.25*L/(k*r),0)] if k*r>.3 else [(L,0)];o=a-n*w;W=[Vector(o.X,o.Y,s['z0'])+d*x+Vector(0,0,z) for x,z in pts];W=[q for i,q in enumerate(W) if (q-W[i-1]).length>1e-5]
    put(s['wing'],s['floor'],'Stairs',Solid.extrude(Face(Wire.make_polygon(W,close=True)),n*(2*w)),s['name'])
skip=T.pop('_skip',None)
def cmp(l,ch): return Compound(label=l,children=ch)
wings=[]
for w,F in T.items(): wings.append(cmp(w,[cmp(f'{w}_{f}',[cmp(f'{w}_{f}_{k}',v) for k,v in K.items()]) for f,K in sorted(F.items())]))
top=cmp('Coollattin',wings);n=sum(len(v) for F in T.values() for K in F.values() for v in K.values());vol=sum(s.volume for F in T.values() for K in F.values() for v in K.values() for s in v)
print('lost',LOST);print('solids',n,'invalid',len(bad),bad[:5],'vol',round(vol),'gables skipped',skip and list(skip['x']['x']),round(time.time()-t0),'s')
export_step(top,S+'out/Coollattin.step',write_pcurves=False)
back=import_step(S+'out/Coollattin.step');bs=back.solids();print('re-import solids',len(bs),'vol',round(sum(s.volume for s in bs)),'children',[c.label for c in back.children],[c.label for c in back.children[0].children],'bbox',back.bounding_box(),round(time.time()-t0),'s')
