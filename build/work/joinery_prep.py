"""Joinery prep (venv python, shapely): model.json + plans + SURVEY room files -> joinery.json, finishes.json, unsure_joinery.json.
Run automatically by detail_joinery.build(). All geometry is derived from the walls as modelled, so a new model.json needs no edits here."""
import json,math,os,sys,glob
from shapely.geometry import Polygon,Point,LineString,MultiLineString,box
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
H=os.path.dirname(os.path.abspath(__file__))
SURVEY=os.environ.get('SURVEY',os.path.expanduser('~/Library/Mobile Documents/com~apple~CloudDocs/Projects/2023 B House/L&H/model/source/survey'))
sys.path.insert(0,H);from joinery_rooms import ROOMS,FIRES,HALL,NEUTRAL,DEFAULT_MH,DEFAULT_WING
M=json.load(open(H+'/model.json'));WINGS=('MainHouse','EastWing','WestWing')
polys=lambda g:[p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>1e-4]
lines=lambda g:[l for l in getattr(g,'geoms',[g]) if l.geom_type in('LineString','LinearRing') and l.length>.01]
EL=[(e['z0'],e['z1'],Polygon(e['ext'],e['holes']).buffer(0)) for e in M['elements'] if e['kind']=='Walls' and e['wing'] in WINGS+('MiddleYard',)]
_S={}
def solid(z):
    z=round(z,2)
    if z not in _S: _S[z]=unary_union([p for a,b,p in EL if a-1e-6<=z<=b+1e-6])
    return _S[z]
def rnd(cs,n=4): return [[round(x,n),round(y,n)] for x,y in cs]
# ---------- survey files: later files win field by field over the table in joinery_rooms.py
SV={}
for f in ('rooms_L1','rooms_L3','rooms_WW','rooms_EW','rooms_L2'):
    p=f'{SURVEY}/{f}.json'
    if os.path.exists(p):
        try:
            d=json.load(open(p));d=d if isinstance(d,list) else d.get('rooms',list(d.values()))
            for r in d:
                if isinstance(r,dict) and r.get('code'): SV[r['code']]=r
        except Exception as e: print('SURVEY FILE UNREADABLE',f,e)
print('survey rooms',len(SV))
# ---------- rooms: true wall faces at ceiling level (every opening is sealed there by its lintel)
RM=[];BOW=M.get('bows',{})
for r in M['rooms']:
    if r['wing'] not in WINGS: continue
    p=Polygon(r['poly'],r['holes']).buffer(0);W=solid(r['z1']-.04);x0,y0,x1,y1=p.bounds
    free=box(x0-.6,y0-.6,x1+.6,y1+.6).difference(W).buffer(-.005,join_style=2).buffer(.005,join_style=2);c=p.representative_point()
    q=[g for g in polys(free) if g.contains(c)];out=q[0] if q else p
    if out.area>p.area*1.6+1 or out.area<p.area*.6: out=max(polys(q[0].intersection(p.buffer(.08,join_style=2))),key=lambda g:g.area) if q and q[0].area>p.area else p          # not sealed at the top: the walls that are there, and the plan's outline across the gaps
    out=out.buffer(.05,join_style=2).buffer(-.05,join_style=2)       # drop slivers and arrowhead nibs
    out=max(polys(out),key=lambda g:g.area).simplify(.004)
    RM.append(dict(code=r['code'],wing=r['wing'],floor=r['floor'],z0=r['z0'],z1=r['z1'],P=out,area=r['area']))
for r in RM:                                                         # overlaps from fallbacks: smaller room wins
    for s in RM:
        if s is not r and s['z0']==r['z0'] and s['area']<r['area'] and r['P'].intersection(s['P']).area>.05: d=polys(r['P'].difference(s['P']));r['P']=max(d,key=lambda g:g.area) if d else r['P']
def room_at(x,y,z):
    for r in RM:
        if r['z0']-.3<=z<=r['z1']+.3 and r['P'].contains(Point(x,y)): return r
