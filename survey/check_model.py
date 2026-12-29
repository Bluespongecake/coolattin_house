"""Interior geometry check. Run: BUILD/venv/bin/python check_model.py [-v] [--walk]   (BUILD env var overrides the build folder)
Reads work/model.json, work/plan*.json and out/house_raw.glb. Prints a count per category; exit 1 if a SERIOUS one is non-zero.
--walk also drives the real viewer through the stairs and corridors (needs work/shot.mjs and Chrome).
ponytail: outer yards are skipped; a known-good exception goes in OK below, with the reason."""
import json,os,sys,struct,subprocess,collections,math,numpy as np
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely.prepared import prep
B=os.environ.get('BUILD',os.path.expanduser('~/Library/Caches/coollattin-build'));VB='-v' in sys.argv
M=json.load(open(B+'/work/model.json'));LV=M['levels'];W3=('MainHouse','EastWing','WestWing')
PL={i:json.load(open(f'{B}/work/plan{i}.json')) for i in(1,2,3)}
OK={('floor_missing','MH-L2-u04'),('ceiling_missing','MH-L2-u04'),('ceiling_missing','MH-L1007'),('ceiling_missing','MH-L1007B')} # the open well of the back stair
#                         # e.g. {('blind_or_blocked_opening','MainHouse-L3-...')}
SER={};WRN={}
def hit(cat,name,at,note='',warn=False):
    if (cat,name) not in OK: (WRN if warn else SER).setdefault(cat,[]).append((name,[round(float(v),2) for v in at],note))
for c in 'opening_without_lintel_or_frame door_into_wall door_onto_void door_overlaps_opening double_door_not_on_plan window_blocked opening_onto_stairwell stair_through_wall stair_headroom stair_no_arrival floor_missing ceiling_missing room_unreachable roof_inside_room unlit_room reversed_faces false_internal_window missing_stair skirting_across_opening floor_step_in_room'.split(): SER[c]=[]
for c in 'internal_window double_door_drawn_single cased_opening_into_wall fireplace_bare_hole door_swings_into_wall narrow_door plan_arrowhead_nib coplanar_zfight stretched_uv dark_room glowing_door'.split(): WRN[c]=[]
poly=lambda e:Polygon(e['ext'],e['holes']).buffer(0)
EL=[(e,poly(e)) for e in M['elements'] if e['wing'] in W3];TR=STRtree([p for _,p in EL])
WE=[(e,p) for e,p in EL if e['kind']=='Walls']
def solid(x,y,z,kinds=None,skip=()):
    q=Point(x,y)
    for i in TR.query(q):
        e,p=EL[i]
        if e['z0']<z<e['z1'] and e['kind'] not in skip and(kinds is None or e['kind'] in kinds) and p.contains(q): return e
RM=[(r,Polygon(r['poly'],r['holes']).buffer(0)) for r in M['rooms'] if r['wing'] in W3]
def room(f,x,y):
    for r,p in RM:
        if r['floor']==f and p.buffer(.03).contains(Point(x,y)): return r['code']
def geo(d):
    a,b,ai,bi=(np.array(d[k],float) for k in('a','b','ai','bi'));o=np.array(d['out'],float);o/=np.hypot(*o);u=(b-a)/np.hypot(*(b-a));o=o-u*(o@u);o/=np.hypot(*o)
    return a,b,(a+b)/2,(ai+bi)/2,u,o,float(np.hypot(*(b-a))),Polygon([a,b,bi,ai]).buffer(0)
D=[d for d in M['doors'] if d['wing'] in W3];W=[w for w in M['windows'] if w['wing'] in W3 and not w.get('dummy')]
walls={(w,int(f)):unary_union([p for e,p in WE if e['wing']==w and e['floor']==int(f) and e['z0']<LV[w][f][0]+1<e['z1']]) for w in W3 for f in LV[w]}
slab=lambda z:unary_union([p for e,p in EL if e['kind'] in('FloorSlab','Stairs') and abs(e['z1']-z)<.03])
SL={(w,int(f)):slab(LV[w][f][0]) for w in W3 for f in LV[w]}
treads=[]                      # (polygon,ztop,zbottom,stair)
for s in M['stairs']:
    if s['wing'] not in W3: continue
    a,b=np.array(s['a']),np.array(s['b']);g=(b-a)/s['n'];l=np.array([-g[1],g[0]])/np.hypot(*g)*s['width']/2;r=(s['z1']-s['z0'])/s['n']
    for i in range(s['n']): p=a+g*i;treads.append((Polygon([p-l,p+l,p+g+l,p+g-l]),s['z0']+r*(i+1),s['z0']+r*i-.17,s))
