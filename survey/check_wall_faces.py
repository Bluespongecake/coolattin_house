"""Wall faces over openings: in every room the wall at ceiling level must run straight past each opening.
  step: a jog of .4 to 25 cm in the face, within 6 cm of an opening's jamb    slit: an open gap under 3 cm wide there
Usage: build/venv/bin/python survey/check_wall_faces.py [model.json] [-v]. Exit 1 if any is left (real returns of the wall beside an opening are listed too)."""
import json,math,sys,os,collections
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
H=os.path.dirname(os.path.abspath(__file__));A=[a for a in sys.argv[1:] if a!='-v'];M=json.load(open(A[0] if A else H+'/../build/work/model.json'))
P=lambda g:[p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>1e-7]
W=[(e['z0'],e['z1'],Polygon(e['ext'],e['holes']).buffer(0)) for e in M['elements'] if e['kind']=='Walls']
Q=[(o['floor'],o['z0'],o['z1'],[o['a'],o['b'],o['bi'],o['ai']]) for k in('windows','doors') for o in M[k]]
def face(z,b): return unary_union([p for a,c,p in W if a<=z<=c and p.intersects(b)]).intersection(b)
def jogs(ring):
    c=list(Polygon(ring).simplify(.0015).exterior.coords)[:-1];n=len(c)
    for i in range(n):
        p,a,b,q=(c[(i+k)%n] for k in range(4));l=math.dist(a,b)
        if not .004<l<.25 or math.dist(p,a)<.05 or math.dist(b,q)<.05: continue
        an=lambda s,t:math.atan2(t[1]-s[1],t[0]-s[0]);u=(an(b,q)-an(p,a)+math.pi)%(2*math.pi)-math.pi;v=abs((an(a,b)-an(p,a)+math.pi)%(2*math.pi)-math.pi)
        if abs(u)<.15 and .6<v<2.55: yield ((a[0]+b[0])/2,(a[1]+b[1])/2),l*math.sin(v)
assert len(list(jogs([(0,0),(1,0),(1,.05),(2,.05),(2,2),(0,2)])))==1 and not list(jogs([(0,0),(2,0),(2,2),(0,2)]))
bad=[]
for r in M['rooms']:
    if r['wing']=='OuterYard' or r.get('void'): continue
    p=Polygon(r['poly'],r['holes']).buffer(0);b=p.buffer(.8,join_style=2)
    for nm,z in(('head',r['z1']-.06),('foot',r['z0']+.03)):
        S=face(z,b);free=[g for g in P(p.buffer(.35,join_style=2).difference(S.buffer(.0005))) if g.intersection(p).area>.5]
        ops=[q for f,z0,z1,q in Q if f==r['floor'] and (z1<z if nm=='head' else z0>z+.1) and Polygon(q).convex_hull.distance(p)<.5]
        J=[Point(k) for q in ops for k in q]
        for g in free:
            for c,l in jogs(g.exterior.coords):
                if any(j.distance(Point(c))<.2 for j in J): bad.append((r['code'],nm,'step',round(l*1000),[round(v,2) for v in c]))
        for g in P(S.buffer(.015,join_style=2).buffer(-.015,join_style=2).difference(S.buffer(1e-5))):
            l=g.length/2
            if l>.06 and g.area/l>.0008 and g.distance(p)<.1 and any(j.distance(g)<.06 for j in J): bad.append((r['code'],nm,'slit',round(g.area/l*1000,1),[round(v,2) for v in g.centroid.coords[0]]))
if '-v' in sys.argv: print(*bad,sep='\n')
print(len(bad),'faults in',len({b[0] for b in bad}),'rooms',dict(collections.Counter((b[1],b[2]) for b in bad)));sys.exit(bool(bad))