# ---------- opening zones: the hole through the wall, as cut
ZN=[]
def zone(kind,i,it):
    zc=max(v[1] for k,v in M['levels'][it['wing']].items() if int(k)==it['floor'])-(.54 if (it['wing'],it['floor'])==('MainHouse',2) else .34);zm=it['z0']+min(1.1,(it['z1']-it['z0'])*.45)
    q=Polygon([it['a'],it['b'],it['bi'],it['ai']]).buffer(0);c=q.centroid;b=c.buffer(2.2)
    Z=solid(zc).intersection(b).difference(solid(zm).buffer(.003)).buffer(.04,join_style=2).buffer(-.04,join_style=2)
    oth=[Polygon([o['a'],o['b'],o['bi'],o['ai']]).buffer(.005,join_style=2) for k in('windows','doors') for o in M[k] if o is not it and o['floor']==it['floor'] and min(o['z1'],it['z1'])>max(o['z0'],it['z0'])]+([z['P'].buffer(.005) for z in ZN if z['kind']=='window' and z['floor']==it['floor']] if kind!='window' else [])
    Z=Z.difference(unary_union([p for p in oth if p.centroid.distance(c)>.6 and p.intersection(q).area<.3*q.area]).difference(q))      # two openings that touch stay two: a door's lining ran on through the window beside it, its panelled soffit across the glass (owner, 2027-01-02)
    g=[p for p in polys(Z.buffer(-.01).buffer(.01,join_style=2)) if p.intersects(q.buffer(-.02))]
    if not g: return
    g=max(g,key=lambda p:p.intersection(q).area).simplify(.004)
    if g.area>6: return
    if kind=='cased' and any(z['floor']==it['floor'] and min(z['z1'],it['z1'])>max(z['z0'],it['z0']) and z['P'].intersection(g).area>.7*g.area for z in ZN): return      # drawn twice on the plan
    con=[];L=g.exterior
    for r in RM:
        if not(r['z0']-.3<=zm<=r['z1']+.3) or r['P'].distance(g)>.06: continue
        s=lines(r['P'].exterior.intersection(g.buffer(.04,join_style=2)))
        sg=[(p,q) for l in s for p,q in zip(l.coords,l.coords[1:])]
        if not sg: continue
        p,q=max(sg,key=lambda t:math.dist(*t));l=math.dist(p,q)
        arc=BOW.get(r['code'])
        if arc and all(abs(math.dist(v,arc[:2])-arc[2])<.03 for t in sg for v in t):      # an opening in a bow: many short faces, trimmed on the chord
            v=[v for t in sg for v in t];p,q=max(((a,b) for a in v for b in v),key=lambda t:math.dist(*t));l=math.dist(p,q)
        else: arc=None
        if l<.3: continue
        e=((q[0]-p[0])/l,(q[1]-p[1])/l);t=[(x-p[0])*e[0]+(y-p[1])*e[1] for a in sg for x,y in a if abs(-(x-p[0])*e[1]+(y-p[1])*e[0])<(.2 if arc else .05)];t0,t1=min(t)+.04,max(t)-.04
        if t1-t0<.35: continue
        A=(p[0]+e[0]*t0,p[1]+e[1]*t0);B=(p[0]+e[0]*t1,p[1]+e[1]*t1)
        u=((B[0]-A[0])/math.dist(A,B),(B[1]-A[1])/math.dist(A,B));m=((A[0]+B[0])/2,(A[1]+B[1])/2);n=(-u[1],u[0])
        if not r['P'].contains(Point(m[0]+n[0]*.12,m[1]+n[1]*.12)): A,B=B,A;u=(-u[0],-u[1]);n=(-n[0],-n[1])
        con.append(dict(room=r['code'],wing=r['wing'],a=rnd([A])[0],b=rnd([B])[0],n=[round(v,5) for v in n],arc=arc))   # left to right seen from... b->a ; n points into the room
    ZN.append(dict(kind=kind,i=i,wing=it['wing'],floor=it['floor'],z0=it['z0'],z1=it['z1'],c=[round(c.x,3),round(c.y,3)],P=g,zm=zm,con=con,arch=it.get('arch',False),ext=it.get('ext',False)))