# ---- openings
for d in D:
    a,b,c,ci,u,o,w,q=geo(d);z=d['z0'];n=d['name']
    for p,s in((c,1),(ci,-1)):
        t=[p+o*s*k for k in(.12,.3)]
        if all(solid(*v,z+1,('Walls',)) for v in t): hit('door_into_wall',n,(*c,z),f'side {"out" if s>0 else "in"}')
        elif not d['ext'] or s<0 or d['floor']==3:
            v=p+o*s*.45
            if d['floor']>1 and not any(k.buffer(.05).contains(Point(v)) for (ww,f),k in SL.items() if f==d['floor']) and not any(abs(zt-z)<.25 and tp.buffer(.05).contains(Point(v)) for tp,zt,_,_ in treads): hit('door_onto_void',n,(*v,z),room(d['floor'],*v) or '')
    if w<.62: hit('narrow_door',n,(*c,z),f'{w:.2f} m: walker is 0.60 wide',True)
    if d['dbl']:                # a leaf pair needs two swing arcs, or an arc-free opening of its own width, in the plan
        arcs=[k for k in PL[d['floor']]['ops'] if k['arc'] and Point(k['c']).distance(Point(c))<1.7 and abs(np.dot(k['u'],u))>.9]
        if not any(k['arc']>=2 for k in arcs): hit('double_door_not_on_plan',n,(*c,z),f'{w:.2f} m wide; arcs near: {[(k["w"],k["arc"]) for k in arcs]}')
    elif any(k['arc']>1 and k['w']<1.7 and Point(k['c']).distance(Point(c))<.25 for k in PL[d['floor']]['ops']): hit('double_door_drawn_single',n,(*c,z),f'plan has two leaves, model has one ({w:.2f} m)',True)
    k=2 if d['dbl'] else 1;lw=(w-.1)/k;dep=float(np.hypot(*(np.array(d['ai'])-a)));h=a-o*min(dep*.5,.25)
    for i in range(k):
        x=u if i==0 else -u;th=1.45*(1 if i==0 else -1);v=np.array([x[0]*math.cos(th)-x[1]*math.sin(th),x[0]*math.sin(th)+x[1]*math.cos(th)]);h0=h+u*(.05 if i==0 else w-.05)
        if sum(bool(solid(*(h0+v*lw*t),z+1,('Walls',))) for t in(.6,.8,.98))>=2: hit('door_swings_into_wall',n,(*c,z),'',True)
Q=[(d['name'],d,geo(d)[7],'d') for d in D]+[(d['name'],d,geo(d)[7],'w') for d in W]
for i,(n,d,q,t) in enumerate(Q):
    for m,e,k,s in Q[i+1:]:
        if d['floor']==e['floor'] and 'd' in(t,s) and q.intersection(k).area>.15*min(q.area,k.area): hit('door_overlaps_opening',n,(*q.centroid.coords[0],d['z0']),m)
for w in W:
    a,b,c,ci,u,o,wd,q=geo(w);zm=(w['z0']+w['z1'])/2
    if w['ext']:
        bl=[solid(*(c+o*k+u*j*wd*.3),zm,skip=('Joinery',)) for k in(.03,.1,.25) for j in(-1,0,1)]
        if sum(map(bool,bl))>=3: hit('window_blocked',w['name'],(*c,zm),next(e['kind'] for e in bl if e))
    else:
        s=[room(w['floor'],*(c+o*.5)),room(w['floor'],*(ci-o*.5))];k=min(PL[w['floor']]['ops'],key=lambda k:Point(k['c']).distance(Point((c+ci)/2)))
        why='on the stair gallery: owner photo shows blind arches with a fanlight, not windows' if 'MH-ST03' in s and w['floor']==3 else 'plan draws steps here, the sill blocks the way' if len(k['span'])>3 and k['w']>1.5 and k['dep']>.6 else 'plan draws a WC cubicle here' if k['dep']>1 else ''
        hit('false_internal_window' if why else 'internal_window',w['name'],(*c,zm),f'{s[0]} | {s[1]} {why}',not why)
    if w['z1']>LV[w['wing']][str(w['floor'])][1]-.3+.01 or w['z0']<LV[w['wing']][str(w['floor'])][0]: hit('window_blocked',w['name'],(*c,zm),'cut by floor or ceiling')
