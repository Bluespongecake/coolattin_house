"""Main House L2 room sizes in the model against the Matterport scan; exits 1 if any is out by more than 0.12 m"""
import json,os,sys
from shapely.geometry import Polygon,box
m=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/model.json'));bad=0
T={'MH-L2009':('Dining',11.20,6.65),'MH-L2010':('Library',9.15,6.55),'MH-L2011':('Drawing',12.34,6.55),'MH-L2017':('Billiards',7.25,6.66),'MH-L2007':('Dressing',5.03,6.66),'MH-ST02':('Hall',7.21,6.61)}
for r in m['rooms']:
    if r['code'] in T and r['floor']==2:
        g=Polygon(r['poly']).buffer(-.3,join_style=2).buffer(.3,join_style=2);x0,y0,x1,y1=g.bounds;n,a,b=T[r['code']];d=max(abs(x1-x0-a),abs(y1-y0-b));bad+=d>.12;print(f"{n:10s} model {x1-x0:.2f} x {y1-y0:.2f}   scan {a:.2f} x {b:.2f}  {'OUT' if d>.12 else 'ok'}")
sys.exit(bad>0)
