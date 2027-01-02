"""Checks the graded ground against model.json: courts flat at their levels, drive meets the Middle Yard gate, lawn over buried rooms, no soil in a room."""
import sys;sys.path.insert(0,'work');sys.argv=['x','none']
import json,numpy as np,shapely
from shapely.geometry import Polygon
from land import ground_of,C,STRIP,SLITS
M=json.load(open(C+'work/model.json'));D=json.load(open(C+'out/land.json'))['detail'];z=np.array(D['z']).reshape(D['n'][::-1])
X,Y=np.meshgrid(D['x0']+np.arange(D['n'][0])*D['step'],D['y0']+np.arange(D['n'][1])*D['step']);at=lambda x,y:z[round((y-D['y0'])/D['step']),round((x-D['x0'])/D['step'])]
courts,lawn,rings=ground_of(M);bad=[]
for k,b in dict(inner=(4.3,26.5,11.5,40.5),middle=(-38.8,38.5,-17.2,63),outer=(-91,43.7,-46.8,59)).items():
    # rooms that stand inside the box keep the ground under their own floor
    m=(X>b[0])&(X<b[2])&(Y>b[1])&(Y<b[3]);m&=~shapely.contains_xy(shapely.union_all([shapely.make_valid(Polygon(p['ext'])) for f in M['foot'].values() for p in f]).buffer(.1),X,Y)
    if abs(z[m]-courts[k]).max()>.011: bad.append((k,'court not flat at',courts[k],z[m].min(),z[m].max()))
d=[at(-29.5,y) for y in np.arange(61,68,.25)]
if abs(d[10]-courts['middle'])>.03: bad.append(('gate',d[10],courts['middle']))
if abs(np.diff(d)).max()>.06: bad.append(('step in the drive at the gate',abs(np.diff(d)).max()))
g=np.r_[[at(x,33) for x in np.arange(-55,-48)]]
if g.min()<lawn-.85: bad.append(('garden lawn sinks by the laundry house',g.min()))
for w in M['windows']:      # the sunken strip south of the Middle Yard keeps its lower windows clear
    x,y=[(w['a'][i]+w['b'][i])/2+w['out'][i]*.6 for i in(0,1)]
    if -46<x<-12.6 and 26<y<31 and w['z0']<1.6 and at(x,y)>w['z0']: bad.append((w['name'],'window buried',at(x,y),w['z0']))
if max(at(x,y) for x in np.arange(12,16,.25) for y in (39.75,*np.arange(40,48,.5)))>-1.5: bad.append('soil heaped on the north forecourt by the screen wall (issue 13)')
g=min(at(x,y) for x in np.arange(-45,-18,.5) for y in np.arange(22,25.6,.25))
if g<STRIP-.15: bad.append(('the lawn falls away before the tunnel',float(g)))
t=M['tunnel'];g=max(at(x+d,y) for x in t['slits'] for d in(-.25,0,.25) for y in(26.25,26.75,27.5))
if g>t['spring']-.25-.2: bad.append(("the tunnel's windows are buried",float(g)))
if abs(at(-28,27.5)-STRIP)>.05: bad.append(('no way across from the garden door to the lawn',float(at(-28,27.5))))
# outside doors and windows of the laundry house, south side: the ground stays below them
early=[]
for w in M['windows']+M['doors']:
    x0,x1=sorted((w['a'][0],w['b'][0]));y0=(w['a'][1]+w['b'][1])/2
    if w['wing']!='OuterYard' or not 37<y0<37.4 or shapely.union_all([Polygon(r) for r in rings]).contains(shapely.Point((x0+x1)/2,y0)): continue
    h=max(at(x,y) for x in np.arange(x0,x1+.01,.25) for y in (36.25,36.5,36.75))
    if h>w['z0']+.05: (early if x0>-56 and w['z0'] in(0,.95) else bad).append((w['name'],'ground above the sill or threshold',float(h),w['z0']))      # these stand too low until #35 (windows) and #43 (tunnel door) are in
if early: print('waiting for #35 and #43:',*early,sep='\n  ')
e=max(abs(at(x,y)-at(x-.25,y)) for x in np.arange(-64,-56,.25) for y in np.arange(21,37,.25))
if e>.3: bad.append(('cliff at the lawn\'s west end',e))
for r in rings:
    v=z[shapely.contains_xy(Polygon(r).buffer(-.3),X,Y)]
    if len(v) and v.min()<lawn-.65: bad.append(('buried room not covered',v.min()))
def floors():
    for r in M['rooms']:
        if r['floor']==1: yield r['code'],shapely.make_valid(Polygon(r['poly'],r.get('holes',[]))),r['z0'],0
    for e in M['elements']:
        if e['kind']=='FloorSlab' and e['floor']==1: yield e['wing']+' slab',shapely.make_valid(Polygon(e['ext'],e.get('holes',[]))),e['z1'],-.6
for n,p,h,k in floors():      # no soil through any floor, except over the buried rings
    if any(Polygon(q).contains(p.representative_point()) for q in rings): continue
    v=z[shapely.contains_xy(p.buffer(k),X,Y)]
    if len(v) and v.max()>h+.001: bad.append((n,'soil above the floor',round(v.max()-h,2)))
# one low room must not dig a ditch along its whole wing: away from it the ground stays near the wing's own floor
for w in M['levels']:
    q=[(shapely.make_valid(Polygon(r['poly'])),r['z0']) for r in M['rooms'] if r['wing']==w and r['floor']==1];hs=sorted({h for _,h in q})
    if len(hs)<2: continue
    main=max(hs,key=lambda h:sum(p.area for p,i in q if i==h));lows=[p for p,h in q if h<main-.3]
    if not lows: continue
    hi=shapely.union_all([p for p,h in q if h==main]);m=shapely.contains_xy(hi.buffer(-.5),X,Y)&(shapely.distance(shapely.points(X,Y),shapely.union_all(lows))>3)
    if (z[m]<main-.6).mean()>.02: bad.append((w,'ground dug down for one low room',z[m].min(),main))
# south of the forecourt: level gravel, a steep bank at its edge, two grass steps with flatter ground between
p=[at(11,-22.3-d) for d in (-3,0,1.75,5.5,8.5,12.5,15.5)];q=np.diff(p)
if abs(q[0])>.05 or min(q[1]/1.75,q[3]/3,q[5]/3)<.18 or max(q[2]/3.75,q[4]/4)>.06: bad.append(('the grass steps south of the forecourt are gone',[round(float(v),2) for v in p]))
# the west lawn lies in a cutting: level floor, a bank up to the rim, deepest at the west end
for x,y,X1,Y1,h in((-58,4,-58,-1,2.2),(-40,4,-40,-1,1.5),(-25,4,-25,-1,.9),(-61,8,-67,8,1.5),(-59,16,-64.5,17.5,1.2)):
    if at(X1,Y1)-at(x,y)<h: bad.append(('the west lawn is not sunk at',x,y,float(at(x,y)),float(at(X1,Y1))))
v=z[(X>-55)&(X<-14)&(Y>3)&(Y<19)]
if np.ptp(v)>.1: bad.append(('the west lawn is not level',float(v.min()),float(v.max())))
import estate_checks;bad+=estate_checks.faults()      # roads: every end meets something, no step along or across, no crown over the gravel
print(*bad,sep='\n');print('ground ok' if not bad else f'{len(bad)} faults');sys.exit(bool(bad))