for k,n in (('windows','window'),('doors','door')):
    for i,it in enumerate(M[k]):
        if it['wing'] in WINGS and not it.get('dummy'): zone(n,i,it)
have=[(z['floor'],z['P'].buffer(.03)) for z in ZN]
for fl in (1,2,3):
    for o in json.load(open(f'{H}/plan{fl}.json'))['ops']:
        c=Point(o['c'])
        w=next((w for w in WINGS if any(Polygon(p['ext'],p['holes']).buffer(.05).contains(c) for p in M['foot'].get(w+str(fl),[]))),None)
        if not w or o['kind'] in('fire','window','extdoor') or any(f==fl and p.contains(c) for f,p in have): continue
        z0=M['levels'][w][str(fl)][0];Q=[tuple(p) for p in o['quad']]
        it=dict(wing=w,floor=fl,a=Q[0],b=Q[1],ai=Q[3],bi=Q[2],z0=z0,z1=z0+2.1)
        c0=o['c'];h=[a for a,b,p in EL if a>z0+1.2 and a<z0+4 and p.contains(c)]
        if not h or solid(z0+.5).contains(c): continue
        it['z1']=min(h);n=len(ZN);zone('cased',-1,it)
        if len(ZN)>n: have.append((fl,ZN[-1]['P'].buffer(.03)))
print('zones',len(ZN),{k:sum(z['kind']==k for z in ZN) for k in('window','door','cased')})
# ---------- per-room spec = defaults < table < survey
def spec(r):
    s=json.loads(json.dumps(DEFAULT_MH if r['wing']=='MainHouse' else DEFAULT_WING));t=ROOMS.get(r['code'],{})
    known=bool(t);s.update(t);v=SV.get(r['code'])
    if v:
        v=json.loads(json.dumps(v));w=v.get('walls')
        if isinstance(w,dict):
            if r['code']=='MH-L2010': w.pop('per_wall',None)      # the survey's raw elevations show furniture: mktex_library.py cleans them into j_lib_*
            if r['code']=='MH-L2-u02': w['tex']=None;t.update(wall_tex='j_bareplaster.jpg',wall_tex_m=[1.8,1.8])
        s.update(t)
        ev=v.get('evidence') or s.get('evidence')
        if ev in('plan_only','none'): 
            if not known: s=json.loads(json.dumps(NEUTRAL))
        else: known=True
        s['evidence']=ev if not(known and ev in('plan_only','none')) else s.get('evidence','partial')
        w=v.get('walls') or {}
        if isinstance(w,dict):
            if w.get('colour'): s['wall']=w['colour']
            pw={k[0].upper():x for k,x in (w.get('per_wall') or {}).items() if k[:1].upper() in 'NSEW' and isinstance(x,(str,dict))}
            if pw: s['per_wall']={**s.get('per_wall',{}),**{k:(x if isinstance(x,dict) else {'tex':x} if x.endswith(('.jpg','.png')) else {'colour':x}) for k,x in pw.items() if isinstance(x,dict) or x.startswith('#') or x.endswith(('.jpg','.png'))}}
            if w.get('tex') and os.path.exists(f"{SURVEY}/tex/{w['tex']}"): s['wall_tex']=w['tex'];s['wall_tex_m']=w.get('tex_size_m') or [2,2]
        for k,d in (('floor','floor'),('ceiling','ceiling')):
            f=v.get(k) or {}
            if isinstance(f,dict) and f.get('colour'): s[d]=f['colour']
        f=v.get('floor') or {}
        if isinstance(f,dict):
            if f.get('board_dir') in('NS','EW'): s['board_dir']=f['board_dir']
            if f.get('finish'): s['floor_finish']=f['finish']
        for k in('skirting','dado','picture_rail','cornice'):
            if k in v:
                x=v[k]
                if x is None:
                    if k!='skirting' and k not in t and k in (v.get('measured') or [])+[q for q in v if v.get('evidence')=='seen']: s[k]=None
                elif isinstance(x,dict): s[k]={**(s.get(k) or {}),**{a:b for a,b in x.items() if b is not None}}
        if v.get('fireplace'): s['fire']={**(s.get('fire') or {}),**{a:b for a,b in v['fireplace'].items() if b is not None}}
        for k in('fixed','unsure','ceiling_h','img','windows','doors'):
            if v.get(k): s['sv_'+k]=v[k]
        if isinstance(v.get('ceiling'),dict) and v['ceiling'].get('features'): s['ceil_features']=v['ceiling']['features']
    elif not known: s=json.loads(json.dumps(NEUTRAL))
    s.setdefault('evidence','none' if not known else 'partial');return s
