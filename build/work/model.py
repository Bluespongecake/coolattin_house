"""Plans + levels -> model.json: named solids for every wing/floor/element. Units m, z=0 at Main House L1 floor."""
import json,math,os,numpy as np
from shapely.geometry import Polygon,box,Point,LineString,MultiPolygon
from shapely.ops import unary_union,snap
from shapely import affinity,make_valid
H=os.path.dirname(os.path.abspath(__file__))
PL={i:json.load(open(f'{H}/plan{i}.json')) for i in (1,2,3)}
off={1:0,2:737,3:0}
from geom import warp
ORG={1: [-98.35208976244503, 64.9985651121549], 2: [-80.3964657846251, 65.15809207216742], 3: [-10.845900773290277, 42.47959855485962]}     # pixel origins of the review images the hand-read positions below came from
def P(i,x,y): o=ORG[i];q=warp(i,o[0]+(x+off[i])/26,o[1]-y/26);return float(q[0]),float(q[1])
def PB(i,x0,y0,x1,y1): a=P(i,x0,y0);b=P(i,x1,y1);return box(min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1]))
def F1(px,py): return (275.5-px*72/110)/8.965,(py*72/110-106.9)/8.965      # from the 110-dpi sheet-1 raster
G_S=2.75                       # south forecourt level
LG=-.95                       # East Wing halls, kitchens, yard corridor and tunnel: one level in the scan, 4.45 below the principal floor; the north door threshold is -.93 in the photographs
YD=-.95                       # Middle Yard: cobbles, garage, stable and room floors, all one level. PROVISIONAL (owner to confirm). Everything that depends on it follows: floors, setts, stairs, sill and door
                              # heights inside, the inferred steps at MY-L1004 (none while YD==LG). The openings themselves are held by the photographs, whatever the floor does:
MYZ=dict(sill=.58,head=2.46,door=2.37)      # ground-floor sashes and door heads, scaled from the upper sashes (3.90-5.30) in five pictures, +-.12; door heads meet the stone band's underside
LM=1.2                        # half landing of the link stair and the passage from it over the kitchen passage
LV={'MainHouse':{1:(0,3.5),2:(3.5,8.5),3:(8.5,12.6)},'EastWing':{1:(LG,3.5),2:(3.5,8.5)},'WestWing':{1:(LG,3.5),2:(3.5,7.3),3:(7.3,10.7)},
    'MiddleYard':{1:(YD,3.3),2:(3.3,6.1)},'OuterYard':{1:(0,3.0),2:(3.0,5.3)}}
# South range of the outer yard, three roofs stepping at coped gables (flyover fly2_047 and fly2_067, tour stop "Stable yard"; solved +-.3 m): x from, x to, eaves, rise to the ridge
OYS=[(-98.5,-73.73,3.0,1.95),(-73.73,-56.2,4.8,2.1),(-56.2,-46.4,3.8,1.9)]
OYSE=3.2      # the eastern part's garden side is lower than its yard side: SW View (eaves 3.2, windows 1.5 to 2.65) against flyover fly2_047 (3.8, 1.65 to 3.4)
oy_eaves=lambda x,y:OYSE if x>-56.2 and y<38.2 else next(e for a,b,e,_ in OYS if x<b or b==-46.4) if y<44.5 else 3.0
SL=.3
sl=lambda w,i: .5 if (w,i)==('MainHouse',2) else SL      # ceiling-to-floor depth; scan: principal rooms 4.48-4.52 clear in 5.00
WIN={('MainHouse',1):(.85,2.48),('MainHouse',2):(.67,3.50),('MainHouse',3):(.75,3.00),('EastWing',1):(-.13-LG,2.65-LG),('EastWing',2):(.78,3.54),
 ('WestWing',1):(1.0-LG,2.7-LG),('WestWing',2):(.65,3.03),('WestWing',3):(.67,2.60),('MiddleYard',1):(MYZ['sill']-YD,MYZ['head']-YD),('MiddleYard',2):(.6,2.0),('OuterYard',1):(.95,2.2),('OuterYard',2):(.6,1.8)}
NEWOPS=[dict(kind='window',quad=[[a,39.78],[b,39.78],[b,38.66],[a,38.66]],w=b-a,u=[1.,0.],out=[0.,1.],c=[(a+b)/2,39.5],arc=0,z=(-.59,.88)) for a,b in ((12.64,13.58),(15.16,16.06))]   # East Wing stair hall, North Entrance photo
WWOPS=[dict(kind='window',quad=[[a,41.49],[b,41.49],[b,40.34],[a,40.34]],w=b-a,u=[1.,0.],out=[0.,1.],c=[(a+b)/2,41.0],arc=0,z=(.05,1.92)) for a,b in ((-3.50,-2.47),(-7.2,-5.95))]      # West Wing barred windows to the north court
def _sh(i,x,y,dx,dy):      # copies of drawn openings, moved to where the photographs show one that the plan leaves out
    q=[o for o in PL[i]['ops'] if o['kind'] in('window','extdoor') and abs(o['c'][0]-x)<.6 and abs(o['c'][1]-y)<.6];return [dict(o,quad=[[a+dx,b+dy] for a,b in o['quad']],c=[o['c'][0]+dx,o['c'][1]+dy]) for o in q]
MYOPS=lambda i:_sh(1,-35.18,37.89,-2.36,0) if i==1 else _sh(2,-16.66,55.04,0,6.96)+_sh(2,-46.1,47.45,0,12.15)+_sh(2,-32.84,31.2,4.84,0)
HEADS=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/door_heads_L2.json'))
DOOR={('MainHouse',2):2.55,('EastWing',2):2.6,('EastWing',1):2.5}
# joinery: three L3 hearth recesses the parser reads as part of the room (plan 3; snags_interior.md item 18)
for x0_,y0_,x1_,y1_ in ((5.60,3.92,6.18,5.42),(5.72,2.50,6.30,3.84),(7.97,18.26,8.73,19.81)):      # the recesses as they stand in WALL[3], lapped .04 into the wall: set beside them they left slots from room to room
    w_=y1_-y0_;r_=x0_>5.65                      # r_: room lies to the east of the recess
    PL[3]['ops'].append(dict(kind='fire',quad=[[x0_,y1_],[x0_,y0_],[x1_,y0_],[x1_,y1_]] if r_ else [[x1_,y0_],[x1_,y1_],[x0_,y1_],[x0_,y0_]],w=w_,dep=x1_-x0_,u=[0,1],out=[-1.0 if r_ else 1.0,0],span=[],arc=0,c=[(x0_+x1_)/2,(y0_+y1_)/2]))
# joinery: the 'cased' recess in the Study's south wall is its fireplace (L2_study_S_chimneypiece.jpg)
for o_ in PL[2]['ops']:
    if o_['kind']=='cased' and abs(o_['c'][0]-1.445)<.3 and abs(o_['c'][1]-8.08)<.3: o_['kind']='fire'
# joinery: real sash widths (SURVEY/exterior.md, measured on the south front; west front agrees on tex/ext_west_elevation.jpg). Bow windows of the principal floor: estimated from the ones above
for fl_,w_,wb_ in ((2,1.5,1.25),(3,1.38,1.38)):
    for o_ in PL[fl_]['ops']:
        x_,y_=o_['c']
        if o_['kind']!='window' or not(-3.2<x_<27.2 and -.6<y_<23.3): continue
        Q_=np.array(o_['quad'],float);n_=np.array(o_['out'],float)
        if np.hypot(*n_)<.5: continue
        n_/=np.hypot(*n_);t_=np.array([-n_[1],n_[0]]);a_=Q_@t_;d_=Q_@n_;out_=d_>np.median(d_);have_=np.ptp(a_[out_]);bow_=x_<-.6 or x_>24.4
        g_=(wb_ if bow_ else w_)+(.08 if np.ptp(d_)>.4 else 0)-have_
        if .02<g_<.6:                              # embrasures keep their room-side corners; the shallow sash box overlaps the embrasure by 1 cm so no sheet of wall is left between
            deep_=np.ptp(d_)>.4;Q_=Q_+np.outer(np.sign(a_-a_.mean())*g_/2*(out_ if deep_ else 1),t_)
            if not deep_: Q_=Q_+np.outer(np.where(out_,.005,-.01),n_)
            o_['quad']=Q_.tolist();o_['w']=o_['w']+g_
MHX=box(-3.2,-1.6,27.2,23.62);
REG={}
REG['MainHouse']=box(-4,-.05,28,23.64).difference(box(-10,22.9,-.02,24))
def reg(i):
    r={'MainHouse':REG['MainHouse'].difference(box(-9.62,22.7,-.02,23.64))}      # West Wing garden front: this strip and its top corner window are the wing's, not the house's (4K 001, SW View)
    r['WestWing']=unary_union([box(-9.62,22.7,0,48),box(0,23.64,4.12,48)]).difference(r['MainHouse'])
    if i==1 and LOWON: r['WestWing']=r['WestWing'].union(LOW)
    r['EastWing']=unary_union([box(4.12,23.64,28,28),box(11.2,23.64,28,50)])
    r['MiddleYard']=box(-46.45,30.4,-9.62,65).difference(box(xgW,62.6,xgE,65)).difference(LOW if i==1 and LOWON else Polygon())
    r['OuterYard']=unary_union([box(-98.5,36.9,-46.45,58),box(-98.5,58,-64.18,65)])
    return r
xgW,xgE=-38.9,-17.0
def polys(g): return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>.004]
def ring(p): return [[round(x,4),round(y,4)] for x,y in list(p.exterior.coords)[:-1]]
def hol(p): return [[[round(x,4),round(y,4)] for x,y in list(r.coords)[:-1]] for r in p.interiors]
EL=[]   # elements: prisms grouped by wing/floor/kind
def add(w,f,k,g,z0,z1,mat=None,name=None):
    if z1-z0<.005: return
    for p in polys(g if hasattr(g,'geom_type') else Polygon(g)):
        r_=Polygon(ring(p),hol(p))                                            # rounding to 0.1 mm can cross two edges that nearly touch
        for p in [p] if r_.is_valid else polys(make_valid(r_)): EL.append(dict(wing=w,floor=f,kind=k,ext=ring(p),holes=hol(p),z0=round(z0,4),z1=round(z1,4),mat=mat,name=name))
mk=lambda i,L:unary_union([Polygon(p['ext'],p['holes']).buffer(0) for p in L])
WALL={i:mk(i,PL[i]['walls']) for i in PL};WALL[2]=WALL[2].buffer(-.02,join_style=2).buffer(.02,join_style=2)   # joinery: plan.py shifts skewed openings but bends the wall, which leaves 5-25 mm sheets of wall across them; nothing under 4 cm is a real wall
FOOT={i:mk(i,PL[i]['foot']) for i in PL}
WALL[3]=WALL[3].union(box(-4.526,26.05,-3.80,27.96))      # WW-L3030, before the wing is set to the scan (+.17,+.10): the chimney breast fills the north half of the east wall (WWL3_room_E_wall.jpg); the plan reading kept only its north end
# exterior corrections from the photographs (detail_stone): stair-hall and West Wing north walls brought flush with the floors above; portico and north court are open air; stub at the yard junction removed
_ns=unary_union([box(11.27,39.40,16.35,39.78),box(-9.53,40.6,-2.40,41.49)]);_op=unary_union([box(17,42.66,23.4,46),box(-9.53,41.49,-2.40,46.4),box(8.4,39.79,12.7,41.6),box(-9.50,42.92,-8.6,48.2)])
for _d in(FOOT,WALL): _d[1]=_d[1].union(_ns).difference(_op);_d[2]=_d[2].difference(box(-9.50,42.92,-8.6,48.2)).difference(box(-29,30.2,-26.7,30.992));_d[3]=_d[3].difference(box(-9.7,22.0,-.03,22.99))
FOOT[1]=FOOT[1].difference(box(-98,54.75,-90,59.25))      # the outer yard's west gateway is open to the sky (fly2_047)
FOOT[3]=FOOT[3].union(box(14.4,17.3,17.7,23.45))      # back stair: the plan draws its well and window notch open, so it had no ceiling and its walls were taken for outside walls
_n=unary_union([PB(2,912,26,1104,43),PB(2,912,28,927,170)]).difference(unary_union([PB(2,948,20,986,50),PB(2,1037,20,1075,50),PB(2,905,60,930,104)]))
WALL[2]=WALL[2].union(_n)
for a_,b_,o_ in (((948,26),(986,43),(0,1)),((1037,26),(1075,43),(0,1)),((912,60),(927,104),(-1,0))):
    q_=PB(2,*a_,*b_);PL[2]['ops']=[o for o in PL[2]['ops'] if not q_.buffer(.1).contains(Point(o['c']))]
    PL[2]['ops'].append(dict(kind='window',quad=[list(c) for c in list(q_.exterior.coords)[:-1]],w=1.4,dep=.6,u=[abs(o_[1]),abs(o_[0])],out=list(o_),span=[],arc=0,c=list(q_.centroid.coords[0])))
FOOT[2]=FOOT[2].union(PB(2,912,26,1104,60)).union(Polygon(next(r for r in PL[2]['rooms'] if r['code']=='MY-L2001')['poly']).buffer(.35,join_style=2))      # the plan reading left this room outside the building: no floor, no ceiling, the room below open to the roof (snag S6)
for o in PL[2]['ops']:
    if abs(o['c'][0]+10.66)<.1 and abs(o['c'][1]-58.67)<.1: o['kind']='door'      # its door, from the corridor MY-L2002
# hand corrections from the scan (SURVEY/stairs_L1_L3.md)
_at=lambda i,x,y:[o for o in PL[i]['ops'] if abs(o['c'][0]-x)<.3 and abs(o['c'][1]-y)<.3]
for x_,y_ in ((13.0,35.9),(13.0,32.8),(13.0,29.4),(14.3,37.6)):        # step lines across EW-ST001 read as cased openings: the stair runs straight through, no lintels
    assert _at(2,x_,y_),(x_,y_);PL[2]['ops']=[o for o in PL[2]['ops'] if o not in _at(2,x_,y_)]
WALL[1]=WALL[1].difference(box(14.6,17.45,17.62,20.3))                 # block under the back stair's upper flight, drawn as solid
_o=_at(1,7.7,16.4);assert len(_o)==1;_q=box(6.90,15.97,8.42,17.03);WALL[1]=WALL[1].difference(_q.buffer(.01));_o[0].update(quad=[list(c) for c in list(_q.exterior.coords)[:-1]])
# the way through the house: what the scan shows and the plan reading missed
_drop=lambda i,x,y:PL[i].update(ops=[o for o in PL[i]['ops'] if o not in _at(i,x,y)])
def _op(i,kind,x0,y0,x1,y1,out,**k): PL[i]['ops'].append(dict(kind=kind,quad=[[x0,y0],[x1,y0],[x1,y1],[x0,y1]],w=(y1-y0 if out[0] else x1-x0),dep=x1-x0 if out[0] else y1-y0,u=[abs(out[1]),abs(out[0])],out=list(out),span=[],arc=k.pop('arc',0),c=[(x0+x1)/2,(y0+y1)/2],**k))
_f=_at(2,-11.49,41.44);assert len(_f)==1;_f[0].update(quad=[[-11.25,40.95],[-12.82,40.95],[-12.82,41.865],[-11.25,41.865]],w=1.57,c=[-12.03,41.40]);_op(2,'cased',-11.25,40.90,-10.27,41.90,(0,1.),head=2.5)      # corridor end beside the chimney, read as one wide fireplace; it opens at full height (owner, 2027-01-02)
for o in PL[2]['ops']:      # owner, 2027-01-02, "why all the boxes?": the hatching of the yard range's chimneys was read as hearths, up to 2.7 m wide and 1.05 high. Solid
    if o['c'][0]<-9.6 and (o['kind']=='fire' or o in _at(2,-26.8,33.6)): o['kind']='blind'
