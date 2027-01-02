#!/usr/bin/env python3
"""Every room needs a ceiling: the floor or ceiling slab over it, less the stair wells. Usage: check_ceilings.py model.json   (exit 1 when a patch over 0.3 m2 is open)"""
import json,sys
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
def check(M):
    out=[];slabs=[(e,Polygon(e['ext'],e['holes']).buffer(0)) for e in M['elements'] if e['kind'] in('FloorSlab','CeilingSlab','FlatRoof')]
    wells=unary_union([box(min(s['a'][0],s['b'][0])-s['width']-.6,min(s['a'][1],s['b'][1])-s['width']-.6,max(s['a'][0],s['b'][0])+s['width']+.6,max(s['a'][1],s['b'][1])+s['width']+.6) for s in M['stairs']])
    for r in M['rooms']:
        if r.get('z1') is None or r['wing']=='OuterYard' and r['floor']==1 or r['code'].startswith('MH-ST0'): continue      # outer yard: open to the roof slopes; MH-ST02, 03: under the dome (detail_stairhall.py)
        p=Polygon(r['poly'],r['holes']).buffer(0);over=unary_union([q for e,q in slabs if r['z0']+1.8<e['z0']<r['z1']+1.2])
        for g in getattr(p.difference(over.buffer(.05)),'geoms',[p.difference(over.buffer(.05))]):
            g=g.difference(wells)
            if g.area>.3: out.append((r['code'],r['floor'],round(g.area,1),[round(v,1) for v in g.bounds]))
    return out
if __name__=='__main__':
    o=check(json.load(open(sys.argv[1])));print('open ceilings:',len(o));[print(' ',*x) for x in o];sys.exit(bool(o))