for r in RM: r['spec']=spec(r)
R={(r['wing'],r['floor'],r['code']):r for r in RM};RC={r['code']:r for r in RM}
# ---------- chimneypieces: plan hearths + the owner table, given the survey's sizes
FP=[]
def wallside(r,x,y):   # nearest straight face of the room to a hearth point
    best=None;cs=list(r['P'].exterior.coords);ccw=r['P'].exterior.is_ccw
    for a,b in zip(cs,cs[1:]):
        l=math.dist(a,b)
        if l<.25: continue
        d=LineString([a,b]).distance(Point(x,y))
        if best is None or d<best[0]-1e-3 or (abs(d-best[0])<=1e-3 and l>best[1]): best=(d,l,a,b)
    if not best: return None
    d,l,a,b=best;u=((b[0]-a[0])/l,(b[1]-a[1])/l);n=(-u[1],u[0]) if ccw else (u[1],-u[0]);t=(x-a[0])*u[0]+(y-a[1])*u[1]
    return d,(a[0]+u[0]*t,a[1]+u[1]*t),n,l
seen=[]
def fire(fl,x,y,w,dep,src,cut,code=None):
    c=[]
    for r in RM:
        if r['floor']!=fl or (code and r['code']!=code): continue
        q=wallside(r,x,y)
        if q and q[0]<1.1: c.append((q[0],r,q))
    if not c: return
    d,r,q=min(c,key=lambda t:t[0])
    if r['code']=='MH-L2-u01': q=(d,(1.34,8.50),(0.,1.),2.)      # straight across the bow, on the backing model.py puts there
    if r['code'] in HALL or r['code']=='MH-L2015' or any(f==fl and math.dist((x,y),p)<.8 for f,p in seen): return
    seen.append((fl,(x,y)));s={**(r['spec'].get('fire') or {})}
    if r['code'] in FIRES: s={**s,**FIRES[r['code']]}
    st=json.dumps(s).lower();sty=s.get('style_key') or ('none' if r['spec']['evidence'] in('plan_only','none') else 'library' if r['code']=='MH-L2010' else 'adam' if any(k in st for k in('adam','frieze','urn','swag','column')) else 'plain')
    num=lambda k,dv:float(s[k]) if isinstance(s.get(k),(int,float)) and .3<s[k]<4 else dv
    FP.append(dict(code=r['code'],wing=r['wing'],floor=fl,p=[round(v,4) for v in q[1]],n=[round(v,5) for v in q[2]],hole=[round(w,3),round(dep,3)],cut=cut,w=num('w',1.55),h=num('h',1.2),style=sty,material=s.get('material',''),colour=s.get('colour'),overmantel=s.get('overmantel',''),opt={k:s[k] for k in('slip','frame','cheek','hearth','back','detail') if isinstance(s.get(k),str)},z0=r['z0'],src=src))
for fl in (1,2,3):
    for o in json.load(open(f'{H}/plan{fl}.json'))['ops']:
        if o['kind']!='fire': continue
        x,y=o['c'];Q=Polygon(o['quad']).buffer(0)
        if x<-9 or y>45 or not Q.area: continue
        fire(fl,x,y,o['w'],o['dep'],'plan hearth',True,'MH-L3009' if fl==3 and math.dist((x,y),(13.42,3.57))<.3 else None)      # stands between two rooms; L3009_W.jpg, L3010_E.jpg
