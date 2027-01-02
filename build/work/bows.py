"""The bowed rooms of the Main House as true arcs. The plans were traced as a few straight facets, and every bow window twice, askew.
Circles: least squares through the traced corners (3.26-3.7 m, misfit 1-10 cm); the scan has the Study 6.64 m across both ways, a true circle.
Windows: 1.45 wide in the scan (rooms_L2.json, Study and Dining Room), 1.38 on the floor above (exterior.md); 48-50 degrees apart, as traced."""
import math
import numpy as np
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
N=60
#          centre x,y, wall face radius, side (0 = full circle), centre and angles of the outside bow, window width
BOWS={2:{'MH-L2-u01':(1.27,11.63,3.30,0,(1.27,11.63),(130.1,180,227.1),1.45),'MH-L2009':(22.0,11.58,3.75,1,(22.4,11.57),(-49.5,0,49.5),1.45)},
      3:{'MH-L3015':(1.54,11.53,3.45,-1,(1.27,11.63),(130.1,180,227.1),1.38),'MH-L3004':(22.35,11.57,3.39,1,(22.4,11.57),(-49.5,0,49.5),1.38)}}
def disc(x,y,r,n=N): return Polygon([(x+r*math.cos(2*math.pi*(i+.5)/n),y+r*math.sin(2*math.pi*(i+.5)/n)) for i in range(n)])
def _op(o,new,out,A0,B0,A1,B1):
    """set opening o on two jamb lines A, B that run into the room; its body is what lies between them, up to the arc"""
    out=np.array(out,float);L=[]
    for p,s in((A0,A1),(B0,B1)):
        d=np.array(s,float)-p;d/=np.hypot(*d);h=LineString([p,np.array(p)+d*2.5]).intersection(new.exterior);L.append(np.array(min(getattr(h,'geoms',[h]),key=lambda q:q.distance(Point(p))).coords[0]))
    Q=[np.array(A0,float),np.array(B0,float),L[1],L[0]];d=-out*.5;u=(Q[1]-Q[0])/np.hypot(*(Q[1]-Q[0]));o=dict(o);o.pop('splay_of',None)
    o.update(quad=[q.tolist() for q in Q],c=(sum(Q)/4).tolist(),u=u.tolist(),w=float(np.hypot(*(Q[1]-Q[0]))),dep=float(np.hypot(*(Q[2]-Q[1]))),poly=Polygon([Q[0],Q[1],Q[2],Q[2]+d,Q[3]+d,Q[3]]).buffer(0).difference(new));o['cut']=o['poly'].union(Polygon([Q[0],Q[1],Q[1]+out*.4,Q[0]+out*.4]).buffer(0)) if o['kind']=='window' else o['poly']
    return o