_op(2,'door',-21.52,36.72,-21.10,37.62,(1.,0),arc=1)                                    # INFERRED: the plan draws a blank wall between two halves of one corridor; the owner says every room is reached indoors
_o=_at(1,4.05,24.33);assert len(_o)==1;_o[0].update(kind='cased',head=LM-.18-LG,top=LM)          # two openings one above the other: kitchen passage below, half landing above
_at(1,1.91,25.18)[0]['head']=1.95
_op(1,'window',.17,20.0,.57,21.8,(-1.,0))                                               # splay missing from the plan reading (its neighbour at y 17.4 has one): the window was walled up inside
_drop(1,-9.59,25.21);_at(1,-12.05,24.41)[0].update(kind='cased',head=2.05)              # the tunnel to the laundry house starts here
# The tunnel (drawn on the plan without a number): east leg from the yard corridor, then north to the laundry house. One level with both ends.
_tr=next(r for r in PL[1]['rooms'] if not r['code'] and Polygon(r['poly']).bounds[0]<-48 and Polygon(r['poly']).bounds[2]>-13 and Polygon(r['poly']).bounds[1]>20);PL[1]['rooms'].remove(_tr)
TUN=dict(x0=-48.601,x1=-46.63,xe=-12.265,y0=23.595,y1=25.206,yn=37.2,z=LG,spring=LG+1.5,rise=.81,slits=sorted(o['c'][0] for o in PL[1]['ops'] if o['kind']=='gap' and abs(o['c'][1]-25.7)<.2 and -46<o['c'][0]<-14))      # height read off the 2026 photograph, +-.1
assert len(TUN['slits'])==7
_tp=box(TUN['x0'],TUN['y0'],TUN['xe'],TUN['y1']).union(box(TUN['x0'],TUN['y0'],TUN['x1'],TUN['yn']))
# laundry house, end room: at the tunnel's level, six risers below the rest of the range (drawn on the plan at x -56.2..-58)
_lr=next(r for r in PL[1]['rooms'] if r['code']=='OY-L1001');_lp=Polygon(_lr['poly'],_lr['holes']);LOWL=box(-56.2,37.7,-46.4,43.2)
_q=[max(polys(g),key=lambda p:p.area) for g in (_lp.intersection(LOWL),_lp.difference(LOWL))]
_lr.update(poly=[list(c) for c in _q[0].exterior.coords],holes=[[list(c) for c in r.coords] for r in _q[0].interiors],z0=LG);PL[1]['rooms'].append(dict(_lr,code='',poly=[list(c) for c in _q[1].exterior.coords],holes=[],z0=0))
_o=_at(1,-47.325,37.49);assert len(_o)==1;_o[0]['kind']='door'                          # opens from the tunnel, not from the garden
_op(2,'fire',19.20,33.87,20.74,34.47,(0,-1.));_op(1,'fire',19.19,31.88,21.11,32.18,(0,-1.))      # East Wing hearths the plan reading took for part of the room: Lady Fitzwilliam's Room, Main Hall
for q_ in ([[18.40,40.77],[19.08,41.47],[18.64,42.09],[18.03,41.49]],[[21.20,41.47],[21.83,40.70],[22.19,41.48],[21.55,42.08]]):      # splays of the bay's side windows: they stood open from floor to ceiling
    n_=np.array(q_[2])+q_[3]-q_[0]-q_[1];n_/=np.hypot(*n_);t_=np.array([-n_[1],n_[0]])*.03;t_=t_ if t_@(np.array(q_[1])-q_[0])>0 else -t_;q_=[(np.array(p)+s*t_+o*n_).tolist() for p,s,o in zip(q_,(-1,1,1,-1),(0,0,.03,.03))];PL[2]['ops'].append(dict(kind='window',quad=q_,w=.95,dep=.8,u=[float(-n_[1]),float(n_[0])],out=n_.tolist(),span=[],arc=0,c=np.mean(q_,0).tolist()))
_at(1,20.19,40.23)[0]['head']=3.42;_at(1,17.05,37.36)[0]['seg']=(3.15,.40)                # EWL1001_E.jpg, web_int_eastwing_vaulted_hall_steps.jpg: glazed doors under an overlight; segmental arch to the stair
for x_,y_,o_ in((13.42,3.57,[-1.,0.]),(20.97,7.76,[0.,1.]),(1.59,15.25,[0.,1.])): _at(3,x_,y_)[0]['out']=o_                # family floor hearths: the side away from the room, which the plan reading left open
_o=_at(1,-2.0,41.5);assert len(_o)==1;_op(1,'blind',-2.39,40.90,-1.62,41.52,(-1.,0));_o[0].update(kind='extdoor',quad=[[-2.39,41.56],[-1.70,41.56],[-1.70,42.56],[-2.39,42.56]],w=1.,c=[-2.045,42.06],u=[0.,1.],out=[-1.,0.],head=2.1)      # owner, 2027-01-02: a door to the small court (Inner Yard 1.jpeg, far right). Half of it stood behind the north wall, which the photographs bring forward to y 41.49: moved clear of it
for x_ in(19.0,21.34): _at(1,x_,41.08)[0]['kind']='cased'                                  # East Wing porch: open recesses on the scan (plan2_EWL1.png), not doors on to a blank wall
for x_,y_ in ((-10.02,29.62),(-10.02,25.80),(-9.13,29.73),(-9.13,25.90),(-12.41,27.02),(-12.41,29.75)):
    for o_ in _at(1,x_,y_): o_.update(z=(LG+.9,LG+2.5),kind='window' if x_<-12 else 'intwindow')     # shuttered windows, not doors: they have sills in the scan
_yc=next(r for r in PL[1]['rooms'] if not r['code'] and abs(Polygon(r['poly']).bounds[3]-36.72)<.1 and Polygon(r['poly']).bounds[0]>-12.4);_yc['code']='MY-L1-u10'      # yard corridor: its south end is a low lean-to, hidden behind the hedge in SW View
_op(1,'cased',17.62,19.61,18.1,20.31,(1.,0))                                              # Butler's Pantry: a room of its own on the scan (plan2_L1_east.png); its middle doorway was an unframed gap, so the stair hall ran on into it
_bp=box(18.1,15.65,22.84,22.28);_hr=next(r for r in PL[1]['rooms'] if r['code']=='MH-L1007');PL[1]['rooms'].append(dict(_hr,code='MH-L1-NE',poly=[list(c) for c in _bp.exterior.coords]));_hg=Polygon(_hr['poly']).difference(_bp.buffer(.02,join_style=2));_hr['poly']=[list(c) for c in max(getattr(_hg,'geoms',[_hg]),key=lambda g:g.area).exterior.coords]
YC=box(-12.7,22.7,-9.62,30.4);YT=1.6;_n=Polygon(_yc['poly']).difference(YC);_yg=Polygon(_yc['poly'])
_kp=next(r for r in PL[1]['rooms'] if not r['code'] and abs(Polygon(r['poly']).bounds[0]+8.94)<.1);_kg=Polygon(_kp['poly']);PL[1]['rooms'].remove(_kp)
PL[1]['rooms'].append(dict(_yc,code='MY-L1-u11',poly=[list(c) for c in _n.exterior.coords]));_yc.update(poly=[list(c) for c in _yg.intersection(YC).exterior.coords],ceil=YT)
MZ=_kg.intersection(box(-3.65,23,4,25));_s=lambda g:[list(c) for c in g.exterior.coords]
PL[1]['rooms']+=[dict(_kp,code='WW-L1-u01',poly=_s(MZ),ceil=LM-.18),dict(_kp,code='WW-L1-u02',poly=_s(_kg.difference(box(-3.65,23,4,25)))),dict(_kp,code='WW-L1-u03',poly=_s(_kg.intersection(box(-3.5,23,4,25))),z0=LM)]
# owner, 2027-01-02: "get rid of the second set of doors (the weirdly wide ones)". The depth of a hall between its outer door and the next wall, read as a pair as wide as the hall; the sisters of MY-ST002 too
_o=_at(1,-11.0,45.5)[0];_b=Polygon(_o['quad']).bounds;_o['quad']=[[_b[0],_b[1]],[_b[2],_b[1]],[_b[2],_b[3]],[_b[0],_b[3]]]      # drawn askew
for i_,x_,y_ in((1,-39.84,47.28),(1,-27.9,37.0),(1,-11.0,44.8),(2,-42.73,46.30)):
    o_=next(o for o in _at(i_,x_,y_) if o['kind']=='door' and abs(o['c'][1]-y_)<.1);PL[i_]['ops'].remove(o_);q_=Polygon(o_['quad']).buffer(.03,join_style=2);r_=min(PL[i_]['rooms'],key=lambda r:Polygon(r['poly']).distance(q_.centroid))      # the hall runs on over it
    r_.update(poly=_s(max(polys(unary_union([Polygon(r_['poly']).buffer(.05,join_style=2),q_]).buffer(-.02,join_style=2)),key=lambda p:p.area)),holes=[])
# the well of MY-ST002 is part of its stair, not a room; its place in the list goes to the lobby beside it, so that the others keep their numbers
_w,_l=(next(r for r in PL[2]['rooms'] if Polygon(r['poly']).contains(Point(p))) for p in((-44.2,47.3),(-42.7,47.2)));_w.update(_l);PL[2]['rooms'].remove(_l)
# MY-L2010 lies half in the yard range (floor 3.30) and half in the West Wing (3.50): two rooms, each set out with its own walls
_l=next(r for r in PL[2]['rooms'] if r['code']=='MY-L2010');_g=Polygon(_l['poly']);PL[2]['rooms'].append(dict(_l,code='WW-L2-u03',printed='',poly=_s(max(polys(_g.intersection(box(-9.62,30,0,40))),key=lambda p:p.area))));_l['poly']=_s(max(polys(_g.intersection(box(-20,30,-9.62,40))),key=lambda p:p.area))
# owner, 2027-01-02: MH-L2015 and MH-L2016 were made into bathrooms; cleared out, one open space. Taken out: the two pairs of cubicles, the wall between the two bathrooms (y 20.2-20.6), the cubicle fronts and the
# cupboard round the corridor door. All light partitions: none of them has a wall over it on the top floor (MH-L3018 runs across) or under it. Its doors stay: Billiards Room, corridor, north lobby
_r=next(r for r in PL[2]['rooms'] if r['code']=='MH-L2016');OPEN=unary_union([Polygon(_r['poly']).buffer(.02,join_style=2),box(8.735,15.755,11.39,18.40),box(9.0,18.2,11.39,22.0)])
WALL[2]=WALL[2].difference(OPEN).union(box(11.39,15.7,11.45,17.60)).difference(unary_union([Polygon(o['quad']) for o in PL[2]['ops'] if abs(o['c'][0]-11.6)<.1 and abs(o['c'][1]-16.6)<.1]));PL[2]['ops']=[o for o in PL[2]['ops'] if not OPEN.contains(Point(o['c']))]
PL[2]['rooms']=[r for r in PL[2]['rooms'] if r['code'] in('MH-L2015','MH-L2016') or not OPEN.contains(Polygon(r['poly']).representative_point())];PL[2]['rooms'].remove(_r);next(r for r in PL[2]['rooms'] if r['code']=='MH-L2015').update(poly=_s(OPEN.buffer(-.02,join_style=2)),holes=[],printed='')
for _i,_y in((1,23.60),(2,23.95),(3,23.62)): FOOT[_i]=FOOT[_i].union(box(-9.50,23.10,-8.28,25.35));WALL[_i]=WALL[_i].union(box(-9.0,23.12,-8.25,_y))      # a drawing line had cut a slot through the West Wing's south wall by its corner, on every floor: open to the sky inside
_at(3,16.44,14.26)[0]['kind']='blind'                                    # closet MH-L3001B: a 1.4 m door drawn against the bathroom's solid wall
for x_ in(10.07,13.16,16.52): _at(3,x_,23.476)[0]['z']=(9.95,11.50)       # north windows of the top floor: short ones, 1.5 m (ext_court_between_wings_link_north_wall_4k.jpg, scaled by the 2.76 m windows under them; rooms_L3.json: "high window")
_at(3,15.06,10.69)[0].update(z=(10.80,11.48),arch=True)                  # L3-u03_passage_E.jpg: a half-round fanlight high in the wall, not a sash
for o_ in _at(1,20.093,41.94): o_['kind']='gap'      # owner, 2027-01-02: two pairs of doors at the entrance, the white outer one and the glazed inner one; the plan's pair between them goes, its opening stays
next(o for o in _at(1,22.715,32.873) if o['kind']=='door')['kind']='cased'      # EWL1001_E.jpg: the splay of the narrow east window, not a door in front of it
PL[2]['ops'].remove(next(o for o in _at(2,14.134,21.855) if o['w']>1.5))        # corridor to back stair: one .95 m door on the scan (rooms_L2.json); this was its surround, read as a second, wider pair
_low=box(-12.62,22.9,-8.9,31.05);FOOT[1]=FOOT[1].union(unary_union([WALL[1],_yg,_kg]+[Polygon(o['quad']).buffer(.01) for o in PL[1]['ops'] if _low.contains(Point(o['c']))]).intersection(_low).buffer(.05,join_style=2).buffer(-.05,join_style=2))
FOOT[1]=FOOT[1].union(FOOT[1].intersection(box(-9.7,22.9,-7.5,25.6)).buffer(.4,join_style=2).buffer(-.4,join_style=2))      # a .6 x 2.1 m slot left beside it, which the floors above copied
LOW=unary_union([box(-12.62,22.9,-9.62,31),box(-12.28,30.9,-9.62,36.95)]+[Polygon(r['poly']).buffer(.15,join_style=2) for r in PL[1]['rooms'] if r['code'] in('MY-L1007','MY-L1008')]);LOWON=[]        # yard rooms that open only off this corridor: at its level, so they go with the West Wing
_gate=box(P(2,582,0)[0],62.5,P(2,671,0)[0],66)
for o in PL[1]['ops']:      # laundry house: openings rise with the walls (heights read off fly2_067_outeryard against the solved eaves)
    x_,y_=o['c']
    if not(-73<x_<-46.4 and 37<y_<44): continue
    if o['w']>2: o['head']=3.4                              # the big cart opening
    elif o['kind']=='window': o['z']=(2.5,4.3) if x_<-56.2 else (1.65,3.4) if y_>40.4 else (1.5,2.65)
# ---- stairs (plan-image px) ------------------------------------------------
ST=[];HOLES={}
def flight(w,f,a,b,width,z0,z1,n,name,kind='stone'):   # a->b centreline of first..last nosing
    ST.append(dict(wing=w,floor=f,a=list(a),b=list(b),width=width,z0=z0,z1=z1,n=n,name=name,style=kind))
