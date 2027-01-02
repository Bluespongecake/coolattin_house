"""Skirtings must lie against the wall they belong to (owner, 2027-01-02: "floorboards not attached to walls").
For every room: the boards that are really drawn (joinery.json for the three house wings, model.json's own strips elsewhere) are walked in .1 m steps and the gap to the nearest wall at skirting height is measured.
Run: BUILD=.../build venv/bin/python survey/check_skirting.py [model.json joinery.json]. Exit 1 if more than .3 m of a room's board stands over .05 m clear."""
import json,os,sys,numpy as np
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
B=os.environ.get('BUILD',os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/build')+'/work/';a=sys.argv[1:]
M=json.load(open(a[0] if a else B+'model.json'));J={r['code']:r for r in json.load(open(a[1] if len(a)>1 else B+'joinery.json'))['rooms']}
EL=[(e,Polygon(e['ext'],e['holes']).buffer(0)) for e in M['elements'] if e['kind'] in('Walls','Joinery') and e['wing']!='SiteWalls'];W={};bad=0;tot=0.
def wall(z):
    if z not in W: W[z]=unary_union([p for e,p in EL if e['kind']=='Walls' and e['z0']<z+.05<e['z1']])
    return W[z]
for r in M['rooms']:
    z=r['z0'];w=wall(z)
    if r['code'] in J: L=[LineString(l) for l in J[r['code']].get('sk') or [] if len(l)>1]
    else:
        R=Polygon(r['poly'],r['holes']).buffer(.05)
        L=[p.exterior for e,p in EL if e['kind']=='Joinery' and e['floor']==r['floor'] and abs(e['z0']-z)<.01 and e['z1']-z<.3 and R.contains(p.representative_point())]
    P=[l.interpolate(t) for l in L for t in np.arange(.05,l.length,.1)];g=np.array([w.distance(p) for p in P]) if P else np.zeros(1);n=.1*(g>.05).sum();tot+=.1*len(P)
    if n>.3: bad+=1;print(f"{r['code']:12s} {n:5.1f} m clear of the wall, up to {g.max():.2f} m at",[round(c,2) for c in P[int(g.argmax())].coords[0]])
print(f'{len(M["rooms"])} rooms, {tot:.0f} m of skirting, {bad} rooms with boards standing clear');sys.exit(bool(bad))
