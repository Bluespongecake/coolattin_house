import json,sys
from shapely.geometry import Polygon,box
import os
m=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/model.json'))
for nm,B,z0,z1 in(('flight2',box(2.05,24.1,4.8,25.25),6.3,9.2),('walk',box(4.9,25.15,8.4,25.8),6.0,8.0),('top landing',box(8.5,24.1,11.0,25.8),6.0,8.0),('flight1',box(5,24.1,8.3,24.7),6.0,7.9)):
    for e in m['elements']:
        if e['z0']<z1 and e['z1']>z0 and e['kind']!='Stairs':
            g=Polygon(e['ext'],e['holes']).buffer(0).intersection(B)
            if g.area>.02: print(nm,e['wing'],e['floor'],e['kind'],str(e.get('name'))[:30],round(e['z0'],2),round(e['z1'],2),[round(v,2) for v in g.bounds])
print([(s['name'],s['floor'],round(s['z0'],2),round(s['z1'],2)) for s in m['stairs'] if 'ST004' in s['name']])