def hole(w,f,g): HOLES[(w,f)]=unary_union([HOLES.get((w,f),Polygon()),g])
def landing(w,f,g,z,name): add(w,f,'Stairs',g,z-.18,z,'stone',name)
# main stair
r=5/32;z=3.5
a=P(2,1655,1459);b=P(2,1585,1459);w1=43/26
flight('MainHouse',2,a,b,w1,z,z+10*r,10,'MH-ST02 flight 1')
c0=P(3,446,837);c1=P(3,494,752);c2=P(3,562,710)
landing('MainHouse',2,box(c0[0],P(2,0,1480)[1],b[0],c0[1]).union(box(c0[0],b[1]-w1/2,b[0],b[1]+w1/2)),z+10*r,'MH-ST02 landing SW')
flight('MainHouse',2,((c0[0]+c1[0])/2,c0[1]),((c0[0]+c1[0])/2,c1[1]),c1[0]-c0[0],z+10*r,z+21*r,11,'MH-ST02 flight 2')
landing('MainHouse',2,box(c0[0],c1[1],c1[0]+.15,c2[1]),z+21*r,'MH-ST02 landing NW')
flight('MainHouse',2,(c1[0]+.15,(c1[1]+c2[1])/2),(c2[0],(c1[1]+c2[1])/2),c2[1]-c1[1],z+21*r,8.5,11,'MH-ST02 flight 3')
hole('MainHouse',3,PB(3,446,710,562,837).union(PB(3,494,750,592,837)))
# secondary stairs: positions and riser counts from the scan (SURVEY/stairs_L1_L3.md section 5), model frame, metres
def run(w,f,name,z,rise,parts):      # parts: ('f',a,b,width,n) flight foot->head nosing, n risers | ('l',x0,y0,x1,y1) landing at the height reached
    for k,p in enumerate(parts):
        if p[0]=='f': h=p[4]*(p[5] if len(p)>5 else rise);flight(w,f,p[1],p[2],p[3],z,z+h,p[4],f'{name} {k+1}');z+=h
        else: landing(w,f,box(*p[1:]),z,f'{name} landing {k+1}')
    return z
# MH-ST03, round an open well: L1-L2 19 risers, L2-L3 28
_z=run('MainHouse',1,'MH-ST03 L1-L2',0,3.5/19,[('f',(14.75,18.0),(16.3,18.0),1.05,8),('l',16.3,17.45,17.46,18.55),('f',(16.98,18.55),(16.98,21.5),.95,10),('l',16.5,21.5,17.46,22.45),('f',(16.5,21.98),(16.48,21.98),.94,1)]);assert abs(_z-3.5)<1e-6
_z=run('MainHouse',2,'MH-ST03 L2-L3',3.5,5/28,[('f',(16.2,17.93),(16.5,17.93),.95,2),('l',16.5,17.45,17.46,18.45),('f',(16.98,18.45),(16.98,21.5),.95,11),('l',16.5,21.5,17.46,22.45),('f',(16.5,21.98),(15.5,21.98),.94,4),('l',14.6,21.5,15.5,22.45),('f',(15.05,21.5),(15.05,18.6),.9,11)]);assert abs(_z-8.5)<1e-6
hole('MainHouse',2,unary_union([box(15.55,18.4,17.46,21.5),box(16.2,17.45,17.46,18.41),box(16.5,21.49,17.46,22.45)]));hole('MainHouse',3,box(14.6,18.6,17.46,22.45))
# EW-ST001: 9 + 11 + 11, flights 2 and 3 in one straight line south
_z=run('EastWing',1,'EW-ST001',LG,(3.5-LG)/31,[('f',(17.3,37.85),(14.15,37.85),2.65,9),('l',12.1,36.45,14.15,39.17),('f',(13.07,36.45),(13.07,32.65),1.94,11),('l',12.1,30.0,14.04,32.65),('f',(13.07,30.0),(13.07,26.15),1.94,11)]);assert abs(_z-3.5)<1e-6
hole('EastWing',2,unary_union([box(12.1,26.15,14.04,36.46),box(12.1,36.45,17.3,39.17)]))
Y=lambda v:P(2,0,v)[1]
# link well, one stack: East Wing L1 hall up to L2 (13 + 14), then MH-ST004 L2 up to West Wing L3
_z=run('EastWing',1,'EW-L1003 hall stair',LG,.17,[('f',(9.95,25.3),(6.85,25.3),.8,13,(LM-LG)/13),('l',4.3,23.95,6.85,25.75),('f',(4.95,24.4),(8.35,24.4),.82,14,(3.5-LM)/14)]);assert abs(_z-3.5)<1e-6
hole('EastWing',2,box(4.95,23.9,8.36,25.0))
_z=run('EastWing',2,'MH-ST004',3.5,.175,[('f',(4.95,24.4),(8.4,24.4),.82,14),('l',8.4,23.95,11.15,25.95),('l',4.9,25.0,8.4,25.95),('l',3.75,23.95,4.9,25.95)])
_z=run('WestWing',3,'MH-ST004 top flight',_z,(7.3-_z)/7,[('f',(3.75,24.43),(2.0,24.43),1.40,7)]);hole('WestWing',3,box(2.0,23.72,4.2,25.14))      # wall to wall (Link_L2L3_flight2_W_near.jpg)
# MH/EW 0.7 m change of level at L1
sB=PB(1,3275*.62+840,1093,3275*.62+890,1113) if False else None
i1w=int(3275*.62)
q0=P(1,i1w+865,1090);q1=P(1,i1w+865,1114);flight('EastWing',1,(q0[0],q0[1]+.55),(q0[0],q0[1]-.35),1.9,LG,0,5,'EW-L1003 steps')
# yard house stair, floor plan 2: one flight north along the west wall of the middle compartment, quarter landing, three risers east. ponytail: risers .2, treads .22, to fit the room; the plan draws only the upper part
flight('OuterYard',1,(-73.93,59.95),(-73.93,62.37),.80,0,2.4,12,'OY-ST01 lower');landing('OuterYard',1,box(-74.33,62.37,-73.53,63.2),2.4,'OY-ST01 landing');flight('OuterYard',1,(-73.53,62.78),(-73.09,62.78),.82,2.4,3.0,3,'OY-ST01 upper')
hole('OuterYard',2,unary_union([box(-74.34,60.85,-73.53,63.22),box(-73.54,62.37,-73.09,63.22)]))
if YD-LG>.05: flight('MiddleYard',1,(-11.02,36.97),(-11.02,38.37),1.56,LG,YD,math.ceil((YD-LG)/.19),'MY-L1004 steps');hole('MiddleYard',1,box(-11.87,36.9,-10.18,38.37))      # INFERRED: beyond the boarded door at the end of the scan
flight('OuterYard',1,(-56.23,38.55),(-58.03,38.55),1.40,LG,0,6,'OY-L1001 steps')
# ---- walls, openings, slabs per wing/floor ----------------------------------
WINS=[];DOORS=[];ROOMS=[]
# East Wing L1 rooms run south of the wing line: keep the higher Main House slab out of them
EWR=unary_union([Polygon(r['poly']).buffer(.02) for r in PL[1]['rooms'] if r['code'].startswith('EW-L1') or (Polygon(r['poly']).centroid.y>23.7 and Polygon(r['poly']).centroid.x>4.12)]).intersection(box(4.12,22.5,28,23.7))
def slices(o,z0,z1,spring,rise,n=40):  # solid above an arched head, as thin prisms across the opening, closer together where the arch is steep
    a0,a1,b0,b1=o['A0'],o['A1'],o['B0'],o['B1']
    for k in range(n):
        t0,t1=[(1-math.cos(math.pi*j/n))/2 for j in(k,k+1)];tm=(t0+t1)/2;zz=spring+rise*math.sqrt(max(0,1-(2*tm-1)**2))
        q=Polygon([a0+(b0-a0)*t0,a0+(b0-a0)*t1,a1+(b1-a1)*t1,a1+(b1-a1)*t0]).buffer(0)
        yield q,zz,z1
def ends(o):
    u=np.array(o['u']);v=np.array([-u[1],u[0]]);c=np.array(o['c']);out=np.array(o['out']) if any(o['out']) else v
    Q=np.array(o['quad']);t=(Q-c)@u;s=(Q-c)@out
    # jamb A = smaller t; outer = larger s
    A=Q[np.argsort(t)[:2]];B=Q[np.argsort(t)[-2:]]
    f=lambda J:sorted(J,key=lambda p:-((p-c)@out))
    A=f(A);B=f(B);return dict(A0=A[0],A1=A[1],B0=B[0],B1=B[1],outv=out)
def straight(g,edge,m=.04):      # a jog under 4 cm in the middle of a wall is a slip of the drawing: it showed as a line from floor to cornice (owner, 2027-01-02). The shorter length is moved into line with the longer; never at edge, the house's outline and the wing seams
    def one(R):
        P=[np.array(p) for p in R.coords[:-1]];k=0
        while k<len(P) and len(P)>4:
            p,a,b,n=(P[(k+j)%len(P)] for j in range(4));d1,d2=a-p,n-b;l1,l2=np.hypot(*d1),np.hypot(*d2);k+=1
            if not 1e-4<np.hypot(*(b-a))<m or min(l1,l2)<.01 or d1@d2<.99*l1*l2 or edge.distance(Point(a))<.08: continue
            u=(d1/l1 if l1>l2 else d2/l2);w=(b-a)-u*((b-a)@u);i=(k-1)%len(P);far=(i if l1<l2 else (i+3)%len(P))
            if edge.distance(Point(P[far]))<.08: continue
            P[far]=P[far]+(w if l1<l2 else -w);P=[q for j,q in enumerate(P) if j not in((i+1)%len(P),(i+2)%len(P))];k=max(0,k-4)
        return P
    o=[]
    for q in getattr(g,'geoms',[g]):
        if q.geom_type!='Polygon' or q.is_empty: continue
        t=Polygon(one(q.exterior),[one(h) for h in q.interiors]);o.append(t if t.is_valid and abs(t.area-q.area)<.05*q.area else q)
    return unary_union(o)
assert abs(straight(Polygon([(0,0),(2,0),(2,.03),(3,.03),(3,1),(0,1)]),Point(9,9)).area-3)<1e-6
def flush(q,e,wl,splay=False,lim=.3):      # the wall over and under an opening is as thick as the wall beside it: the drawn outline often stops short of the face or runs past it, which left slots, and boxes standing proud (owner, 2027-01-02)
    J=[]
    for a,b in(('A','B'),('B','A')):
        p0,p1=e[a+'0'],e[a+'1'];L=np.hypot(*(p1-p0))
        if L<.05: return q
        d=(p1-p0)/L;s=p0-e[b+'0'];s=s/(np.hypot(*s)+1e-9)*.02;g=LineString([p0+s-d*.6,p1+s+d*.6]).intersection(wl)
        t=[sorted(((np.array(c)-p0-s)@d) for c in l.coords) for l in getattr(g,'geoms',[g]) if l.geom_type=='LineString' and l.length>.015];t=[x for x in t if x[0]<L-.02 and x[-1]>.02]
        J.append((p0,d,L,min(x[0] for x in t) if t else None,max(x[-1] for x in t) if t else None))
    o=[[0. if splay and not z else None if t is None or abs(t-z)>lim else t-z for t,z in((j[3],0),(j[4],j[2]))] for j in J]       # how far each face is off, at each jamb; None: a corner or another opening there; a splay starts at its frame
    r=[[o[k][f] if o[k][f] is not None else o[1-k][f] if o[1-k][f] is not None else 0. for f in(0,1)] for k in(0,1)]
    g=Polygon([J[0][0]+J[0][1]*r[0][0],J[1][0]+J[1][1]*r[1][0],J[1][0]+J[1][1]*(J[1][2]+r[1][1]),J[0][0]+J[0][1]*(J[0][2]+r[0][1])])
    return g if g.is_valid and g.area>.3*q.area else q
from align_floors import REF_FLOOR, FLOOR_ORDER, align_wing_floors, transform_ops_and_rooms, snap_exterior_openings, cut_quad, dedupe_refs, mark_splays, apply_stair_xforms, apply_similarity
_XFORMS = align_wing_floors(FOOT, WALL, PL, reg, LV)
LOWON.append(1)
apply_stair_xforms(ST, HOLES, EL, _XFORMS, ring, hol)
# the three yard stairs, in the shifted frame: risers as counted on the two plans (26, 24, 24). The two end ones wind round a walled well, long flight along the hall's south side, short one along its north side
_r1=min((3.3-YD)/24,(1.2-YD)/9.9);_r2=(3.3-YD-16*_r1)/8      # the long flights pass under the upper floor's edge at their tenth step: with the yard at 0 they must rise more gently than the short ones to keep headroom
for nm_,h_,p_ in (('MY-ST001',(box(-28.80,31.40,-27.10,35.06),),[('f',(-27.39,35.06),(-27.39,32.40),.63,13),('l',-28.74,31.40,-27.07,32.40),('f',(-28.45,32.40),(-28.45,35.06),.60,13)]),      # up from the yard door southwards; its half landing serves the garden door
                 ('MY-ST002',(box(-45.86,45.78,-43.50,48.68),box(-43.51,45.78,-43.32,48.0)),[('f',(-41.42,46.16),(-44.95,46.16),.70,16,_r1),('l',-45.82,45.80,-44.95,48.70),('f',(-44.95,48.33),(-43.50,48.33),.64,8,_r2)]),
                 ('MY-ST01',(box(-12.60,45.55,-10.20,48.50),box(-12.72,45.55,-12.59,47.8)),[('f',(-14.96,45.99),(-11.10,45.99),.72,16,_r1),('l',-11.10,45.62,-10.21,48.50),('f',(-11.10,48.17),(-12.60,48.17),.64,8,_r2)])):
    _z=run('MiddleYard',1,nm_,YD,(3.3-YD)/sum(q[4] for q in p_ if q[0]=='f'),p_);assert abs(_z-3.3)<1e-6;hole('MiddleYard',2,unary_union(h_))