for i in PL:
    for n,k in enumerate(PL[i]['ops']):
        c=np.array(k['c']);wg=next((w for w in W3 if (w,i) in walls and any(r['wing']==w and r['floor']==i and p.distance(Point(c))<1 for r,p in RM)),None)
        if not wg: continue
        u=np.array(k['u']);v=np.array([-u[1],u[0]]);z=LV[wg][str(i)][0]
        if k['kind']=='fire': hit('fireplace_bare_hole',f'{wg}-L{i}-fire-{n}',(*c,z),'no surround, hearth or grate',True)
        if k['kind']=='cased':
            s=[bool(solid(*(c+v*t*(k['dep']/2+.12)),z+1.2,('Walls',))) for t in(1,-1)]
            if any(s): hit('cased_opening_into_wall',f'{wg}-L{i}-cased-{n}',(*c,z),f'w {k["w"]}: fireplace, niche or blind arch cut as a doorway',True)
            for t in(1,-1):
                p=c+v*t*(k['dep']/2+.25)
                if not any(s) and i>1 and not any(sl.buffer(.03).contains(Point(p)) for (ww,f),sl in SL.items() if f==i) and not any(abs(zt-z)<.4 and tp.buffer(.05).contains(Point(p)) for tp,zt,_,_ in treads): hit('opening_onto_stairwell',f'{wg}-L{i}-cased-{n}',(*p,z),'open drop, no balustrade or blind panel')
# ---- space between rooms that no opening accounts for: full-height slots
for (w,f),wl in walls.items():
    ft=unary_union([Polygon(p['ext'],p['holes']) for p in M['foot'][w+str(f)]]).buffer(-.05);rs=[(r,p) for r,p in RM if r['floor']==f]
    allw=unary_union([p for e,p in WE if e['floor']==f and e['wing'] in W3]+[p for _,p in rs]+[Polygon(o['quad']).buffer(.02) for o in PL[f]['ops']])
    for g in getattr(ft.difference(allw).buffer(-.12).buffer(.12),'geoms',[ft.difference(allw).buffer(-.12).buffer(.12)]):
        t=[r['code'] for r,p in rs if p.distance(g)<.08]
        if g.area>.15 and len(t)>1: hit('opening_without_lintel_or_frame',f'{w}-L{f} {"/".join(t[:3])}',(*g.representative_point().coords[0],LV[w][str(f)][0]),f'{g.area:.2f} m2, open floor to ceiling')
# ---- stairs
for s in M['stairs']:
    if s['wing'] not in W3: continue
    T=[t for t in treads if t[3] is s];wa=0;hd=9;at=None
    for tp,zt,_,_ in T:
        c=np.array(tp.centroid.coords[0]);a=np.array(tp.exterior.coords[0]);b=np.array(tp.exterior.coords[1])
        for k in(-.35,0,.35):
            q=c+(b-a)*k;P=Point(q)
            if any(solid(*q,zt+h,('Walls',)) for h in(.1,.9)): wa+=1;at=at if at is not None else (*q,zt)
            up=[e['z0'] for i in TR.query(P) for e,p in[EL[i]] if e['z0']>zt+.3 and p.contains(P)]+[lo for t2,_,lo,_ in treads if lo>zt+.3 and t2.contains(P)]
            if up and min(up)-zt<hd: hd=min(up)-zt;hp=(*q,zt)
    if wa>.25*3*len(T): hit('stair_through_wall',s['name'],at,f'{wa} of {3*len(T)} tread samples inside a wall')
    if hd<1.95: hit('stair_headroom',s['name'],hp,f'{hd:.2f} m')
    a,b=np.array(s['a']),np.array(s['b']);t=(b-a)/np.hypot(*(b-a));e=b+t*.3
    top=any(abs(k[0]['z1']-s['z1'])<.03 and k[1].contains(Point(e)) for k in EL if k[0]['kind'] in('FloorSlab','Stairs'))
    if not top or solid(*e,s['z1']+1,('Walls',)): hit('stair_no_arrival',s['name'],(*e,s['z1']),'top step meets no floor' if not top else 'top step meets a wall')