for f in FIRES['_extra']: fire(f['floor'],*[float(v) for v in __import__('geom').warp(f['floor'],*f['c'])] if hasattr(__import__('geom'),'warp') else f['c'],f['w'],f['dep'],f['src'],f.get('cut',False),f.get('code'))
print('fireplaces',[(f['code'],f['style'],f['cut']) for f in FP])
# ---------- runs of skirting, dado and picture rail: the outline, less the openings and fittings
try: from geom import warp                        # plan positions -> scanned positions (core update of 29 Dec); absent on the older base
except ImportError: warp=lambda i,x,y:(x,y)
WX=lambda x,y,i=2:round(float(warp(i,x,y)[0]),3)
from joinery_rooms import FITTINGS,LIB
t=lambda p:(WX(p[0],7.2),WX(p[1],7.2));LIB=dict(LIB,door=t(LIB['door']),mantel=t(LIB['mantel']),bays=[t(p) for p in LIB['bays']],niche=[t(p) for p in LIB['niche']])
FITTINGS={k:[dict(f,box=[*[float(v) for v in warp(2,*f['box'][:2])],*[float(v) for v in warp(2,*f['box'][2:])]]) for f in v] for k,v in FITTINGS.items()}
# two doors in the thickness of one wall reach the same side of a room: only the taller one trims it
_n=[(z,c) for z in ZN if z['kind'] in('door','cased') for c in z['con']]
for i_,(z,c) in enumerate(_n):
    for y,d in _n[:i_]:
        if not d.get('dup') and not c.get('dup') and c['room']==d['room'] and c['wing']==d['wing'] and max(abs(p-q) for p,q in zip(c['a']+c['b'],d['a']+d['b']))<.35 and min(z['z1'],y['z1'])>max(z['z0'],y['z0']): (d if z['z1']>y['z1'] else c)['dup']=True
def runs(r,z,block,arch=.0):
    L=r['P'].exterior;S=solid(z);keep=L.intersection(S.buffer(.03));cut=[]
    for z_ in ZN:
        if not(z_['z0']-.02<=z<=z_['z1']): 
            if not(z_['kind']=='window' and z_['z0']-1.2<z<z_['z1'] and r['wing']=='MainHouse' and r['floor']>=2): continue
        for c in z_['con']:
            if c['room']!=r['code'] or c['wing']!=r['wing']: continue
            a,b=c['a'],c['b'];l=math.dist(a,b);u=((b[0]-a[0])/l,(b[1]-a[1])/l);e=block if z_['kind']!='cased' or arch else .0
            cut.append(LineString([(a[0]-u[0]*e,a[1]-u[1]*e),(b[0]+u[0]*e,b[1]+u[1]*e)]).buffer(.13,cap_style=2))
    for f in FP:
        if f['code']==r['code'] and z<f['z0']+f['h']:
            u=(-f['n'][1],f['n'][0]);e=f['w']/2-.02;p=f['p'];cut.append(LineString([(p[0]-u[0]*e,p[1]-u[1]*e),(p[0]+u[0]*e,p[1]+u[1]*e)]).buffer(.16,cap_style=2))
    for t in FITTINGS.get(r['code'],[]):
        if z<r['z0']+t['h']: x0,y0,x1,y1=t['box'];cut.append(box(x0,y0,x1,y1).buffer(.01,join_style=2))
    if cut: keep=keep.difference(unary_union(cut))
    ls=lines(keep);ls=lines(linemerge(MultiLineString([list(l.coords) for l in ls]))) if len(ls)>1 else ls
    out=[]
    for l in ls:
        if l.length<.06: continue
        c=rnd(l.simplify(.003).coords)
        while len(c)>2 and math.dist(c[0],c[1])<.05: c=c[1:]              # 3 cm stubs that turn the corner into an open passage
        while len(c)>2 and math.dist(c[-1],c[-2])<.05: c=c[:-1]
        k=L.project(Point(c[0]));g=LineString(c);k2=L.project(g.interpolate(min(.02,g.length/2)))         # orient along the ring
        if ((k2-k)%L.length)>L.length/2: c=c[::-1]
        out.append(c if L.is_ccw else c[::-1])
    return out