_REF_OPS = {};BOWC={};OPQ={}      # OPQ: ways through the walls as they are cut
for w in LV:
    for i in FLOOR_ORDER[w]:
        if i not in LV[w]: continue
        rg=reg(i)[w]
        z0,z1=LV[w][i];zt=z1-sl(w,i)
        fo=FOOT[i].intersection(rg)
        if fo.area<3: continue
        wl=WALL[i].intersection(rg).intersection(fo.buffer(.03))
        _raw_ops, _raw_rooms = transform_ops_and_rooms(PL[i]['ops']+(MYOPS(i) if w=='MiddleYard' else NEWOPS if w=='EastWing' and i==1 else WWOPS if w=='WestWing' and i==1 else []), PL[i]['rooms'], _XFORMS[(w, i)])
        ops=[]
        for o in _raw_ops:
            if i==1 and ((17<o['c'][0]<23.4 and o['c'][1]>42.8) or (w=='WestWing' and -9.6<o['c'][0]<-2.3 and 40.3<o['c'][1]<46.4 and 'z' not in o)): continue
            if w=='WestWing' and i==3 and o['c'][1]<22.95: continue      # drawn projecting frame; the splay behind it is the opening
            if w=='EastWing' and i==1 and o['kind']=='door' and 40.0<o['c'][1]<42.0 and (abs(o['c'][0]-18.65)<.4 or abs(o['c'][0]-21.73)<.4): continue   # EW-3: drop blocked vestibule flank doors into solid portico wall
            if w=='WestWing' and i==3 and o['kind']=='intwindow' and abs(o['c'][0]-2.69)<.4 and abs(o['c'][1]-35.88)<.4: continue  # WW-2: drop intwindow-30 overlapping door-16 at (2.69, 35.88)
            if w=='WestWing' and i==1 and o['kind']=='intwindow' and ((abs(o['c'][0]+2.08)<.4 and abs(o['c'][1]-43.90)<.4)): o=dict(o,kind='window',z=(.02,2.3),out=[-1.,0.])  # a sash like its two neighbours (Inner Yard 1.jpeg): left out, it was a hole in the wall
            if w=='WestWing' and i==2 and o['kind'] in ('window','intwindow') and abs(o['c'][0]+9.53)<.4 and 43.0<o['c'][1]<48.0: continue  # WW-3: drop L2 windows blocked by Middle Yard east wall
            if w=='MiddleYard' and i==2 and o['kind']=='door' and 34.3<o['c'][1]<36.3 and -31.9<o['c'][0]<-29.1 and o['w']>1: continue      # the insides of two closets, read as four more doors against their solid walls
            if w=='MiddleYard' and i==1 and o['kind']=='extdoor' and o['c'][1]<32: o=dict(o,base=(YD+3.3)/2,head=(YD+3.3)/2+2.06-z0)          # garden door, on the stair's half landing
            if w=='MiddleYard' and i==2 and o['kind']=='door' and abs(o['c'][0]+27.85)<.3 and o['c'][1]<32: continue      # a window, not a door (SW View)
            if w=='MiddleYard' and i==1 and o['kind']=='door' and abs(o['c'][0]+45.4)<.3 and abs(o['c'][1]-46.27)<.3: continue      # the recess under MY-ST002's landing, read as a door in a wall .94 thick; it leads nowhere
            if not rg.contains(Point(o['c'])) or not fo.buffer(.3).contains(Point(o['c'])): continue
            ops.append(dict(o,kind='blind') if w=='MiddleYard' and i==2 and 37<o['c'][1]<39 and min(abs(o['c'][0]+23.1),abs(o['c'][0]+32.8))<.5 else o)
        ops = [dict(o, kind='window') if (o['kind']=='gap' and o['w']<1.9 and i>1) else o for o in ops]
        ops = mark_splays(ops)
        if i != REF_FLOOR[w]:
            _old_ext = [Polygon([e_[c]+(e_[c]-e_[d])/np.hypot(*(e_[c]-e_[d]))*.02 for c,d in(('A0','B0'),('B0','A0'),('B1','A1'),('A1','B1'))]).buffer(0) for o in ops if o['kind'] in ('window', 'extdoor') for e_ in [ends(o)]]      # wider by 2 cm along the wall only: across it, that left ears on the face
            if _old_ext:
                wl = wl.union(unary_union(_old_ext).intersection(fo)).buffer(0)
            _refs = (_REF_OPS.get((w, 2), []) + _REF_OPS.get((w, 1), [])) if (w == 'WestWing' and i == 3) else _REF_OPS.get((w, REF_FLOOR[w]), [])
            ops = snap_exterior_openings(w, i, ops, _refs, fo, ends)
        if w=='MainHouse':
            from bows import bow
            wl,ops,_raw_rooms,_c=bow(i,wl,fo,ops,_raw_rooms);BOWC.update(_c)
        if w=='EastWing' and i==1:
            # Narrow the octagonal bay's door: as wide as the sash windows on either side (owner photo).
            for _j,_o in enumerate(ops):
                if _o['kind']!='extdoor': continue
                _e=ends(_o);_c=(_e['A0']+_e['B0'])/2
                if np.hypot(_c[0]-25.91,_c[1]-28.591)>=.3: continue
                _nb=[]                                      # outermost outline of each of the two neighbouring sash windows
                for _side in (-1,1):
                    _cand=[]
                    for _n in ops:
                        if _n['kind']=='window':
                            _ne=ends(_n);_nc=(_ne['A0']+_ne['B0'])/2
                            if 0<np.hypot(*(_nc-_c))<4 and (_nc[1]-_c[1])*_side>0:
                                _cand.append((float(_nc[0]),float(np.hypot(*(_ne['B0']-_ne['A0'])))))
                    if _cand: _nb.append(max(_cand)[1])
                assert len(_nb)==2,_nb
                _nw=sum(_nb)/2
                _u=(_e['B0']-_e['A0'])/np.hypot(*(_e['B0']-_e['A0']))
                _ci=(_e['A1']+_e['B1'])/2
                ops[_j]=dict(_o,quad=[(_c-_u*_nw/2).tolist(),(_c+_u*_nw/2).tolist(),(_ci+_u*_nw/2).tolist(),(_ci-_u*_nw/2).tolist()],w=_nw,c=((_c+_ci)/2).tolist())
                # The traced ground-floor wall already omits the old, wider doorway: fill it back before cutting the new one.
                wl=wl.union(Polygon([_e['A0']-_u*.005,_e['B0']+_u*.005,_e['B1']+_u*.005,_e['A1']-_u*.005]).buffer(0)).buffer(0)
                _ew_new_door_quad=ops[_j]['quad']
        _cur_refs = []
        for _o in ops:
            if _o['kind'] in ('window', 'extdoor'):
                if w == 'MainHouse' and i == 1 and _o['c'][1] < .8: continue
                if _o['kind'] == 'window' and w == 'EastWing' and i == 1 and _o['w'] > 1.9: continue
                _e = ends(_o); _v = _e['B0'] - _e['A0']; _ww = float(np.hypot(*_v))
                if _ww > 0.1:
                    _cur_refs.append(dict(kind=_o['kind'], c=(_e['A0']+_e['B0'])/2.0, u=_v/_ww, out=_e['outv'], w=_ww))
        if w == 'EastWing' and i == 1:
            _cur_refs.append(dict(kind='extdoor', c=np.array([20.05, 42.65]), u=np.array([1.0, 0.0]), out=np.array([0.0, 1.0]), w=1.62))
        _REF_OPS[(w, i)] = dedupe_refs(_cur_refs)
        if w=='WestWing' and i>1:      # the two southern windows of the west front came out .15 to .35 m behind the face, in holes lined with plaster; the photographs show them flush like their neighbours
            for o in ops:
                x0=min(p[0] for p in o['quad'])
                if o['kind']=='window' and 'splay_of' not in o and -9.6<x0<-9.1 and o['out'][0]<-.9: o['quad']=[[{2:-9.48,3:-9.62}[i] if p[0]<x0+.05 else p[0],p[1]] for p in o['quad']]
        q_=[o['cut'] if 'cut' in o else cut_quad(o, ends) for o in ops if o['kind']!='skip']
        wl=wl.difference(unary_union(q_)) if q_ else wl
        wl=wl.intersection(wl.buffer(-.012).buffer(.03,join_style=2))      # drop the 1-2 cm sheets left along the wing seams: their inner faces looked reversed
        wl=straight(wl,unary_union([fo.boundary,rg.boundary]))
        if w=='EastWing' and i==2: wl=wl.difference(Polygon([(19.0,41.403),(19.11,41.513),(19.2,41.513),(19.2,41.403)]))      # a 2 cm tooth in the corner of Lady Fitzwilliam's bay
        low=(i==1 and w=='WestWing')
        if w=='MainHouse' and i==3:
            nb=box(2.36,-.3,3.74,.17);add(w,i,'Walls',wl.intersection(nb),z0,z0+.75);add(w,i,'Walls',wl.intersection(nb),z0+3.0,zt);wl=wl.difference(nb)
        add(w,i,'Walls',wl,z0,zt)
        OPQ[(w,i)]=unary_union([Polygon(o['quad']).buffer(0) for o in ops if o['kind'] in('door','extdoor','cased','gap')])
        for n,o in enumerate(ops):
            k=o['kind']
            if k=='skip': continue
            e=ends(o);q=o.get('poly') or flush(Polygon(o['quad']).buffer(0),e,wl,'splay_of' in o);q_=snap(q,wl,.015);g=q=q_ if q_.is_valid and not q_.is_empty else q      # corners set to the wall's own: the piece over an opening stood 4 mm back and drew a dark line up the wall
            nm=f'{w}-L{i}-{k}-{n}'
            wdt=float(np.hypot(*(e['B0']-e['A0'])))
            if k=='blind': add(w,i,'Walls',q,z0,zt);continue
            if k=='gap': k='window' if o['w']<1.9 and i>1 else 'gap'
            if k=='gap': add(w,i,'Walls',q,z0+2.3,zt);continue
            if k=='fire' and 'poly' in o: _x,_y,_r=BOWC['MH-L2-u01'];add(w,i,'Walls',box(.40,8.2,2.28,8.50).intersection(Point(_x,_y).buffer(_r+.02)),z0+1.05,z0+1.31)      # the chimneypiece is straight and the wall is not: solid behind its shelf
            if k=='fire': add(w,i,'Walls',q,z0+1.05,zt);back=Polygon([e['A0'],e['B0'],e['B0']+(e['B1']-e['B0'])*.5,e['A0']+(e['A1']-e['A0'])*.5]).buffer(0);add(w,i,'Walls',back,z0,z0+1.05);continue
            if k=='intwindow' and o['w']>1.2 and w=='EastWing': k='cased'
            if k=='window' and w=='EastWing' and i==1 and o['w']>1.9: continue      # north doorway, built by detail_stone
            if k in('window','intwindow'):
                s,h=WIN[(w,i)]
                if w=='MainHouse' and i==1 and o['c'][1]<.8: add(w,i,'Walls',q,z0,zt);continue      # opening buried under the south steps
                if k=='window' and i==1 and o['w']>2.0 and w in('OuterYard','MiddleYard'): add(w,i,'Walls',q,z0+o.get('head',2.6 if w=='OuterYard' else MYZ['door']-z0),max(zt,oy_eaves(*o['c'])) if w=='OuterYard' else zt);continue   # open cart bay
                arch=w=='EastWing' and i==2 and ((o['c'][0]<13.2 and o['c'][1]>27) or (o['c'][1]>39 and o['c'][0]<16.6))
                if w=='WestWing' and i==1 and o['c'][1]>41.5: s,h=.02-LG,2.3-LG
                if arch: s,h=.33,3.09
                arch=arch or bool(o.get('arch'))
                if 'z' in o: s,h=o['z'][0]-z0,o['z'][1]-z0
                add(w,i,'Walls',q if not(w=='MainHouse' and i>1 and k=='window') else q.intersection(fo.difference(fo.buffer(-.34,join_style=2))),z0,z0+s-.004)   # .004: clear of the top of the stone sill. joinery: window embrasures run down to the floor, only the outer .34 m stands below the sill
                if arch:
                    for qq,a,b in slices(e,z0+s,zt,z0+h-wdt/2,wdt/2): add(w,i,'Walls',qq,a,b)
                else: add(w,i,'Walls',q,z0+h,max(zt,oy_eaves(*o['c'])) if (w,i)==('OuterYard',1) else zt)
                WINS.append(dict(wing=w,floor=i,name=nm,a=e['A0'].tolist(),b=e['B0'].tolist(),out=e['outv'].tolist(),z0=z0+s,z1=z0+h,arch=arch,ext=k=='window',ai=e['A1'].tolist(),bi=e['B1'].tolist()))
            else:
                h=DOOR.get((w,i),2.1)
                if w=='MainHouse' and i==2: h=next((c for a,b,c in HEADS if np.hypot(e['A0'][0]/4+e['B0'][0]/4+e['A1'][0]/4+e['B1'][0]/4-a,e['A0'][1]/4+e['B0'][1]/4+e['A1'][1]/4+e['B1'][1]/4-b)<.4),2.25)   # joinery: heads measured by Survey A; the doors it did not reach take 2.25
                if w=='MainHouse' and i==2 and np.hypot(o['c'][0]-15.53,o['c'][1]-7.9)<.4: k='door';nm='MainHouse-L2-cased-3';h=2.25;o['arc']=1;e['outv']=np.array([0.,1.]);Q_=q.bounds;e.update(A0=np.array([Q_[0],Q_[3]]),B0=np.array([Q_[2],Q_[3]]),A1=np.array([Q_[0],Q_[1]]),B1=np.array([Q_[2],Q_[1]]))   # joinery: Library to Dining Room door under the bookcase, head scaled from Library_night.jpeg
                if k=='extdoor': h={'MiddleYard':MYZ['door']-z0 if i==1 else 2.37,'MainHouse':3.27 if i==2 else 2.2,'EastWing':2.7}.get(w,2.3)
                if k=='extdoor' and w=='EastWing' and i==1 and np.hypot((e['A0'][0]+e['B0'][0])/2-25.91,(e['A0'][1]+e['B0'][1])/2-28.591)<.3: h=WIN[('EastWing',1)][1]       # glazed bay door: head level with the heads of the adjacent sash windows
                if k=='cased' and not(w=='MainHouse' and i>1):      # splay of a window: its head goes with the window's, and below the sill it is wall (the Main House's upper windows have embrasures down to the floor)
                    f_=next((o_ for o_ in ops if o_['kind'] in('window','intwindow') and np.hypot(o_['c'][0]-o['c'][0],o_['c'][1]-o['c'][1])<.75),None)
                    if f_ and not(w=='EastWing' and i==2 and ((f_['c'][0]<13.2 and f_['c'][1]>27) or (f_['c'][1]>39 and f_['c'][0]<16.6))):      # the arched windows by the north stair are finished by stairhall_ew
                        s,h=(f_['z'][0]-z0,f_['z'][1]-z0) if 'z' in f_ else WIN[(w,i)] if w!='WestWing' or i>1 or o['c'][1]<41.5 else (.02-LG,2.3-LG);print('splay',nm,np.round(o['c'],2),'sill',round(s,2),'head',round(h,2))
                        if 'z' in f_ or w!='WestWing': add(w,i,'Walls',q,z0,z0+s-.004)
                h=o.get('head',h);zb=o.get('base',z0)
                if zb>z0+.01: add(w,i,'Walls',q,z0,zb)
                gal=w=='MainHouse' and i==3 and 5.6<o['c'][0]<14.6 and 7.6<o['c'][1]<16.2 and o['w']>.8
                if gal:
                    hw=wdt/2
                    for qq,a,b in slices(e,z0,zt,z0+2.35,min(hw,.62)): add(w,i,'Walls',qq,a,b)
                elif 'seg' in o:
                    for qq,a,b in slices(e,z0,zt,z0+o['seg'][0],o['seg'][1]): add(w,i,'Walls',qq,a,b)
                else: add(w,i,'Walls',q,z0+h,o.get('top',zt))
                if k in('door','extdoor'): DOORS.append(dict(wing=w,floor=i,name=nm,a=e['A0'].tolist(),b=e['B0'].tolist(),ai=e['A1'].tolist(),bi=e['B1'].tolist(),out=e['outv'].tolist(),z0=zb,z1=z0+(2.35 if gal else h),ext=k=='extdoor',dbl=(o['arc']>=2 and wdt>1.0) or wdt>1.7,arcs=o['arc'],wide=wdt>2.0,fan=(w=='MainHouse' and i==2 and k=='extdoor')))
        hl=HOLES.get((w,i),Polygon())
        if i==1: fs_=fo.difference(EWR) if w=='MainHouse' else fo.union(EWR) if w=='EastWing' else fo
        else: fs_=fo
        add(w,i,'FloorSlab',(fo.intersection(FOOT[i-1]) if i>1 and w=='MainHouse' else fs_).difference(hl).difference(unary_union([box(4.25,23.50,12.1,24),box(8.85,23.10,14.5,24),box(12.17,22.83,14.215,24)]+[Polygon(r['poly']).buffer(.12).intersection(box(14.1,22,24,25)) for r in PL[1]['rooms'] if r['code'].startswith('EW')]) if (w,i)==('MainHouse',1) else Polygon()),z0-sl(w,i-1) if i>1 else z0-.25,z0)
        if i==1 and w=='MainHouse' : pass
        top=max(LV[w]);low_top=None
        if i==top: add(w,i,'CeilingSlab',fo.difference(Point(P(3,540,795)).buffer(2.35,32) if w=='MainHouse' else Polygon()),zt,z1)
        elif i<top:   # any single-storey projection gets a flat lead roof + parapet
            up=unary_union([FOOT[j].intersection(reg(j)[w]) for j in (i+1,)])
            pr=fo.difference(up).buffer(-.25,join_style=2).buffer(.25,join_style=2)
            for p in polys(pr):
                if w=='WestWing' and p.intersection(YC).area>6: p=p.intersection(YC);add(w,i,'CeilingSlab',p,YT-.02,YT);add(w,'Roof','FlatRoof',p,YT,YT+.25,'lead','Flat roof');continue      # north of it the yard's upper floor is the roof
                if p.area>6 and w in('WestWing','EastWing'): add(w,i,'CeilingSlab',p,zt-.02,zt);_zr=3.28 if w=='WestWing' else z1;add(w,'Roof','FlatRoof',p,_zr-.08,_zr,'lead','Flat roof');add(w,'Roof','Parapet',p.difference(p.buffer(-.35,join_style=2)).difference(up.buffer(.5)),_zr,_zr+(.17 if w=='WestWing' else .45),'ashlar')
        for rm in _raw_rooms:
            p=Polygon(rm['poly'],rm['holes']).buffer(0)
            if p.area<1.2 or not rg.contains(p.representative_point()): continue
            if not fo.contains(p.representative_point()): continue
            ROOMS.append(dict(wing=w,floor=i,code=rm['code'],printed=rm['printed'],poly=rm['poly'],holes=rm['holes'],area=round(p.area,2),z0=rm.get('z0',z0),z1=rm.get('ceil',zt),void=p.intersection(hl).area>.9*p.area,c=list(p.representative_point().coords[0])))
