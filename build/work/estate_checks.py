"""The estate's roads as built (viewer/assets/land.json): every end meets something, no step along or across, no crown over the gravel. Run by test_ground.py"""
import json,os,numpy as np,shapely;from scipy.ndimage import map_coordinates as MC
from shapely.geometry import LineString,Point,Polygon,box;from shapely.ops import unary_union
from land import C,COURTS,DRIVE
GOLF=[(-592,4.2),(-545,80)]      # two buggy paths by the walled garden run out on the fairway
def faults():
    L=json.load(open(C+'viewer/assets/land.json'));E=L['estate'];bad=[];RD=[(r,LineString(r['pts'])) for r in E['roads'] if r['w']>2.2]      # narrower: garden footpaths
    x0,y0,x1,y1=L['cover'];goal=[Polygon(p).buffer(0) for p in COURTS]+[Point(E['gate']['c']).buffer(3),Point(E['garden']['gate']).buffer(3),Point(E['garden']['arch']).buffer(3),*[Point(p).buffer(1) for p in GOLF],box(x0+6,y0+6,x1-6,y1-6).exterior.buffer(6)]+[Polygon(b).buffer(8) for b in L['buildings'] if len(b)>3]
    for r,l in RD:
        for p in(Point(l.coords[0]),Point(l.coords[-1])):
            if not any(m.distance(p)<q['w']/2 for q,m in RD if m is not l) and not any(g.covers(p) for g in goal): bad.append(('a road ends nowhere',r['name'] or r['kind'],[round(v,1) for v in p.coords[0]]))
    def hz(p):
        h=np.zeros(len(p))
        for g in(L['outer'],L['inner'],L['detail']): v,u=(p[:,1]-g['y0'])/g['step'],(p[:,0]-g['x0'])/g['step'];i=(u>=0)&(v>=0)&(u<=g['n'][0]-1)&(v<=g['n'][1]-1);h[i]=MC(np.array(g['z']).reshape(g['n'][::-1]),[v[i],u[i]],order=1)
        return h
    for r,l in RD:
        s=np.arange(2,l.length-2,.5);at=lambda o:np.array([l.interpolate(v).coords[0] for v in s+o]);p=at(0);d=at(.5)-at(-.5);n=np.c_[-d[:,1],d[:,0]]/np.maximum(np.hypot(*d.T),1e-9)[:,None];h=hz(p)
        # .5 m apart: how much the slope changes over two metres, and the fall across the gravel
        for what,v,lim in(('step along',np.abs(h[4:]-2*h[2:-2]+h[:-4]),.06),('slope along',np.abs(np.diff(h))*2,.16),('fall across',np.abs(hz(p+n*r['w']/2)-hz(p-n*r['w']/2))/r['w'],.12)):
            v=np.where(np.abs(p[:len(v)]-[(x0+x1)/2,(y0+y1)/2]).max(1)<(x1-x0)/2-8,v,0)
            if v.max()>lim: bad.append((what+' a road',r['name'] or r['kind'],round(float(v.max()),3),p[v.argmax()].round(1).tolist()))
    T=L['trees'];road=unary_union([l.buffer(r['w']/2) for r,l in RD]+[Polygon(p).buffer(0) for p in(*COURTS,E['apron'])]);reach=np.array([(7.6,5.,2.4,5.2)[t[3]]*t[4]*(.9+.25*t[5]) for t in T]);o=shapely.distance(shapely.points([t[0] for t in T],[t[1] for t in T]),road)<reach
    if o.any(): bad.append(('plants over a road or court',int(o.sum()),[T[i][:2] for i in np.flatnonzero(o)[:4]]))
    return bad