# stairs drawn on the plans that the model has no flight for (box, floor, note)
for n,f,b in(('MH-ST004 L2 up to West Wing L3',2,box(4.6,23.8,7.4,24.8)),('EW-L1003 hall stair up to L2',1,box(8.1,24.4,10.1,25.5))):
    if not any(t[3]['floor']==f and t[0].intersects(b) for t in treads): hit('missing_stair',n,(*b.centroid.coords[0],LV['MainHouse'][str(f)][0]),'treads on the plan, nothing in the model')
# ---- floors, ceilings, connection
JP=B+'/work/joinery.json';JS={r['code']:r.get('sk') or [] for r in json.load(open(JP))['rooms'] if r['wing'] in W3} if os.path.exists(JP) else {}
stp=unary_union([t[0] for t in treads]+[p for e,p in EL if e['kind']=='Stairs']).buffer(.05)
for r,p in RM:
    f=r['floor'];w=r['wing'];q=p.buffer(-.05)
    if q.is_empty or r['code'].startswith('MY'): continue     # yard rooms on the seam
    m=q.difference(unary_union([k for e,k in EL if e['kind']=='FloorSlab' and abs(e['z1']-r['z0'])<.8])).difference(stp).buffer(-.05).buffer(.05)
    k=[(e,p.intersection(g)) for e,g in EL if e['kind']=='FloorSlab' and r['z0']+.05<e['z1']<r['z0']+1.5];k=[(e,g) for e,g in k if g.area>.1]
    if k: hit('floor_step_in_room',r['code'],(*k[0][1].representative_point().coords[0],k[0][0]['z1']),f'{k[0][0]["wing"]} slab {k[0][0]["z1"]-r["z0"]:.2f} m above this floor over {sum(g.area for _,g in k):.1f} m2')
    n=0;at=None
    if r['code'] in JS:              # the board module joinery really sweeps, not model.json's, which it suppresses
        for l in JS[r['code']]:
            for (x0,y0),(x1,y1) in zip(l,l[1:]):
                L_=math.hypot(x1-x0,y1-y0)
                if L_<.02: continue
                tx,ty=(x1-x0)/L_,(y1-y0)/L_
                for k in range(max(1,int(L_/.1))):
                    t=min(L_,(k+.5)*.1);x,y=x0+tx*t,y0+ty*t
                    if not any(solid(x+ty*e,y-tx*e,r['z0']+.08,('Walls',)) or solid(x-ty*e,y+tx*e,r['z0']+.08,('Walls',)) for e in(.02,.05,.1)): n+=1;at=(x,y) if at is None else at
    else:
        R_=p.exterior if p.exterior.is_ccw else Polygon(p.exterior.coords[::-1]).exterior;L_=R_.length
        for i in range(int(L_/.1)):
            a,b=(np.array(R_.interpolate((i*.1+o_)%L_).coords[0]) for o_ in(0,.02));t=(b-a)/max(np.hypot(*(b-a)),1e-9);nn=np.array([t[1],-t[0]])
            if solid(*(a-nn*.02),r['z0']+.08,('Joinery',)) and not any(solid(*(a+nn*k_),r['z0']+.08,('Walls',)) for k_ in(.04,.1,.2)): n+=1;at=a if at is None else at
    if n>=4: hit('skirting_across_opening',r['code'],(*at,r['z0']),f'about {n*.1:.1f} m of board standing free of any wall')
    if m.area>.3 and 'ST' not in r['code']: hit('floor_missing',r['code'],(*m.representative_point().coords[0],r['z0']),f'{m.area:.1f} m2')
    if 'ST' in r['code'] or r['code'] in('MH-L2-u06',): continue     # open wells
    m=q.difference(unary_union([k for e,k in EL if e['kind'] in('FloorSlab','CeilingSlab') and r['z0']+1.8<e['z0']<r['z1']+.8])).difference(stp).buffer(-.05).buffer(.05)
    if m.area>.3: hit('ceiling_missing',r['code'],(*m.representative_point().coords[0],r['z1']),f'{m.area:.1f} of {q.area:.1f} m2')