# outer yard: no loft over the single-storey ranges, so their walls run up to the eaves (they stopped at a ceiling that is not there, which left an open strip under the roof)
_oy=[];_up=max(polys(FOOT[2].intersection(reg(2)['OuterYard'])),key=lambda p:p.area)      # the yard house
for e in [e for e in EL if (e['wing'],e['floor'],e['kind'])==('OuterYard',1,'Walls') and e['z1']>=2.7-1e-6]:
    EL.remove(e);g=Polygon(e['ext'],e['holes']).buffer(0);zt=2.7
    for p in polys(g.intersection(_up)): _oy.append(dict(e,ext=ring(p),holes=hol(p),z1=zt))
    g=g.difference(_up)
    for x0_,x1_,ev,_ in OYS:
        for h,y0_,y1_ in ((OYSE if x1_==-46.4 else ev,30,38.2),(ev,38.2,44.5),(3.0,44.5,70)):
            for p in polys(g.intersection(box(x0_,y0_,x1_,y1_))): _oy.append(dict(e,ext=ring(p),holes=hol(p),z1=h))
EL+=[e for e in _oy if e['z1']-e['z0']>.005]
for r in ROOMS:
    if r['wing']=='OuterYard' and r['floor']==1 and not _up.contains(Point(r['c'])): r['z1']=oy_eaves(*r['c'])
# the end room's lower floor: walls and the tunnel door go down with it
_lx=LOWL.buffer(.7,join_style=2).intersection(FOOT[1]);_pit=unary_union([Polygon(r['poly']) for r in ROOMS if r['code']=='OY-L1001']+[box(-58.03,37.82,-56.1,39.25),box(-47.98,37.1,-46.67,37.9)]).buffer(.1,join_style=2).intersection(box(-58.03,37,-46,44))
for d in [d for d in DOORS if d['wing']=='OuterYard' and np.hypot(d['a'][0]+47.98,d['a'][1]-37.2)<.8]: add('OuterYard',1,'Walls',Polygon([d['a'],d['b'],d['bi'],d['ai']]).buffer(0),LG+2.1,d['z1']);d.update(z0=LG,z1=LG+2.1)
for e in [e for e in EL if e['wing']=='OuterYard' and e['floor']==1 and (e['kind']=='FloorSlab' or e['kind']=='Walls' and abs(e['z0'])<1e-6)]:
    g=Polygon(e['ext'],e['holes']).buffer(0)
    if not g.intersects(_pit.buffer(.05)): continue
    if e['kind']=='FloorSlab': EL.remove(e);EL.extend(dict(e,ext=ring(p),holes=hol(p)) for p in polys(g.difference(_pit)))
    else: EL.extend(dict(e,ext=ring(p),holes=hol(p),z0=LG,z1=0) for p in polys(g.intersection(_lx)))
add('OuterYard',1,'FloorSlab',_pit.intersection(box(-60,37.2,-46,44)),LG-.25,LG)
ROOMS.append(dict(wing='OuterYard',floor=1,code='OY-L1-TUNNEL',printed='',poly=ring(_tp),holes=[],area=round(_tp.area,2),z0=LG,z1=round(TUN['spring']+TUN['rise'],3),void=False,c=[-30.,24.4]))
# passage from the half landing to the garden door, over the kitchen passage
add('WestWing',1,'FloorSlab',MZ.buffer(.02,join_style=2),LM-.18,LM);add('WestWing',1,'Walls',MZ.intersection(box(-3.66,23,-3.5,25)),LM,3.2)
WINS.append(dict(wing='MainHouse',floor=3,name='MainHouse-L3-dummy',a=[2.35,0],b=[3.75,0],out=[0,-1],z0=8.5+.75,z1=8.5+3.0,arch=False,ext=True,dummy=True,ai=[2.35,.3],bi=[3.75,.3]))
# plans draw each opening as nested outlines (frame zone + splay): keep the outermost
def dedupe(L):
    keep=[]
    for d in sorted(L,key=lambda d:-abs(np.hypot(*(np.array(d['b'])-d['a'])))*(0 if d.get('ext') else 1)):
        c=(np.array(d['a'])+d['b'])/2;o=np.array(d['out']);u=np.array(d['b'])-d['a'];u=u/np.hypot(*u);hit=None
        for k in keep:
            v=np.array(k['b'])-k['a'];v=v/np.hypot(*v);e=c-(np.array(k['a'])+k['b'])/2
            if k['floor']==d['floor'] and abs(u@v)>.94 and abs(e@v)<.55 and np.hypot(*e)<1.05: hit=k;break
        if hit is None: keep.append(d)
        elif d.get('ext') and (np.array(d['a'])-hit['a'])@o>.02: keep[[id(x) for x in keep].index(id(hit))]=d
    return keep
WINS[:]=dedupe(WINS);DOORS[:]=dedupe(DOORS)
# walls under a flight stop at its underside
def under(EL):
    out=[]
    for e in EL:
        if e['kind']!='Walls': out.append(e);continue
        g=Polygon(e['ext'],e['holes']).buffer(0);cut=[]
        for s_ in ST:
            if s_['wing']!=e['wing'] or s_['floor']!=e['floor']: continue
            a,b=np.array(s_['a']),np.array(s_['b']);L=np.hypot(*(b-a));u=(b-a)/L;v=np.array([-u[1],u[0]])*(s_['width']/2-.07);r=(s_['z1']-s_['z0'])/s_['n']
            for k in range(s_['n']):
                p=a+(b-a)*k/s_['n'];q=a+(b-a)*(k+1)/s_['n'];st=Polygon([p-v,q-v,q+v,p+v]);it=g.intersection(st);zc=s_['z0']+r*k-.17
                if it.area>1e-3 and e['z1']>zc: cut.append((it,zc))
        if not cut: out.append(e);continue
        rest=g.difference(unary_union([c[0].buffer(1e-4) for c in cut]))
        for it,zc in [(rest,e['z1'])]+cut:
            for p in polys(it):
                if zc-e['z0']>.02: out.append(dict(e,ext=ring(p),holes=hol(p),z1=round(zc,4)))
    return out
_w=apply_similarity(box(8.3,23.95,11.12,25.74).union(box(4.2,24.6,8.4,25.2)), _XFORMS[('EastWing', 2)])                       # link stair's upper landing: nothing stands on it, the door heads below stop at its slab
EL[:]=[dict(e,ext=ring(p),holes=hol(p),**k_) for e in EL for p,k_ in ([(None,{})] if not(e['kind']=='Walls' and e['wing']=='EastWing' and e['floor']==2 and e['z1']>5.78 and Polygon(e['ext'],e['holes']).buffer(0).intersection(_w).area>1e-3) else
    [(p,{}) for p in polys(Polygon(e['ext'],e['holes']).buffer(0).difference(_w))]+([(p,dict(z1=5.77)) for p in polys(Polygon(e['ext'],e['holes']).buffer(0).intersection(_w))] if e['z0']<5.7 else [])) if p is not None] + [e for e in EL if not(e['kind']=='Walls' and e['wing']=='EastWing' and e['floor']==2 and e['z1']>5.78 and Polygon(e['ext'],e['holes']).buffer(0).intersection(_w).area>1e-3)]
# and no wall of the floor above stands on a flight or hangs lower than 2 m over it
def over(EL):
    out=[]
    for e in EL:
        cut=[]
        if e['kind']=='Walls':
            g=Polygon(e['ext'],e['holes']).buffer(0)
            for s_ in ST:
                if s_['wing']!=e['wing'] or s_['floor']+1!=e['floor']: continue
                a,b=np.array(s_['a']),np.array(s_['b']);u=(b-a)/np.hypot(*(b-a));v=np.array([-u[1],u[0]])*(s_['width']/2-.02)
                for k in range(s_['n']):
                    if e['z0']<s_['z0']+(s_['z1']-s_['z0'])*(k+1)/s_['n']+2.0<e['z1']+2.0: p=a+(b-a)*k/s_['n'];q=a+(b-a)*(k+1)/s_['n'];cut.append(Polygon([p-v,q-v,q+v,p+v]).buffer(.005,join_style=2))
        c=unary_union(cut) if cut else None
        if c is None or g.intersection(c).area<1e-3: out.append(e)
        else: out+=[dict(e,ext=ring(p),holes=hol(p)) for p in polys(g.difference(c))]
    return out
EL[:]=over(EL)
EL[:]=[x for e in EL for x in ([e] if not(e['wing']=='WestWing' and e['floor']==1 and e['kind']=='Walls' and e['z1']>YT and Polygon(e['ext'],e['holes']).buffer(0).intersection(YC).area>1e-3) else [dict(e,ext=ring(p),holes=hol(p)) for p in polys(Polygon(e['ext'],e['holes']).buffer(0).difference(YC))]+[dict(e,ext=ring(p),holes=hol(p),z1=YT) for p in polys(Polygon(e['ext'],e['holes']).buffer(0).intersection(YC)) if e['z0']<YT-.02])]
# back stair: the floor runs over the head of the lower flight as a stone landing, .18 thick like the others. At .30 a walker coming down met its edge
_g=box(15.55,17.4,16.21,18.42);_e=next(e for e in EL if e['kind']=='FloorSlab' and e['wing']=='MainHouse' and e['floor']==2 and Polygon(e['ext'],e['holes']).buffer(0).contains(_g.centroid));_p=Polygon(_e['ext'],_e['holes']).buffer(0)
EL[:]=[e for e in EL if e is not _e]+[dict(_e,ext=ring(p),holes=hol(p),z0=z_) for g,z_ in((_p.difference(_g),_e['z0']),(_p.intersection(_g),_e['z1']-.18)) for p in polys(g)]
# East Wing hall stair, top flight: the wall drawn above it on the principal floor overhangs its north edge
def cutw(q,ok,lo=-99,hi=99):            # cut q out of the walls, between the heights lo and hi only
    out=[]
    for e in EL:
        g=Polygon(e['ext'],e['holes']).buffer(0)
        if not(e['kind']=='Walls' and ok(e) and g.intersects(q)): out.append(e);continue
        out+=[dict(e,ext=ring(p),holes=hol(p)) for p in polys(g.difference(q))]
        for z0_,z1_ in((e['z0'],min(lo,e['z1'])),(max(hi,e['z0']),e['z1'])):
            if z1_-z0_>.01: out+=[dict(e,ext=ring(p),holes=hol(p),z0=z0_,z1=z1_) for p in polys(g.intersection(q))]
    EL[:]=out
cutw(box(4.95,23.94,8.57,24.85),lambda e:e['wing']=='EastWing' and e['floor']==2 and e['z0']<5.55)
# owner, 2027-01-02: no dividing walls between the flights of the yard stairs, and the floor between them filled in. The plans draw a wall round each well; it goes, and where the well is wide (MY-ST01 and its twin MY-ST002)
# the half landing runs on over it to the wall under the upper floor's edge. MY-ST001's is .4 m wide: an open well. In MY-ST002 the wall on the lobby side stays: it is the lobby's, with the door to the stair beside it
_zl=next(s_['z1'] for s_ in ST if s_['name']=='MY-ST01 1');RAILS=[]      # level guards: (wing, floor, a, b, floor height)
_yw=lambda e:e['wing']=='MiddleYard' and e['floor']==2 and e['z0']<5.3
cutw(box(-28.21,32.25,-27.71,35.40),_yw);cutw(box(-12.80,45.60,-10.95,47.83),_yw);cutw(box(-45.20,46.45,-43.50,48.05),_yw)
cutw(box(-28.21,32.25,-27.71,35.40),lambda e:e['wing']=='MiddleYard' and e['floor']==1)
for q_,w_ in ((box(-12.60,46.35,-11.10,47.85),box(-12.72,46.35,-12.60,47.85)),(box(-44.95,46.51,-43.50,48.01),box(-43.50,46.51,-43.32,48.01))):
    cutw(q_.buffer(.02,join_style=2),lambda e:e['wing']=='MiddleYard' and e['floor']==1,_zl-.18,9);landing('MiddleYard',1,q_,_zl,'MY well landing');add('MiddleYard',1,'Walls',w_,_zl-.18,3.3)
cutw(box(-45.20,46.45,-44.90,46.75),lambda e:e['wing']=='MiddleYard' and e['floor']==1,_zl-.18,9)      # stub of the cupboard's end wall, standing on the landing
for h_ in polys(HOLES[('MiddleYard',2)]):      # the lower walls are thicker than the upper ones: carried up to the floor, they end in one ledge at its level, not in a slot below it
    add('MiddleYard',1,'Walls',unary_union([Polygon(e['ext'],e['holes']).buffer(0) for e in EL if e['wing']=='MiddleYard' and e['floor']==1 and e['kind']=='Walls' and abs(e['z1']-3.0)<1e-6]).intersection(h_),3.0,3.3)
for s_ in ST:      # the balustrade stands on the well's side: left going up unless said (0: between walls, or a level guard stands there instead)
    if s_['name'] in('MY-ST001 1','MY-ST001 3','MY-ST002 3','OY-ST01 lower'): s_['side']=-1
    if s_['name'] in('MY-ST002 1','MY-ST01 1'): s_['side']=0