def bow(i,wl,fo,ops,rooms):
    """-> walls, openings, rooms of Main House floor i, and {room: circle}"""
    C={}
    for code,(cx,cy,r,side,(ox,oy),ang,w) in BOWS.get(i,{}).items():
        k=next(k for k,q in enumerate(rooms) if Polygon(q['poly']).buffer(0).contains(Point(cx,cy)));P=Polygon(rooms[k]['poly']);D=disc(cx,cy,r);C[code]=(cx,cy,r)
        if side:                                              # a room with a bow at one end: straight walls up to where they meet the circle
            x=cx+side*(.9 if i==2 else -.3);pr=LineString([(x,cy-5),(x,cy+5)]).difference(wl.union(unary_union([Polygon(o['quad']).buffer(.02) for o in ops])));y0,y1=next(g.bounds[1::2] for g in getattr(pr,'geoms',[pr]) if g.distance(Point(x,cy))<.01)
            assert max(cy-y0,y1-cy)<r,(code,y0,y1)
            far=box(*sorted((cx,cx+side*9))[:1],y0,sorted((cx,cx+side*9))[1],y1);new=unary_union([D.intersection(far),P.buffer(.04,join_style=2).difference(far.buffer(.001)).intersection(box(-99,y0,99,y1))]).buffer(.002,join_style=2).buffer(-.002,join_style=2);cut=D.intersection(far)
        else: new=cut=D
        new=max(getattr(new,'geoms',[new]),key=lambda g:g.area)
        mid=math.radians(ang[1]);wedge=Polygon([(ox,oy)]+[(ox+9*math.cos(mid+t),oy+9*math.sin(mid+t)) for t in np.linspace(-1.3,1.3,9)])
        inb=lambda o:wedge.contains(Point(o['c'])) and math.dist(o['c'],(ox,oy))>r-.35 and o['kind'] in('window','cased','door','gap')
        old=[j for j,o in enumerate(ops) if inb(o)]
        wl=wl.union(fo.intersection(wedge).difference(disc(cx,cy,r-.05)).intersection(box(-99,cy-r-1.1,99,cy+r+1.1))) if side==0 else wl.union(fo.intersection(wedge).difference(new))      # solid wall between the inner and the outer curve; the windows are cut afresh
        wl=wl.union(wl.buffer(.03,join_style=2).buffer(-.03,join_style=2).intersection(wedge.buffer(1.5)).intersection(box(-99,cy-r-1.6,99,cy+r+1.6)))      # and no hairline slot where the bow meets the front
        for a in ang:
            t=math.radians(a);out=np.array([math.cos(t),math.sin(t)]);u=np.array([-out[1],out[0]]);h=LineString([(ox,oy),np.array([ox,oy])+out*7]).intersection(fo.exterior if fo.geom_type=='Polygon' else fo.boundary);p=np.array(max(getattr(h,'geoms',[h]),key=lambda q:q.distance(Point(ox,oy))).coords[0])-out*.05
            near=[j for j in old if math.dist(ops[j]['c'],p)<1.3];assert near,(code,a)
            j=next((j for j in near if ops[j]['kind']=='window' and 'splay_of' not in ops[j]),near[0])
            for n in near:                                    # the plan's second outline of the same window keeps its number, so that no other opening is renamed
                if n!=j: ops[n]=dict(ops[n],kind='skip')
            ops[j]=dict(_op(ops[j],new,out,p-u*w/2,p+u*w/2,p-u*(w/2+.08)-out*.9,p+u*(w/2+.08)-out*.9),kind='window',out=out.tolist())
            for n in near:
                if n!=j: ops[n].update(quad=ops[j]['quad'],c=ops[j]['c'])
        if code=='MH-L2-u01':
            wl=wl.union(disc(cx,cy,r+.12).difference(D).intersection(Polygon([(cx,cy),(cx+9,cy-3.3),(cx+9,cy+3.3)])))      # the lobby wall was left 5 cm thick
            for j,o in enumerate(ops):
                x,y=o['c']
                if o['kind']=='skip': continue
                yo=max(q[1] for q in o['quad'])
                if abs(x-1.28)<.3 and 14.8<y<15.9 and yo<15.3: ops[j]=dict(o,kind='skip')      # the frame, drawn a second time within the opening
                elif abs(x-1.28)<.3 and 14.8<y<15.9: wl=wl.union(box(.2,14.5,2.1,yo-.01));ops[j]=_op(o,new,(0,1),(.75,yo),(1.81,yo),(.75,14),(1.81,14))
                elif abs(x-4.5)<.2 and abs(y-11.55)<.3: ops[j]=_op(o,new,(1,0),(cx+r+.14,11.03),(cx+r+.14,12.07),(4,11.03),(4,12.07))
                elif o['kind']=='fire' and abs(x-1.4)<.3 and abs(y-8.08)<.4: b=Polygon(o['quad']).bounds;g=box(b[0],b[1],b[2],8.7).difference(D);ops[j]=dict(o,poly=g,cut=g)
        wl=wl.difference(cut)
        q=new.buffer(-.035,join_style=2);rooms[k]=dict(rooms[k],poly=[list(p) for p in q.exterior.coords[:-1]],holes=[],area=q.area)
    return wl,ops,rooms,C
if __name__=='__main__':                                     # after a build: every wall face of a bowed room lies on its circle, and the bow windows of a floor are one width
    import json,os
    M=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/model.json'))
    for i,T in BOWS.items():
        z=M['levels']['MainHouse'][str(i)][1]-.6 if i==2 else M['levels']['MainHouse'][str(i)][1]-.4
        W=unary_union([Polygon(e['ext'],e['holes']).buffer(0) for e in M['elements'] if e['kind']=='Walls' and e['wing']=='MainHouse' and e['z0']<=z<=e['z1']])
        for code,(cx,cy,r,side,o,ang,w) in T.items():
            A=[2*math.pi*k/360 for k in range(360) if side==0 or side*math.cos(2*math.pi*k/360)>.5];e=[]
            for t in A:
                h=LineString([(cx,cy),(cx+6*math.cos(t),cy+6*math.sin(t))]).intersection(W);e.append(abs(h.distance(Point(cx,cy))-r))
            print(code,'walls off the circle by at most',round(max(e)*1000),'mm');assert max(e)<.012,code
            ww=[math.dist(x['a'],x['b']) for x in M['windows'] if x['wing']=='MainHouse' and x['floor']==i and math.dist(((x['a'][0]+x['b'][0])/2,(x['a'][1]+x['b'][1])/2),o)<4.6 and abs((x['a'][0]+x['b'][0])/2-12)>12.4]
            assert len(ww)==3 and max(abs(q-w) for q in ww)<.02,(code,ww)