for i in PL:                   # dimension arrowheads merged into the walls: small triangles on a wall face, 0.03-0.15 m proud
    for r,p in RM:
        if r['floor']!=i: continue
        d=p.buffer(.15).buffer(-.15).difference(p.buffer(.004));cs=[g for g in getattr(d,'geoms',[d]) if .001<g.area<.02 and max(np.ptp(np.array(g.exterior.coords),0))<.25]
        if cs: hit('plan_arrowhead_nib',r['code'],(*cs[0].centroid.coords[0],r['z0']),f'{len(cs)} nib(s)',True)
for f in(1,2,3):
    fr=unary_union([Polygon(p['ext'],p['holes']) for w in W3 if str(f) in LV[w] for p in M['foot'][w+str(f)]]).buffer(.05)
    ob=[p for e,p in WE if e['floor']==f and any(e['z0']<LV[e['wing']][str(f)][0]+h<e['z1'] for h in(.72,1.45))]
    ob+=[Polygon(t[0]) for t in treads if t[3]['floor']==f and t[1]>LV[t[3]['wing']][str(f)][0]+.75 and t[2]<LV[t[3]['wing']][str(f)][0]+1.5]
    g=fr.difference(unary_union(ob)).buffer(-.27);g=list(getattr(g,'geoms',[g]))
    if not g: continue
    mn=max(g,key=lambda k:k.area)
    for r,p in RM:
        if r['floor']==f and not r['code'].endswith('ST004') and p.intersection(mn).area<.02: hit('room_unreachable',r['code'],(*r['c'],r['z0']),f'{r["area"]} m2 cut off from the rest of level {f}')