_h=next(s_['z1'] for s_ in ST if s_['name']=='MY-ST001 1')
RAILS+=[['MiddleYard',2,[-28.12,35.10],[-27.08,35.10],3.3],['MiddleYard',1,[-28.12,32.36],[-27.72,32.36],_h],['MiddleYard',2,[-12.77,45.60],[-12.77,47.83],3.3],['MiddleYard',1,[-12.58,46.39],[-11.10,46.39],_zl],['MiddleYard',1,[-44.95,46.55],[-43.52,46.55],_zl]]
for n_,q_ in ((16,box(-45.04,45.79,-44.86,46.53)),(11,box(-12.29,45.60,-11.86,46.37))): cutw(q_,lambda e:e['wing']=='MiddleYard' and e['floor']==1,YD+n_*_r1-.19)      # end walls of the two cupboards under the long flights stop below the steps
_b=len(EL);EL[:]=under(EL);print('walls trimmed under stairs',len(EL)-_b)
# merge duplicate / missing codes
cnt={'WestWing1':3}
for r in ROOMS:
    if not r['code'] and (r['wing'],r['floor'])==('MainHouse',2) and Polygon(r['poly']).contains(Point(16,19.5)): r['code']='MH-L2-u04'     # keeps its number: u03 was a cubicle
    if not r['code'] and r['floor']==2 and r['wing']=='WestWing' and max(p[0] for p in r['poly'])<-8.7: r['code']='WW-L2-u02'     # keeps its number: u01 was taken out by the owner
    if not r['code']: k=f"{r['wing']}{r['floor']}";cnt[k]=cnt.get(k,0)+1;r['code']={'MainHouse':'MH','EastWing':'EW','WestWing':'WW','MiddleYard':'MY','OuterYard':'OY'}[r['wing']]+f"-L{r['floor']}-u{cnt[k]:02d}";r['uncoded']=True
for r in ROOMS: r['void']=r['void'] or r['code']=='WW-L2-u01'      # not rooms: stairwells seen through the floor above, and a shaft the plan draws with no door
# owner, 2027-01-02: the passage from the yard range into the West Wing was half blocked. Plan 2 draws it straight, but the two wings are set to the scan each for itself and its two halves
# missed each other by .4 m: the yard range's half is moved into line with the West Wing's
cutw(box(-10.45,33.995,-9.60,34.875),lambda e:e['wing']=='MiddleYard' and e['floor']==2)
add('MiddleYard',2,'Walls',box(-10.345,33.45,-9.62,33.995).difference(unary_union([Polygon(e['ext'],e['holes']).buffer(0) for e in EL if e['kind']=='Walls' and e['floor']==2 and e['z0']<4<e['z1']])),3.3,5.8)
OPQ[('MiddleYard',2)]=OPQ[('MiddleYard',2)].union(box(-10.345,33.995,-9.60,34.875))
# owner, 2027-01-02: the gap over the lean-to's roof, where its low passage meets the yard corridor, is a window: it looks south over the lead roof into the open air
_q=box(-11.90,30.40,-10.15,30.62).difference(unary_union([Polygon(e['ext'],e['holes']).buffer(0) for e in EL if e['kind']=='Walls' and e['wing']=='WestWing' and e['floor']==1 and e['z0']<2.5<e['z1']]));_v=box(-11.60,30.3,-10.45,30.7)
for g_,a_,b_ in((_q,YT,2.02),(_q.difference(_v),2.02,3.06),(_q,3.06,3.3)): add('WestWing',1,'Walls',g_,a_,b_)
for e in [e for e in EL if e['wing']=='MiddleYard' and e['floor']==2 and e['kind']=='FloorSlab']:      # the slab above hangs .2 lower than this ceiling: kept off the head of the window
    g=Polygon(e['ext'],e['holes']).buffer(0);_c=box(-12.28,30.3,-9.62,31.0)
    if g.intersects(_c): EL.remove(e);EL.extend(dict(e,ext=ring(p),holes=hol(p)) for p in polys(g.difference(_c)))
WINS.append(dict(wing='WestWing',floor=1,name='WestWing-L1-window-leanto',a=[-10.45,30.40],b=[-11.60,30.40],ai=[-10.45,30.62],bi=[-11.60,30.62],out=[0.,-1.],z0=2.02,z1=3.06,arch=False,ext=True))
# owner, 2027-01-02, with a photograph: the door from the nursery corridor to the yard range is a jib door, flush with the corridor wall and finished like it
next(d for d in DOORS if d['wing']=='WestWing' and d['floor']==2 and np.hypot(d['bi'][0]+3.28,d['bi'][1]-34.87)<.15)['jib']=True
# ---- foundations down to the graded ground, SE retaining wall
for w_ in LV:
    f_=FOOT[1].intersection(reg(1)[w_]).buffer(.02);add(w_,1,'Foundation',f_.difference(f_.buffer(-.35,join_style=2)).difference(HOLES.get((w_,1),Polygon()).buffer(.4,join_style=2)).difference(unary_union([Polygon(r['poly']).buffer(.13) for r in ROOMS if r['floor']==1 and r['wing']!=w_])).difference(box(4.25,23.55,12.1,24) if w_=='MainHouse' else _pit if w_=='OuterYard' else Polygon()),-3.0,LV[w_][1][0]-.25,{'MainHouse':'cement','WestWing':'ashlarw'}.get(w_,'ashlar'))
# ADDED, owner 2027-01-01 (not on any floor plan): the doorway from the north court ("inner yard") through the yard's east range, by passage MY-L1003, to the Middle Yard. Place and head
# from the drone film and tour ext_westwing_court_yardrange2. The court lies at -1.72 and the passage at YD: steps just inside the door CONFIRMED by the owner 2027-01-02; their number (4) and exact place are inferred
NDY=(46.75,47.75);NDX=(-9.5,-9.95,-10.73);NDZ=-1.67      # jambs | outer face, first and last riser | threshold
_dq=box(-10.40,NDY[0],-9.30,NDY[1]);_pt=box(NDX[2],NDY[0],-9.30,NDY[1])
cutw(_dq,lambda e:e['wing'] in('MiddleYard','WestWing') and e['floor']==1,-9,.60);cutw(box(-10.40,NDY[0],NDX[1],NDY[1]),lambda e:e['wing']=='MiddleYard' and e['floor']==1,.5,1.15)      # inner part of the head is higher, over the steps
for e in [e for e in EL if e['wing'] in('MiddleYard','WestWing') and e['floor']==1 and e['kind'] in('FloorSlab','Foundation')]:
    g=Polygon(e['ext'],e['holes']).buffer(0);_c=_pt if e['wing']=='MiddleYard' else box(-9.80,46.25,-9.30,48.10)      # the West Wing's own sliver of footing would show beside the jambs
    if g.intersects(_c): EL.remove(e);EL.extend(dict(e,ext=ring(p),holes=hol(p)) for p in polys(g.difference(_c)))
add('MiddleYard',1,'FloorSlab',box(NDX[2],NDY[0],-9.5,NDY[1]),NDZ-.3,NDZ)
for y_ in (NDY[0]-.15,NDY[1]): add('MiddleYard',1,'Foundation',box(NDX[2]-.15,y_,-9.62,y_+.15),NDZ-.3,YD-.25,'ashlar')      # sides of the steps, up to the underside of the floor. Not 'Walls': floors leave those out of their top
add('MiddleYard',1,'Foundation',box(NDX[2]-.15,NDY[0],NDX[2],NDY[1]),NDZ-.3,YD-.25,'ashlar')
for y_ in (NDY[0]-.15,NDY[1]): add('MiddleYard',1,'Foundation',box(-9.64,y_,-9.53,y_+.15),NDZ-.3,YD+.02,'ashlar')      # jambs, in place of that sliver, kept behind the stone face
flight('MiddleYard',1,(NDX[1],sum(NDY)/2),(NDX[2],sum(NDY)/2),NDY[1]-NDY[0],NDZ,YD,4,'MY-L1003 steps')
DOORS.append(dict(wing='MiddleYard',floor=1,name='MiddleYard-L1-extdoor-added',a=[NDX[0],NDY[0]],b=[NDX[0],NDY[1]],ai=[NDX[1],NDY[0]],bi=[NDX[1],NDY[1]],out=[1.,0.],z0=NDZ,z1=.60,ext=True,dbl=False,arcs=1,wide=False,fan=False,added='Owner, 1 January 2027: this door exists but is on no floor plan'))
# The inner yard is one level, rectangle and curve (owner, 2027-01-02; both Inner Yard photographs, barred sills 1.6 m up in ext_court_between_wings_link_north_wall_4k.jpg). Doors on to it from the wings' floor get stone steps outside: three, number inferred
YARD=-1.72
def outsteps(w,ax,p,s,c0,c1):      # ax: axis you walk along | p: wall face | s: outward sign | c0,c1: sides
    for k in range(3): u=sorted((p+s*.3*k,p+s*.3*(k+1)));add(w,1,'Stairs',box(u[0],c0,u[1],c1) if ax=='x' else box(c0,u[0],c1,u[1]),YARD-.2,LG-(LG-YARD)*(k+1)/4,'stone')
outsteps('EastWing','x',11.25,-1,27.06,28.41);outsteps('WestWing','x',-2.39,-1,41.50,42.66)
# small court north of the West Wing: the kitchen wing's north door under its barred overlight (floor plan 1), and the plank gate in the court wall (wall: detail_stone.court, CT). Owner, 2027-01-02: all three doors open
cutw(box(-8.90,40.25,-7.85,41.55),lambda e:e['wing']=='WestWing' and e['floor']==1,LG,1.92);add('WestWing',1,'Walls',box(-8.90,41.19,-7.85,41.49),1.10,1.24);outsteps('WestWing','y',41.49,1,-9.0,-7.75)
DOORS.append(dict(wing='WestWing',floor=1,name='WestWing-L1-extdoor-north',a=[-8.90,41.49],b=[-7.85,41.49],ai=[-8.90,40.30],bi=[-7.85,40.30],out=[0.,1.],z0=LG,z1=1.10,ext=True,dbl=False,arcs=1,wide=False,fan=False))
WINS.append(dict(wing='WestWing',floor=1,name='WestWing-L1-window-overlight',a=[-8.90,41.49],b=[-7.85,41.49],out=[0.,1.],z0=1.24,z1=1.92,arch=False,ext=True,ai=[-8.90,41.19],bi=[-7.85,41.19]))
DOORS.append(dict(wing='WestWing',floor=1,name='WestWing-L1-extdoor-gate',a=[-8.65,46.22],b=[-7.70,46.22],ai=[-8.65,45.70],bi=[-7.70,45.70],out=[0.,1.],z0=YARD+.1,z1=.25,ext=True,dbl=False,arcs=1,wide=False,fan=False,plank=True))
for e_ in [e for e in EL if e['wing']=='MainHouse' and e['floor']==1 and e['kind']=='Walls' and e['z0']==0]:                         # the East Wing's lower floor runs up to this wall .95 below the Main House's: carry the wall down to it
    for p_ in polys(Polygon(e_['ext'],e_['holes']).buffer(0).intersection(unary_union([box(8.9,22.95,22.95,23.66),box(11.9,22.60,14.5,23)]))): add('EastWing',1,'Walls',p_,LG,0)
# owner, 2027-01-02, "fix stairs and wall": the steps from the lower hall stood clear of both jambs, under a floor that ran out over them, with the wall beside them .3 m in front of the wall above. They now rise
# between the jambs, which go down with them, and the upper floor stops at the top step
add('EastWing',1,'Walls',box(4.25,23.45,9.02,23.59),LG,0);add('EastWing',1,'Walls',box(12.187,22.60,14.197,22.83),LG,-.25)
next(s_ for s_ in ST if s_['name']=='EW-L1003 steps').update(a=[13.192,23.83],b=[13.192,22.83],width=2.01)
add('EastWing',1,'Walls',box(16.64,23.18,17.27,23.42),LG,0)
add('WestWing',2,'Walls',box(-9.62,33.99,-9.32,34.90),5.8,7.0)      # INFERRED: over the way into the yard range, where the lower ceiling left a strip of sky
add('WestWing',3,'Walls',box(3.92,23.62,4.12,25.14),8.2,10.4)      # over the opening at the foot of the link stair's top flight: the top corridor looked out on the sky (WWL3_corridor_to_stair_E.jpg)
add('SiteWalls',1,'Walls',box(23.95,.0,31.5,.45),-.8,4.0,'rubble');add('SiteWalls',1,'Coping',box(23.95,-.06,31.6,.51),4.0,4.12,'limestone')
# ---- mouldings ---------------------------------------------------------------
fo=lambda w,i:FOOT[i].intersection(reg(i)[w]).buffer(.05,join_style=2).buffer(-.05,join_style=2)
def band(w,f,k,base,d,z0,z1,mat,cut=None):
    g=base.buffer(d,join_style=2).difference(base.buffer(-.02,join_style=2))
    if cut is not None: g=g.difference(cut)
    add(w,f,k,g,z0,z1,mat)
M2,M3=fo('MainHouse',2),fo('MainHouse',3)
o_ew=unary_union([fo('EastWing',2),fo('WestWing',3)]).buffer(.02,join_style=2)
porch=box(9.9,-3,13.9,.4)
_nw0=0
_nw=box(-9,-9,.6,60).union(box(-9,22.9,60,60));pass;pass;band('MainHouse',2,'Trim',M2,.12,4.02,4.15,'limestone',o_ew.union(porch).union(box(4,23.2,13,27)))
# plinth zone, cut round the lower-floor windows
_s,_h=WIN[('MainHouse',1)];_wq=unary_union([Polygon([w_['a'],w_['b'],w_['bi'],w_['ai']]).convex_hull.buffer(.2,join_style=2) for w_ in WINS if w_['wing']=='MainHouse' and w_['floor']==1 and w_['ext']]+[Polygon()])
for za,zb,cu in ((-.4,_s,Polygon()),(_s,_h,_wq),(_h,4.02,Polygon())):
    band('MainHouse',2,'Trim',M2,.07,za,zb,'plinth',o_ew.union(porch).union(box(4,23.2,13,27)).union(box(.6,-9,60,22.9)).union(cu));band('MainHouse',2,'Trim',M2,.07,za,zb,'render',o_ew.union(porch).union(_nw).union(cu))
E2=fo('EastWing',2)
for d,a,b in ((.1,11.95,12.12),(.2,12.12,12.3),(.42,12.3,12.48),(.55,12.48,12.62)): band('MainHouse','Roof','Cornice',M3,d,a,b,'limestone',o_ew.difference(E2))
low=fo('WestWing',3).union(M3).buffer(.02)
for d,a,b in ((.12,8.1,8.3),(.3,8.3,8.46),(.4,8.46,8.6)): band('EastWing','Roof','Cornice',E2,d,a,b,'limestone',low)
W3=fo('WestWing',3)
for d,a,b in ((.12,10.35,10.55),(.32,10.55,10.8)): band('WestWing','Roof','Cornice',W3,d,a,b,'limestone',M3.buffer(.02))
Y2=fo('MiddleYard',2);band('MiddleYard','Roof','Cornice',Y2,.22,5.95,6.12,'limestone',W3.buffer(.05))
# ---- roofs: closed polyhedra --------------------------------------------------
RF=[]
def roof(w,name,V,Fc,mat='slate'): RF.append(dict(wing=w,name=name,v=[[round(c,4) for c in v] for v in V],f=Fc,mat=mat))
def hip(w,name,x0,y0,x1,y1,z,h,ins=None,gable=(0,0),ov=.35):
    """ridge along long axis. gable=(start,end) flags"""
    x0-=ov;y0-=ov;x1+=ov;y1+=ov;lx=x1-x0;ly=y1-y0;sw=ly>lx
    if sw: s=lx/2
    else: s=ly/2
    i0=.0 if gable[0] else (ins or s);i1=.0 if gable[1] else (ins or s)
    if sw: R=[(x0+s,y0+i0),(x0+s,y1-i1)];V=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)];Fc=[[3,2,1,0],[0,1,4],[1,2,5,4],[2,3,5],[3,0,4,5]]
    else: R=[(x0+i0,y0+s),(x1-i1,y0+s)];V=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)];Fc=[[3,2,1,0],[0,1,5,4],[1,2,5],[2,3,4,5],[3,0,4]]
    V+=[(R[0][0],R[0][1],z+h),(R[1][0],R[1][1],z+h)];roof(w,name,V,Fc)