out=[];fin={}
for r in RM:
    s=r['spec'];hall=r['code'] in HALL;z0=r['z0'];sk=s.get('skirting') or {}
    aw=.15 if r['floor']==2 else .12
    P=r['P'];ring=list(P.exterior.coords)[:-1];ring=ring if P.exterior.is_ccw else ring[::-1]
    o=dict(code=r['code'],wing=r['wing'],floor=r['floor'],z0=z0,z1=r['z1'],ring=rnd(ring),holes=[rnd(h.coords[:-1]) for h in P.interiors],spec=s,hall=hall)
    if not hall:
        o['sk']=[] if s.get('skirting') is False else runs(r,z0+.06,aw)      # False: seen to have none
        d=s.get('dado')
        if d: o['dado']=runs(r,z0+(d.get('h') or .85),aw)
        d=s.get('picture_rail')
        if d: o['prail']=runs(r,z0+(d.get('h') or 2.6),aw)
    out.append(o)
    fin[r['code']]=dict(wall=dict(colour=s.get('wall'),tex=s.get('wall_tex'),tile_m=s.get('wall_tex_m'),per_wall=s.get('per_wall',{})),floor=dict(colour=s.get('floor'),finish=s.get('floor_finish'),board_dir=s.get('board_dir')),ceiling=dict(colour=s.get('ceiling')),dado=s.get('dado'),skirting=s.get('skirting'),woodwork=s.get('wood'),cornice=s.get('cornice'),evidence=s['evidence'],source=s.get('src') or s.get('sv_img'))
def openside(a,b,S):                                                 # is there open floor, not wall, behind this edge of an opening?
    l=math.dist(a,b)
    if l<.12: return False
    d=((b[0]-a[0])/l,(b[1]-a[1])/l);o=(d[1]*.07,-d[0]*.07);k=.02      # outward of an anticlockwise ring
    return LineString([(a[0]+o[0]+d[0]*k,a[1]+o[1]+d[1]*k),(b[0]+o[0]-d[0]*k,b[1]+o[1]-d[1]*k)]).intersection(S).length<.5*(l-2*k)
assert openside((0,0),(1,0),box(0,0,1,1)) and not openside((0,0),(1,0),box(0,-1,1,0))
for z in ZN:
    z['ring']=rnd(z['P'].exterior.coords[:-1] if z['P'].exterior.is_ccw else z['P'].exterior.coords[:-1][::-1]);S=solid(z.pop('zm'));del z['P']
    z['open']=[openside(a,b,S) for a,b in zip(z['ring'],z['ring'][1:]+z['ring'][:1])]      # a lining here would stand across the way through
json.dump(dict(bows=BOW,rooms=out,zones=ZN,fires=FP,lib=LIB),open(H+'/joinery.json','w'));json.dump(fin,open(H+'/finishes.json','w'),indent=1)
if os.path.isdir(SURVEY):
    json.dump(fin,open(SURVEY+'/finishes.json','w'),indent=1)
    U=[dict(code=r['code'],floor=r['floor'],what='finishes, joinery and fittings of the whole room',where=[round(v,2) for v in RC[r['code']]['P'].representative_point().coords[0]]+[r['z0']+1.2],status=r['spec']['evidence'],why='only on the floor plan; built plain and neutral',sources_checked=['tour captures in SURVEY/img','PROJ/images','web photographs in SURVEY/img']) for r in out if r['spec']['evidence'] in('plan_only','none')]
    U+=[dict(code=r['code'],floor=r['floor'],status='partial',sources_checked=['SURVEY/img','PROJ/images'],where=None,what=t,why='not visible in any image found') for r in out for t in ROOMS.get(r['code'],{}).get('unsure',[])]
    U+=[dict(code=f['code'],floor=f['floor'],what='chimneypiece design',where=f['p']+[f['z0']+.6],status='plan_only',why='hearth on the plan, no picture of the chimneypiece: plain surround used',sources_checked=['SURVEY/img','PROJ/images']) for f in FP if f['style']=='none']
    json.dump(U,open(SURVEY+'/unsure_joinery.json','w'),indent=1);print('unsure',len(U))
print('rooms',len(out),'evidence',{k:sum(r['spec']['evidence']==k for r in out) for k in('seen','partial','plan_only','none')})

#STONE