# ---- mesh checks on the GLB
raw=open(B+'/out/house_raw.glb','rb').read();jl=struct.unpack('<I',raw[12:16])[0];G=json.loads(raw[20:20+jl]);bn=raw[28+jl:]
TY={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(i):
    a=G['accessors'][i];v=G['bufferViews'][a['bufferView']];t=np.dtype(TY[a['componentType']]);k=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',t.itemsize*k)
    r=np.lib.stride_tricks.as_strided(np.frombuffer(bn,t,offset=o,count=((a['count']-1)*st//t.itemsize+k)),(a['count'],k),(st,t.itemsize)).copy()
    return r/np.iinfo(t).max if a.get('normalized') else r
par={c:i for i,n in enumerate(G['nodes']) for c in n.get('children',[])};TP=[];TM=[];TO=[];TU=[];TC=[];names=[]
for i,n in enumerate(G['nodes']):
    if 'mesh' not in n or n['name'].startswith('Door') or not n['name'].startswith(W3): continue
    o=np.zeros(3);k=i
    while k is not None: o+=np.array(G['nodes'][k].get('translation',(0,0,0)));k=par.get(k)
    for pr in G['meshes'][n['mesh']]['primitives']:
        ix=acc(pr['indices']).ravel().astype(int).reshape(-1,3);p=acc(pr['attributes']['POSITION'])+o;p=np.stack([p[:,0],-p[:,2],p[:,1]],1);names.append((n['name'],G['materials'][pr['material']]['name'].split('.')[0]))
        TP.append(p[ix]);TO.append(np.full(len(ix),len(names)-1));TU.append(acc(pr['attributes']['TEXCOORD_0'])[ix]);TC.append((acc(pr['attributes']['COLOR_0'])[ix][:,:,1]**2) if 'COLOR_0' in pr['attributes'] else np.ones((len(ix),3)))
P=np.concatenate(TP).astype(float);O=np.concatenate(TO);U=np.concatenate(TU);C=np.concatenate(TC).mean(1);N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(N,axis=1)/2;ok=A>1e-6;P,O,U,C,N,A=(v[ok] for v in(P,O,U,C,N,A));N=N/(2*A[:,None]);X=P.mean(1)
on=np.array([n for n,_ in names]);mn=np.array([m for _,m in names]);obj=on[O];mat=mn[O]
roof=np.char.find(obj.astype(str),'Roof')>=0
V=np.concatenate([P[roof].reshape(-1,3),X[roof]]);vo=np.concatenate([np.repeat(obj[roof],3),obj[roof]])
kd=STRtree([Point(v[:2]) for v in V])
for r,p in RM:
    i=kd.query(p.buffer(-.05),predicate='contains') if not p.buffer(-.05).is_empty else [];i=[j for j in i if r['z0']+.1<V[j,2]<r['z1']-.06]
    if len(i): hit('roof_inside_room',r['code'],V[i[0]],f'{len(i)} points of {sorted(set(map(str,vo[i])))}')
fl=(N[:,2]>.9)&(np.char.find(obj.astype(str),'FloorSlab')>=0);kf=STRtree([Point(v[:2]) for v in X[fl]]);Zf=X[fl][:,2];Cf=C[fl];L={}
for r,p in RM:
    i=[j for j in kf.query(p,predicate='contains') if abs(Zf[j]-r['z0'])<.05]
    if i:
        v=float(np.median(Cf[i]));L[r['code']]=v
        if v<.0008: hit('unlit_room',r['code'],(*r['c'],r['z0']),f'floor light {v:.5f}')
        elif v<.006: hit('dark_room',r['code'],(*r['c'],r['z0']),f'floor light {v:.4f}',True)
w=np.char.endswith(obj.astype(str),'_Walls')&(A>.02);rev=collections.Counter()
for wg,f in walls:
    z=LV[wg][str(f)][0];wl=unary_union([p for e,p in WE if e['wing']==wg and e['floor']==f and e['z0']<z+1.6<e['z1']]);s=np.nonzero(w&(np.char.startswith(obj.astype(str),f'{wg}_L{f}'))&(np.abs(N[:,2])<.1)&(np.abs(X[:,2]-z-1.6)<.25))[0];pw=prep(wl.buffer(-.002))
    for j in s:
        if pw.contains(Point(X[j,:2]+N[j,:2]*.03)) and not pw.contains(Point(X[j,:2]-N[j,:2]*.03)): rev[(wg,f)]+=1
for k,n in rev.items():
    if n>3: hit('reversed_faces',f'{k[0]}-L{k[1]}',(0,0,0),f'{n} wall triangles')
e1=P[:,1]-P[:,0];e2=P[:,2]-P[:,0];x=np.linalg.norm(e1,axis=1);t1=e1/x[:,None];a2=(e2*t1).sum(1);b2=np.linalg.norm(e2-a2[:,None]*t1,axis=1);u1=U[:,1]-U[:,0];u2=U[:,2]-U[:,0];dx=u1/x[:,None];dy=(u2-dx*a2[:,None])/np.maximum(b2,1e-9)[:,None]
J=np.stack([dx,dy],2);sv=np.linalg.svd(J,compute_uv=False);tex=np.isin(mat,['render','ashlar','rubble','limestone','slate','lead','boards','flags','stone','cement','plinth','granite','mossy'])&(A>.02);bad=tex&(sv[:,0]>1.5*np.maximum(sv[:,1],1e-9))
for k,n in collections.Counter(zip(obj[bad],mat[bad])).items(): hit('stretched_uv',k[0],X[np.nonzero(bad&(obj==k[0])&(mat==k[1]))[0][0]],f'{n} {k[1]} triangles',True)
big=np.nonzero(A>.03)[0];key=collections.defaultdict(list)
for j in big: key[(*np.round(N[j]*50).astype(int),round(float(N[j]@P[j,0])/.002))].append(j)
zf={}
for k,js in key.items():
    if len(js)<2 or len(set(mat[js]))<2: continue
    n=N[js[0]];a=np.cross(n,(0,0,1) if abs(n[2])<.9 else (1,0,0));a/=np.linalg.norm(a);b=np.cross(n,a);S=[Polygon(np.stack([P[j]@a,P[j]@b],1)) for j in js];t=STRtree(S);ii,jj=t.query(S)
    for i,j in zip(ii,jj):
        if i<j and mat[js[i]]!=mat[js[j]] and S[i].is_valid and S[j].is_valid:
            ar=S[i].intersection(S[j]).area
            if ar>.02: q=zf.setdefault(tuple(sorted((f'{obj[js[i]]}:{mat[js[i]]}',f'{obj[js[j]]}:{mat[js[j]]}'))),[0,X[js[i]]]);q[0]+=ar
for k,(ar,at) in zf.items(): hit('coplanar_zfight',' = '.join(k),at,f'{ar:.1f} m2',True)
for n in G['nodes']:           # a leaf takes one flat light value; compare it with the rooms it joins
    if n['name'].startswith('Door|') and (n['name'].split('|')[1] in W3):
        d=M['doors'][int(n['name'].split('|')[3])];a,b,c,ci,u,o,wd,q=geo(d);l=[L[k] for k in(room(d['floor'],*(c+o*.4)),room(d['floor'],*(ci-o*.4))) if k in L];am=n.get('extras',{}).get('amb')
        if l and am and not d['ext'] and am>4*max(max(l),.004): hit('glowing_door',d['name'],(*c,d['z0']),f'door {am:.3f}, brighter room {max(l):.4f}',True)
# ---- optional: drive the viewer
if '--walk' in sys.argv:
    R={'main stair up':(3.5,[(12.4,9.04),(8.6,9.04),(7.2,9.3),(7.23,13.8),(7.6,14.36),(12.8,14.3)]),'main stair down':(8.4,[(11.6,14.36),(8,14.36),(7.23,14.2),(7.23,9.6),(7.9,9.04),(12.4,9.04)]),
     'back stair L2 down to L1':(3.5,[(15.53,18.3),(15.53,22.2),(17.01,22.2),(17.01,18)]),'back stair L3 down to L2':(8.4,[(15.53,18.2),(15.53,22.2),(17.01,22.2),(17.01,18.2)]),
     'East Wing stair down':(3.5,[(13.03,26.2),(13.03,37),(13.5,37.62),(17.6,37.62)]),'L1 steps Main House to East Wing':(0,[(12.99,21.5),(12.99,24.6)]),'front door to stair hall':(3.5,[(11.9,-1.2),(11.9,1.5),(12.38,6.3),(12.4,9.04)]),'L2 hall to East Wing':(3.5,[(13.03,14.5),(13,25.5)])}
    a=[]                       # edit the way-points if a stair is re-planned
    for n,(z,p) in R.items(): a+=['''app.setMode('walk');const W=%s;for(const k in app.keys)app.keys[k]=false;app.look([...W[0],%f],[...W[1],%f]);let ok=true,at;for(let j=1;j<W.length&&ok;j++){let n=0;app.keys.KeyW=true;for(;n<160;n++){const p=app.info().p,dx=W[j][0]-p[0],dy=W[j][1]+p[2];at=[p[0],-p[2],p[1]-1.68];if(Math.hypot(dx,dy)<.25)break;app.turn(Math.atan2(-dx,dy),0);app.step(.05);}app.keys.KeyW=false;ok=n<160;}r=[ok,at];'''%(json.dumps(p),z+1.68,z+1.68),'-']
    SER['walk_blocked']=[];L_=[l for l in subprocess.run(['node','work/shot.mjs',*a],cwd=B,capture_output=True,text=True).stdout.splitlines() if l.startswith('- ')]
    assert len(L_)==len(R),'viewer did not run'
    for n,l in zip(R,L_):
        k,at=json.loads(l[2:])[0]
        if not k: hit('walk_blocked',n,at,'walker stuck here')
for T,X_ in(('SERIOUS',SER),('WARNING',WRN)):
    print(T)
    for c,v in X_.items():
        print(f'  {len(v):4d}  {c}   '+(' '.join(f'{w[:2].upper()}:{k}' for w,k in collections.Counter('East' if n.startswith('E') else 'West' if n.startswith('W') else 'Main' for n,_,_ in v).items())))
        if VB:
            for n,a,t in v: print('          ',n,a,t)
sys.exit(1 if any(SER.values()) else 0)