def ringroof(w,name,x0,y0,x1,y1,z,rx0,ry0,rx1,ry1,zr,wx0,wy0,wx1,wy1,zw,ov=.45,wellmat='lead'):
    x0-=ov;y0-=ov;x1+=ov;y1+=ov
    L=lambda a,b,c,d,zz:[(a,b,zz),(c,b,zz),(c,d,zz),(a,d,zz)]
    V=L(x0,y0,x1,y1,z)+L(rx0,ry0,rx1,ry1,zr)+L(wx0,wy0,wx1,wy1,zw)
    Fc=[[3,2,1,0]]
    for k in range(4):
        n=(k+1)%4;Fc+=[[k,n,4+n,4+k],[4+k,4+n,8+n,8+k]]
    Fc+=[[8,9,10,11]];roof(w,name,V,Fc)
b=M3.intersection(box(-.6,-.5,24.4,6)).bounds
ringroof('MainHouse','Main hipped roof',0,0,23.82,23.62,12.62,2.9,4.0,20.6,19.6,15.15,3.7,7.4,14.4,16.4,12.95)
def cone(w,name,outline,apex,z,ov=.45):
    p=outline.buffer(ov,join_style=2) if ov else outline;c=[(x,y,z) for x,y in list(p.exterior.coords)[:-1]]
    if not p.exterior.is_ccw: c=c[::-1]
    n=len(c);roof(w,name,c+[apex],[list(range(n))[::-1]]+[[k,(k+1)%n,n] for k in range(n)])
simp=lambda g:max(polys(g.simplify(.04)),key=lambda p:p.area)
cone('MainHouse','West bow roof',simp(M3.intersection(box(-5,5,.6,18.6))),(2.9,11.75,15.45),12.62);cone('MainHouse','East bow roof',simp(M3.intersection(box(23.2,5,29,18.6))),(20.8,11.75,15.45),12.62)
wb=W3.bounds;ringroof('WestWing','West Wing hipped roof',wb[0],wb[1],min(wb[2],4.1),wb[3],10.8,wb[0]+3.0,wb[1]+3.2,4.0-3.0,wb[3]-3.2,12.9,wb[0]+4.6,wb[1]+4.8,4.0-4.6,wb[3]-4.8,12.0,.32)
ex0=P(2,1648,0)[0];exm=P(2,1788,0)[0];ex1=P(2,1972,0)[0];eyN=Y(624);eyn=Y(662);eyS=23.75
hip('EastWing','East Wing stair-hall roof',ex0,eyS+2.4,exm+.6,eyn,8.6,2.3,ov=.3);hip('EastWing','East Wing main roof',exm,eyS,ex1,eyN,8.6,2.5,ov=.38)
cone('EastWing','East bay roof',simp(E2.intersection(box(ex1-.3,25,30,34.6))),(ex1-2.8,Y(945),11.45),8.6,.38);cone('EastWing','North bay roof',simp(E2.intersection(box(14,eyN-.3,30,50))),((exm+ex1)/2,eyN-2.8,11.45),8.6,.38)
add('EastWing','Roof','FlatRoof',box(4.0,23.66,11.7,26.7),8.35,8.55,'lead','Link roof')
yb=Y2.bounds;xW0,xW1=yb[0],P(2,341,0)[0];xE0,xE1=P(2,912,0)[0],-9.66;yS,yN=Y(888),Y(28);yr=Y(697)
rh=2.05
hip('MiddleYard','West range roof',xW0,yS,xW1,yN,6.12,rh,gable=(1,1),ov=.25);hip('MiddleYard','East range roof',xE0,yS,xE1,yN,6.12,rh,gable=(1,1),ov=.25)
def cross(w,name,x0,x1,y0,y1,z,h,ov=.25): # ridge E-W dying into flanking ridges
    y0-=ov;y1+=ov;m=(y0+y1)/2;V=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),(x0-3.4,m,z+h),(x1+3.4,m,z+h)]
    roof(w,name,V,[[3,2,1,0],[0,1,5,4],[1,2,5],[2,3,4,5],[3,0,4]])
cross('MiddleYard','South range roof',xW1,xE0,yS,yr,6.12,rh-.02)
# outer yard: extents straight from sheet-1 raster coordinates
def f1b(a,b,c,d): p=F1(a,b);q=F1(c,d);return min(p[0],q[0]),min(p[1],q[1]),max(p[0],q[0]),max(p[1],q[1])
CELL=.7
s=f1b(1060,672,1636,761);w_=f1b(1668,655,1754,913);n1=f1b(1525,975,1754,1038);n2=f1b(1300,975,1525,1038)
for k,(a,b,ev,ri) in enumerate(OYS): hip('OuterYard','South range roof '+'WCE'[k],max(a,s[0]-1.6)+(.2 if k else 0),s[1],b-.2,s[3],ev,ri,gable=(1,1),ov=.2)
for k in(0,1): RF[-1]['v'][k]=(*RF[-1]['v'][k][:2],OYSE)
hip('OuterYard','West range roof',w_[0],w_[1],w_[2],w_[3],3.0,1.95,gable=(1,1),ov=.2)
hip('OuterYard','North low roof',n1[0],n1[1],_up.bounds[0]-.2,n1[3],3.0,1.5,gable=(1,1),ov=.2);hip('OuterYard','Yard house roof',*_up.bounds,5.3,1.7,gable=(1,0),ov=.25)
# gables get stone pediment panels
for x0,x1 in ((xW0,xW1),(xE0,xE1)):
    for y,n in ((yS,-1),(yN,1)):
        RF.append(dict(wing='MiddleYard',name='Pediment',gable=True,mat='ashlar',x0=x0-.05,x1=x1+.05,y=y+n*.27,n=n,z=6.12,h=rh-.12))
# south pediment on main front
RF.append(dict(wing='MainHouse',name='South pediment',gable=True,mat='render',x0=5.35,x1=18.45,y=-.12,n=-1,z=12.62,h=2.45,raking=True,shield=True))
roof('MainHouse','South pediment roof',[(5.1,-.05,12.62),(18.7,-.05,12.62),(18.7,4,12.62),(5.1,4,12.62),(11.9,-.05,15.05),(11.9,4.0,15.0)],[[3,2,1,0],[0,1,4],[1,2,5,4],[2,3,5],[3,0,4,5]])
# ---- chimneys ------------------------------------------------------------------
CH=[]
def ch(w,x,y,lx,ly,z0,z1,pots): CH.append(dict(wing=w,x=x,y=y,lx=lx,ly=ly,z0=z0,z1=z1,pots=pots))
for x in (3.85,19.0): ch('MainHouse',x,7.95,3.1,.95,12.7,16.8,6);ch('MainHouse',x,15.95,3.1,.95,12.7,16.0,6)
for x in (6.6,17.4): ch('MainHouse',x,23.0,3.1,.95,12.3,15.3,0)
for x,y,a,b in ((-4.6,37.6,2.9,1.0),(-3.9,33.2,1.0,2.6),(-1.6,31.0,1.0,2.6),(-4.4,26.2,2.4,.9)): ch('WestWing',x,y,a,b,11.5,14.6,0)
for y in (31.6,34.6): ch('EastWing',exm+.3,y,.8,1.5,9.2,13.4,0)
def p3r(px,py): from_=(px*72/110,py*72/110);return (from_[0]-873.7)/(8.965*1.0262),(594.2-from_[1])/(8.965*1.0262)
for px,py in ((749,8),(749,149),(749,312),(1146,8),(1146,149),(1146,312)): x,y=p3r(px,py);ch('MiddleYard',x,min(y,yN-.5),1.25,.75,7.4,9.7,2)
for px in (796,949,1099): x,y=p3r(px,403);ch('MiddleYard',x,(yS+yr)/2,.8,1.25,7.4,9.7,2)
for x in (-73.3,-56.5): ch('OuterYard',x,(s[1]+s[3])/2,.6,.6,5.8,8.1,0)       # one thin stack on each coped gable
for px,z0,z1 in ((168,3.9,5.6),(257,6.0,8.4),(411,6.0,8.4)): x,y=p3r(px,37);ch('OuterYard',x,(n1[1]+n1[3])/2,.75,1.1,z0,z1,2)
# ---- porticoes ------------------------------------------------------------------
PO=dict(south=dict(x=11.88,w=4.0,y=0,d=1.75,z0=G_S+.6,zc=6.85,cols=[10.62,13.14],apex=8.45))
nc=[F1(x,776) for x in (114,124,167,178)];PO['north']=dict(cols=[list(c) for c in nc],yb=F1(0,742)[1],z0=-.7,zc=3.0,ztop=3.5,zbal=4.4)
colm=[list(P(2,1511,1521)),list(P(2,1511,1653))]
# ---- free-standing site walls ------------------------------------------------------
built=unary_union([FOOT[1].intersection(r) for r in reg(1).values()]+[r for k,r in reg(1).items() if k in('MainHouse',)])
site=WALL[1].difference(built.buffer(.05)).difference(_gate).intersection(box(-99,-1,30,70))
for p in polys(site.buffer(-.04).buffer(.04)):
    if p.area<.25 or p.distance(_tp)<.05: continue            # the tunnel's own walls are below the lawn: detail_stone
    c=p.representative_point();y=c.y
    if y<31.2 and c.x<-9: continue                         # walls of the sunken area south of the Middle Yard: read from the plan in broken pieces
    if y<1.2: continue                                   # ashlar walls by detail_stone
    if 3.9<c.x<12 and 25<y<38: [add('EastWing',1,'Walls',r,LG,3.2) for r in polys(p.intersection(box(11.25,25,12,39.8)))];continue      # the piers between the East Wing's court windows, set back .15 when the wing was shifted to the scan: the wall's own stone, not a rubble facing
    elif c.x>-9.7 and y>36 : continue                      # curved screen wall by detail_stone
    elif 63<y<64 and -39<c.x<-17: continue                 # yard gate wall by detail_stone
    else: z0,z1,m=-1.2,2.6,'rubble'
    add('SiteWalls',1,'Walls',p,z0,z1,m)
    if m=='mossy': add('SiteWalls',1,'Coping',p.buffer(.08,join_style=2),z1,z1+.18,'limestone')
# sunken area along the Middle Yard's south wall and the yard corridor's windows, floor plan 1: 1.5 m wide inside its retaining wall, two cross walls under the garden door's bridge
STRIP=1.0      # the ground between the garden's retaining wall and this sunken area; land.py must agree (its strip y 26 to 30)
_ar=unary_union([box(-17.28,26.13,-12.40,30.80),box(-45.79,29.15,-17.28,30.80)]).difference(unary_union(list(FOOT[1].geoms) if hasattr(FOOT[1],'geoms') else [FOOT[1]]))
_aw=_ar.buffer(.5,join_style=2).difference(_ar).difference(FOOT[1]).intersection(box(-46.40,25.6,-12.40,30.40))
add('SiteWalls',1,'Floors',_ar,YD-.17,YD-.07,'cobble');add('SiteWalls',1,'Walls',_aw,YD-.17,STRIP+.05,'rubble');add('SiteWalls',1,'Coping',_aw,STRIP+.05,STRIP+.15,'limestone')      # EST: top just over the strip
for x in (-29.19,-26.94): add('SiteWalls',1,'Walls',box(x,29.15,x+.29,30.62),YD-.17,1.0,'rubble');add('SiteWalls',1,'Walls',box(x,26.15,x+.29,28.65),-.5,1.0,'rubble')      # the way from the garden door to the lawn crosses the sunk strip, where the plan leaves out a tunnel window
add('SiteWalls',1,'Paving',box(-28.90,26.13,-26.94,26.48),.8,1.22,'limestone')      # a step up on to the tunnel's roof, .44 above the way
add('SiteWalls',1,'Walls',box(-46.40,26.15,-45.79,28.65),-.5,STRIP+.05,'rubble');add('SiteWalls',1,'Coping',box(-46.40,26.15,-45.79,28.65),STRIP+.05,STRIP+.15,'limestone')      # west end of the strip, floor plan 1
_ar=unary_union([_ar.buffer(.35,join_style=2).intersection(box(-46.3,26.0,-12.3,31.1)),_aw.buffer(-.12)])      # the cut in the ground runs into the walls
# ---- porticoes, bridge, garden steps ----------------------------------------------
CY=[]
def cyl(w,x,y,r,z0,z1,mat='limestone',r1=None): CY.append(dict(wing=w,x=round(x,3),y=round(y,3),r=r,r1=r1 or r,z0=z0,z1=z1,mat=mat))
add('WestWing',1,'CeilingSlab',box(-12.28,30.38,-9.62,31.0),3.2,3.3)      # strip between the corridor's lean-to roof and the yard range's upper floor
def column(w,x,y,r,z0,z1): add(w,'Portico','Portico',box(x-r*1.35,y-r*1.35,x+r*1.35,y+r*1.35),z0,z0+.16,'limestone');cyl(w,x,y,r*1.2,z0+.16,z0+.28);cyl(w,x,y,r,z0+.28,z1-.3,r1=r*.84);cyl(w,x,y,r*1.12,z1-.3,z1-.16);add(w,'Portico','Portico',box(x-r*1.3,y-r*1.3,x+r*1.3,y+r*1.3),z1-.16,z1,'limestone')
for k in range(5): e=.32*(4-k);add('MainHouse','Portico','Portico',box(10.0-e,-1.95-e,13.76+e,.0),G_S-.3 if k==0 else G_S+.15*k,G_S+.15*(k+1),'limestone')
for x in (10.55,13.21): column('MainHouse',x,-1.45,.21,3.5,6.75);add('MainHouse','Portico','Portico',box(x-.2,-.16,x+.2,0),3.5,6.75,'limestone')
add('MainHouse','Portico','Portico',box(10.25,-1.75,13.51,0),6.75,7.2,'limestone');add('MainHouse','Portico','Portico',box(10.0,-2.0,13.76,0),7.2,7.36,'limestone')
RF.append(dict(wing='MainHouse',name='Portico pediment',gable=True,mat='limestone',x0=10.1,x1=13.66,y=-1.85,n=-1,z=7.36,h=.95,raking=True))
roof('MainHouse','Portico roof',[(10.0,-1.7,7.36),(13.76,-1.7,7.36),(13.76,0,7.36),(10.0,0,7.36),(11.88,-1.7,8.42),(11.88,0,8.42)],[[3,2,1,0],[0,1,4],[1,2,5,4],[2,3,5],[3,0,4,5]],'lead')
nx0,nx1=min(c[0] for c in nc),max(c[0] for c in nc);ny=nc[0][1];nb=F1(0,744)[1]
for c in nc: column('EastWing',c[0],c[1],.24,-.7,3.0)
flight('SiteWalls',1,(-4.85,21.78),(-8.42,21.78),2.45,0,2.35,13,'West Wing garden steps')      # both plans: east to west beside the south wall, from the sunken place at the garden door up to the lawn; wall and piers: detail_stone.gsteps
for k in range(6): e=.3*(5-k);add('EastWing','Portico','Portico',box((nx0+nx1)/2-1.55,ny-1.2,(nx0+nx1)/2+1.55,ny+.35+e),-1.6-.15*(k==0) + .15*k,-1.6+.15*(k+1),'granite')
add('EastWing','Portico','Portico',box(nx0-.4,nb-.6,nx1+.4,ny+.36),-1.9,-.7,'granite')
add('EastWing','Portico','Portico',box(nx0-.32,nb-.5,nx1+.32,ny+.3),3.0,3.42,'limestone');add('EastWing','Portico','Portico',box(nx0-.55,nb-.5,nx1+.55,ny+.52),3.42,3.6,'limestone')
pb=box(nx0-.35,nb-.3,nx1+.35,ny+.32);add('EastWing','Portico','Portico',pb.difference(box(nx0-.05,nb-1,nx1+.05,ny+.02)),3.6,4.45,'limestone');add('EastWing','Portico','Portico',pb.buffer(.07,join_style=2).difference(box(nx0-.12,nb-1,nx1+.12,ny-.05)),4.45,4.58,'limestone')
br=PB(2,609,888,652,1010);None and flight('SiteWalls',1,(br.centroid.x,br.bounds[1]),(br.centroid.x,br.bounds[1]-1.8),br.bounds[2]-br.bounds[0],3.28,2.4,6,'Garden steps')
for c in colm: cyl('MainHouse',c[0],c[1],.23,3.7,7.5,'white');add('MainHouse',2,'Joinery',box(c[0]-.32,c[1]-.32,c[0]+.32,c[1]+.32),3.5,3.72,'white');add('MainHouse',2,'Joinery',box(c[0]-.32,c[1]-.32,c[0]+.32,c[1]+.32),7.5,7.66,'white')
xb=colm[0][0];ya,yb_=sorted((colm[0][1],colm[1][1]));add('MainHouse',2,'Joinery',box(xb-.27,ya-1.0,xb+.27,yb_+1.0),7.66,8.1,'white')
# dome drum + skirtings and ceiling cornices
dc=P(3,540,795);dr=Point(dc);add('MainHouse','Roof','Dome',dr.buffer(2.42,32).difference(dr.buffer(2.3,32)),12.1,13.25,'white')
dq={i:unary_union([Polygon(o['quad']).buffer(.13,join_style=2) for o in PL[i]['ops'] if o['kind'] in('door','extdoor','cased','fire') or (o['kind']=='intwindow')]) for i in PL}
dq[1]=unary_union([Polygon(_ew_new_door_quad if o['kind']=='extdoor' and np.hypot(o['c'][0]-25.566,o['c'][1]-28.591)<.1 else o['quad']).buffer(.13,join_style=2) for o in PL[1]['ops'] if o['kind'] in('door','extdoor','cased','fire') or (o['kind']=='intwindow')])
_low=lambda z:unary_union([Polygon(e['ext'],e['holes']).buffer(0) for e in EL if e['kind']=='Walls' and e['wing']!='SiteWalls' and e['z0']<z+.05<e['z1']])
_lw={z:_low(z) for z in {r['z0'] for r in ROOMS}}
# owner, 2027-01-02, "floorboards not attached to walls": the room outlines come from the plan, 2 cm inside the wall as drawn, while the walls were since moved, straightened and squared; skirtings set out from the outline
# stood up to .15 m clear of the wall. The yard range's rooms are now the space between the walls as built, and its skirtings a strip along those walls. (The other wings' are done so by joinery_prep.py; survey/check_skirting.py)
_well={'MY-L2-u04':box(-28.5,32.,-27.3,35.5),'MY-L2-u07':box(-12.8,45.6,-10.3,48.5),'MY-ST03':box(-45.8,45.8,-43.45,48.6)}      # one room each with the well of its stair
_my=[r for r in ROOMS if r['wing']=='MiddleYard' and r['floor']==2];_yf=FOOT[2].intersection(reg(2)['MiddleYard']);_ov=unary_union([Polygon(r['poly'],r['holes']).buffer(0) for r in _my])
for r in _my:
    p=Polygon(r['poly'],r['holes']).buffer(0);g=p.buffer(.25,join_style=2).intersection(_yf).difference(_ov.difference(p)).union(_well.get(r['code'],Polygon())).difference(_lw[r['z0']].union(OPQ[('MiddleYard',2)]).buffer(.0005,join_style=2))
    g=max(polys(g.buffer(-.02,join_style=2).buffer(.02,join_style=2)),key=lambda q:q.intersection(p).area).simplify(.002);r.update(poly=ring(g),holes=hol(g),area=round(g.area,2),c=r['c'] if g.contains(Point(r['c'])) else list(g.representative_point().coords[0]))
for r in ROOMS:
    if r['wing'] in('OuterYard',) or (r['wing']=='MiddleYard' and r['floor']==1): continue
    p=Polygon(r['poly'],r['holes']).buffer(0).buffer(-.01);i=r['floor'];hh=.24 if r['wing']=='MainHouse' and i==2 else .16
    hx=HOLES.get((r['wing'],i),Polygon()).buffer(.02)
    if r['wing']=='MiddleYard': _sk=p.buffer(.01,join_style=2).intersection(_lw[r['z0']].buffer(.025,join_style=2)).difference(OPQ[(r['wing'],i)].buffer(.01))
    else: _sk=p.difference(p.buffer(-.025,join_style=2));_sk=_sk.difference(dq[i]).difference(_sk.difference(_lw[r['z0']].buffer(.15)).buffer(.13))      # a skirting needs a wall behind it: dq has the plans' positions, and the shifted wings' openings stand elsewhere
    add(r['wing'],i,'Joinery',_sk.difference(hx),r['z0'],r['z0']+hh,'white')
    if r['wing'] in('MainHouse','EastWing') and i>1 and r['area']>9 or (r['wing']=='EastWing' and r['area']>30):
        cz=r['z1'];hu=HOLES.get((r['wing'],i+1),Polygon()).buffer(.02)
        for d,a,b in ((.07,.3,.2),(.14,.2,.1),(.22,.1,0)): add(r['wing'],i,'Joinery',p.difference(p.buffer(-d,join_style=2)).difference(hu),cz-a,cz-b,'white')
from shapely.strtree import STRtree
import detail_stairhall;detail_stairhall.patch_model(globals())   # stairhall: hall box, openings, records
def cells(g):
    out=[]
    for p in polys(g):
        x0,y0,x1,y1=p.bounds
        for a in np.arange(math.floor(x0/.7)*.7,x1,.7):
            strip=p.intersection(box(a,y0-1,a+.7,y1+1))
            for q in polys(strip):
                for b in np.arange(math.floor(q.bounds[1]/.7)*.7,q.bounds[3],.7):
                    for r in polys(q.intersection(box(a,b,a+.7,b+.7))):
                        st=[r]
                        while st:
                            t=st.pop()
                            if t.interiors and t.area>.02:
                                c=t.interiors[0].centroid.x;X0,Y0_,X1,Y1_=t.bounds;st+=polys(t.intersection(box(X0-1,Y0_-1,c,Y1_+1)))+polys(t.intersection(box(c,Y0_-1,X1+1,Y1_+1)))
                            elif t.area>.0008: out.append(ring(Polygon(t.exterior).simplify(.001)))
    return out
_w={}
for e in EL:
    if e['kind']=='Walls' and e['wing']!='SiteWalls': _w.setdefault((e['wing'],e['floor']),[]).append((e['z0'],e['z1'],Polygon(e['ext'],e['holes']).buffer(0)))
_u={}
for k,v in _w.items():
    zf,zc=LV[k[0]][k[1]];_u[k]=(unary_union([p for a,b,p in v if a<=zf+.01]),unary_union([p for a,b,p in v if b>=zc-sl(*k)-.01]))
for e in EL:
    if e['kind'] in('FloorSlab','CeilingSlab'):
        g=Polygon(e['ext'],e['holes']).buffer(0);w,f=e['wing'],e['floor']
        if e['kind']=='FloorSlab': e['top']=cells(g.difference(_u[(w,f)][0]))
        below=(w,f-1) if e['kind']=='FloorSlab' else (w,f)
        e['bot']=cells(g.difference(_u[below][1])) if below in _u else []

for e in EL:
    pass
DOORS.append(dict(wing='EastWing',floor=1,name='EastWing-L1-north-door',a=[20.86,42.65],b=[19.24,42.65],ai=[20.86,42.25],bi=[19.24,42.25],out=[0.,1.],z0=-.93,z1=1.70,ext=True,dbl=True,arcs=2,wide=False,fan=False))      # north doorway: leaves and frame by joinery, doorcase and overlight by detail_stone
_core=unary_union([Polygon(e['ext'],e['holes']).buffer(.02) for e in [dict(ext=ring(p),holes=hol(p)) for w in LV for p in polys(FOOT[2].intersection(reg(2)[w]))]]).buffer(-.25)
# nothing solid between an outside window and the room it lights: slivers of wall, or a partition drawn into the recess (checked by survey/check_windows_wall_behind.py)
for v in WINS:
    if not v.get('ext') or v.get('dummy'): continue
    A_,B_,I_,J_=(np.array(v[k],float) for k in('a','b','ai','bi'));o_=np.array(v['out'],float);o_/=np.hypot(*o_);c_=(A_+B_)/2;zm=(v['z0']+v['z1'])/2
    r_=[LineString([c_-o_*.02,c_-o_*1.3]).intersection(Polygon(r['poly'],r['holes']).buffer(0)) for r in ROOMS if r['floor']==v['floor']];t=[Point(c_).distance(g) for g in r_ if not g.is_empty]
    if not t or not .05<min(t)<1.2: continue
    k_=min(t)+.01;L_=LineString([c_-o_*.02,c_-o_*(k_-.02)])
    if any(e['kind']=='Walls' and e['z0']<zm<e['z1'] and L_.intersection(Polygon(e['ext'],e['holes']).buffer(0)).length>1e-3 for e in EL):
        q_=Polygon([A_+(I_-A_)*.05,B_+(J_-B_)*.05,J_-o_*max(0,k_-(c_-(I_+J_)/2)@o_),I_-o_*max(0,k_-(c_-(I_+J_)/2)@o_)]).buffer(0);ok_=lambda e:e['z0']<zm<e['z1'];n_=[e for e in EL if e['kind']=='Walls' and ok_(e) and Polygon(e['ext'],e['holes']).buffer(0).intersection(q_).area>1e-3]
        full=unary_union([Polygon([A_,B_,J_,I_]).buffer(0)]+[Polygon(e['ext'],e['holes']).buffer(0).intersection(q_) for e in n_]).convex_hull;zb,zt_=min(e['z0'] for e in n_),max(e['z1'] for e in n_);cutw(q_,ok_)
        for lo,hi in((zb,v['z0']),(v['z1'],zt_)):            # solid wall below the sill and above the head, as deep as the wall beside it
            for p in polys(full.difference(unary_union([Polygon(e['ext'],e['holes']).buffer(0) for e in EL if e['kind']=='Walls' and e['z0']<(lo+hi)/2<e['z1']]).buffer(.0005,join_style=2))): add(v['wing'],v['floor'],'Walls',p.buffer(.0005,join_style=2),lo,hi)
        print('cleared behind',v['name'],round(min(t),2))
# slots under 3 cm between a wall and the piece over or under an opening beside it are faults of the drawing: closed, from the higher of their two heads up, and up to the lower of two sills
for (w,i) in sorted({(e['wing'],e['floor']) for e in EL if e['kind']=='Walls' and e['wing'] in LV}):
    zf,zt=LV[w][i][0],LV[w][i][1]-sl(w,i);A_=[(e['z0'],e['z1'],Polygon(e['ext'],e['holes']).buffer(0)) for e in EL if e['kind']=='Walls' and (e['wing'],e['floor'])==(w,i)]
    for up_ in(1,0):
        L_=[q_ for q_ in A_ if abs(q_[up_]-(zt if up_ else zf))<.01];S_=unary_union([q_[2] for q_ in L_]);g_=S_.buffer(.015,join_style=2).buffer(-.015,join_style=2).difference(S_.buffer(1e-4))
        for p in getattr(g_,'geoms',[g_]):
            if p.geom_type!='Polygon' or p.area<4e-5 or p.area/p.length<4e-4: continue
            p=p.buffer(2e-4,join_style=2);t=[q_[1-up_] for q_ in L_ if q_[2].distance(p)<.001]
            if len(ring(p))>2 and t and (up_ or min(t)<zt-.01): EL.append(dict(wing=w,floor=i,kind='Walls',ext=ring(p),holes=[],z0=max(t) if up_ else zf,z1=round(zt if up_ else min(t),4),mat=None,name='closed slot'))
# the walls beside the yard steps go down to the corridor's floor, not only to the yard's
_h=HOLES.get(('MiddleYard',1),Polygon()).intersection(box(-12.7,36.5,-9.4,38.7));_low=unary_union([Polygon(e['ext'],e['holes']).buffer(0) for e in EL if e['kind']=='Walls' and e['z0']<-.5])
for p in polys(unary_union([Polygon(e['ext'],e['holes']).buffer(0) for e in EL if e['wing']=='MiddleYard' and e['floor']==1 and e['kind']=='Walls' and abs(e['z0']-YD)<1e-6]).intersection(_h.buffer(.4,join_style=2)).difference(_low.buffer(.001))): add('MiddleYard',1,'Walls',p,LG,YD)
# rounding can fold a corner onto its neighbour: split such outlines at the fold
EL[:]=[x for e in EL for x in ([e] if Polygon(e['ext'],e['holes']).is_valid else [dict(e,ext=ring(p),holes=hol(p)) for p in polys(Polygon(e['ext'],e['holes']).buffer(0))])]
json.dump(dict(rails=RAILS,bows=BOWC,core=[q for p in polys(_core) for q in [ring(p)]+hol(p)],elements=EL,windows=WINS,doors=DOORS,stairs=ST,roofs=RF,cylinders=CY,chimneys=CH,portico=PO,tunnel=TUN,ground=dict(courts=dict(inner=YARD,middle=round(YD-.03,3),outer=-.10),lawn=2.2,buried=[ring(_tp.buffer(.3,join_style=2).intersection(box(-60,20,-12.24,37.2)).union(box(TUN['x0'],37,TUN['x1'],37.55)))]),intcols=colm,rooms=ROOMS,foot={w+str(i):[dict(ext=ring(p),holes=hol(p)) for p in polys(FOOT[i].intersection(reg(i)[w]))] for i in (1,2,3) for w in reg(i)}|{'SiteWalls1':[dict(ext=ring(box(-12.355,23.75,-12.2,25.07)),holes=[])]+[dict(ext=ring(p),holes=hol(p)) for p in polys(_ar)]},levels={k:{str(a):b for a,b in v.items()} for k,v in LV.items()},dome=dict(c=list(P(3,540,795)),r=2.3,z=12.7)),open(f'{H}/model.json','w'))
import collections;print(len(EL),'solids',len(WINS),'windows',len(DOORS),'doors',len(ROOMS),'rooms');print({k:round(sum(r['area'] for r in ROOMS if r['wing']==k)) for k in LV});print('EW x',ex0,exm,ex1,'N',eyn,eyN,'MY',yb,xW1,xE0,yr,'OY',s,w_,n1,n2)

#STONE
