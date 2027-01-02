"""Terrain heights, land-cover map, tree list in the house frame."""
import sys;sys.path.insert(0,'work');sys.argv=['x','none']
import numpy as np,json,math,cv2;from PIL import Image;from tiles import xy;from pyproj import Transformer
from scipy.ndimage import gaussian_filter as G,map_coordinates as MC,distance_transform_edt as EDT,maximum_filter
from shapely.geometry import Polygon,LineString,Point,box;from shapely.ops import unary_union
C=(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/')
t0=Transformer.from_crs(4326,2157,always_xy=True);t1=Transformer.from_crs(2157,4326,always_xy=True)
A=math.radians(-18.7);O=(701281.8,668154.2);c,s=math.cos(A),math.sin(A)
def ll2h(lon,lat): E,N=t0.transform(lon,lat);e,n=np.asarray(E)-O[0],np.asarray(N)-O[1];return e*c+n*s,-e*s+n*c
def h2ll(x,y): x,y=np.asarray(x,float),np.asarray(y,float);return t1.transform(O[0]+x*c-y*s,O[1]+x*s+y*c)
def tilepx(lon,lat,z): n=2.0**z;return (lon+180)/360*n*256,(1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n*256
def px2h(px,py,ox,oy,z):
    n=2.0**z;X=(ox*256+np.asarray(px,float))/256/n;Y=(oy*256+np.asarray(py,float))/256/n
    return ll2h(X*360-180,np.degrees(np.arctan(np.sinh(math.pi*(1-2*Y)))))
def dem(f,ox,oy,z,x,y,blur=0):
    a=np.asarray(Image.open(C+f)).astype(float);h=a[...,0]*256+a[...,1]+a[...,2]/256-32768;h=G(h,blur) if blur else h
    px,py=tilepx(*h2ll(x,y),z);return MC(h,[py-oy*256-.5,px-ox*256-.5],order=1,mode='nearest')
X0,Y0,X1,Y1=-820,-960,680,540;N=4096;R=(X1-X0)/N       # cover map
def P(pts): return np.int32([[(x-X0)/R*16,(Y1-y)/R*16] for x,y in pts])
def fill(m,pts,v,holes=()): cv2.fillPoly(m,[P(pts)]+[P(h) for h in holes],v,lineType=cv2.LINE_AA,shift=4)
# --- drives traced by eye from the aerials, px in the z19 mosaic. estate.py measures its sharp edges and wheel tracks from the same lines
q19=lambda pts:list(zip(*px2h([a for a,_ in pts],[b for _,b in pts],252674,171375,19)))
DRIVE=q19([(1030,1055),(1060,1120),(1090,1170),(1130,1198),(1190,1190),(1230,1160),(1290,1150),(1325,1110),(1345,1050),(1352,960),(1365,900),(1385,850),(1370,800),(1330,765),(1290,745),(1250,700),(1180,660),(1060,610),(950,580),(800,530),(650,515),(650,530),(800,548),(950,600),(1060,630),(1170,670),(1215,710),(1225,790),(1260,820),(1310,850),(1345,905),(1340,960),(1335,1040),(1310,1095),(1270,1130),(1235,1115),(1090,1060)])
def chaikin(p,n=2):
    p=np.asarray(p,float)
    for _ in range(n): p=np.vstack([p[:1],np.column_stack([p[:-1]*.75+p[1:]*.25,p[:-1]*.25+p[1:]*.75]).reshape(-1,2),p[-1:]])
    return p
def samp(l,s): n=max(2,int(round(l.length/s))+1);return np.array([l.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,n)])
# the middle of the round drive, from the forecourt's east end to the north-west: the outline is 21 points up its outer side, the rest back along the inner one
side=lambda p,n=400:samp(LineString(p),LineString(p).length/n);o_,i_=side(chaikin(DRIVE[:21])),side(chaikin(DRIVE[21:]));MID=np.array([(p+i_[np.hypot(*(i_-p).T).argmin()])/2 for p in o_]);MID=np.column_stack([G(MID[:,k],6,mode='nearest') for k in(0,1)]);MID=MID[np.argmax(MID[:,0]>27):]
# The other lanes, house metres, +-1 where the z19 aerial shows gravel, +-5 under the trees (there from OpenStreetMap way 146734649). Each end lies on the lane it meets (owner, 2027-01-02: roads must not just stop):
# front drive to the gate; the round drive's way on through the wood, back to the front drive; the link past the turning place; the way to the walled garden's gate
LANES=[([(-3,-4),(-11.3,-5),(-29.6,-8.6),(-48,-11),(-61,-11.5),(-77,-8),(-92,-3),(-100,0),(-110,4.5),(-126,9.1),(-150,9.6),(-187,8),(-205,7),(-220,2),(-232,-6),(-241,-15),(-246,-30),(-247,-45),(-247.3,-57.5),(-252.5,-75.4),(-259.6,-88.4),(-268.6,-103),(-277.5,-115),(-286.4,-125),(-304.3,-137.9),(-322.1,-148.6)],3.4),
       ([tuple(MID[-1]),(-126,61.8),(-140,60.3),(-155,59),(-165,56),(-174,52),(-185,44),(-196,36),(-211,16),(-218,7),(-220.5,1)],3.4),
       ([(-174,51.6),(-166,51.3),(-159.5,48.5),(-154.5,42),(-149,35.5),(-140,31),(-130,25),(-118,16),(-107,7),(-98,-.9)],3.4),
       ([(-205,6.6),(-222,8.4),(-240,8.6),(-300,7.9),(-438.6,6.4)],3.)]
# the forecourt's round edge, traced from the rectified z19 aerial, +-.5
def _curve(p,n=8):
    p=np.array([2*np.array(p[0])-p[1],*p,2*np.array(p[-1])-p[-2]],float);t=np.linspace(0,1,n,endpoint=False)[:,None]
    return [tuple(q) for a,b,c_,d in zip(p,p[1:],p[2:],p[3:]) for q in .5*(2*b+(c_-a)*t+(2*a-5*b+4*c_-d)*t*t+(3*b-a-3*c_+d)*t**3)]+[tuple(p[-2])]
FORE=[(-5,0),(25.5,0),(30,-3)]+_curve([(30,-8.7),(27,-10.5),(25,-13.5),(22,-17),(19,-19.5),(15,-21.6),(11,-22.3),(7,-22),(3,-20.3),(0,-17.7),(-3,-14),(-6,-10.5),(-10,-8.8)])+[(-11,-4)]
GATEWAY=[(-90,54.75),(-98.5,54.75),(-104,54.5),(-111,57.5),(-114,63),(-105,65),(-98.5,59.25),(-90,59.25)]      # GATEWAY: the yard's gravel runs out through the west gateway to the drive, fly2_069_plan_yards
def _courts():
    """gravel courts, each with its real edge: a lane stops at it, and one that passes a court's mouth goes on along it (owner, 2027-01-02)"""
    D=Polygon(np.vstack([chaikin(DRIVE[:21]),chaikin(DRIVE[21:])])).buffer(0);way=unary_union([D]+[LineString(chaikin(p)).buffer(w/2) for p,w in LANES])
    fore=Polygon(FORE).buffer(0).union(D.intersection(box(-12.5,-30,31,.5)))
    north=unary_union([D.intersection(box(-10.5,41.5,60,80)),box(4,26.5,11.4,41),*[Polygon(p) for p in ([(5,40.5),(12,40.5),(12,39.6),(25,39.6),(28,47),(26,53),(4,56)],[(-9.6,41.5),(4.2,41.5),(11.5,41.2),(8,52),(3,66),(-5,71),(-10.5,71),(-10.5,62.5),(-9.6,62.5)])]])      # one sweep of gravel from the portico to the arch, NORTH_VIEW.jpg; and all of the inner yard (owner, 2027-01-02)
    gate=Polygon([(-31,64),(-25,64),(-24,72),(-31,72)]).difference(way);mouth=Polygon(GATEWAY).difference(way)
    return [[tuple(q) for q in (g if g.geom_type=='Polygon' else max(g.geoms,key=lambda h:h.area)).exterior.coords] for g in(fore,Polygon([(-91,43.5),(-46.4,43.5),(-46.4,59.4),(-91,59.4)]),mouth,north,gate,Polygon([(-7,5),(.5,5),(.5,23.3),(-7.4,23.3)]))]
COURTS=_courts()
WAYW={'path':1.6,'footway':1.6,'track':3,'service':3.4}
# --- the hill south of the forecourt: a steep bank at the gravel, then two grass steps, all following the round edge. Distances from fly2_069_plan_view_whole.jpg
# and the z19 aerial, +-1; heights by eye from SOUTH_VIEW.jpg, ext_grounds_front_southeast.jpg and the owner's window photo, +-.25
STEP_D=[0,1.6,5.5,8.3,12.5,15.3];STEP_H=[0,.45,.55,1.25,1.35,2.05]
def terraces(x,y):
    """distance from the gravel, height over it, how much the steps count here (they run out at both ends and into the open hill), 1 on a bank and 0 on the flat"""
    import shapely
    d=shapely.distance(shapely.points(x,y),Polygon(FORE));a=(np.degrees(np.arctan2(y+9,x-11))+90+180)%360-180      # from due south, east positive
    sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));w=sm((74-a)/22)*sm((a+84)/22)*(1-sm((d-STEP_D[-1])/12))
    i=np.clip(np.searchsorted(STEP_D,d,side='right')-1,0,4);t=np.clip((d-np.take(STEP_D,i))/np.take(np.diff(STEP_D),i),0,1);on=i%2==0
    h=np.take(STEP_H,i)+np.take(np.diff(STEP_H),i)*np.where(on,.5*t+.5*sm(t),t)      # a little rounding at foot and crest
    return d,h,w,np.where((d>0)&(d<STEP_D[-1])&on,w,0.)
RIM_X,RIM_Z=[-71,-62,-55,-40,-28,-15,-8],[5.25,5.15,4.8,4.2,3.75,3.15,2.87]
RIM=[(-66,-1,5.2),(-66.5,5,4.7),(-66.5,9,4.1),(-66,13,3.8),(-63,20,3.9),(-60,25,3.5),(-58,29,2.5)]
LAWN=[(-9,3),(-59,3),(-61.5,4),(-62.5,6),(-62.5,11),(-61,14),(-56.5,20),(-9,20)]
def grade_roads(z,gx,gy,fix,middle):
    """Smooth long profile for every lane and court on the 1 m grid, level across, and the ground beside eased to it (owner, 2027-01-02: "weird step here"). Runs before the courts and buildings are cut in."""
    import shapely
    X,Y=np.meshgrid(gx,gy);pt=shapely.points(X,Y);fore,_,mouth,north,gate,_=(Polygon(p) for p in COURTS)
    way=unary_union([LineString(MID).buffer(2.5)]+[LineString(chaikin(p)).buffer(w/2+.6) for p,w in LANES]+[g.buffer(.5) for g in(fore,mouth,north,gate)]).difference(box(-97,40,-46,59.6))
    on=shapely.covers(way,pt);pin=np.full(z.shape,np.nan);f=shapely.covers(fore,pt)&(X<26);pin[f]=np.interp(Y[f],[-15,-3,.5],[2.72,2.86,2.88]);pin[shapely.covers(north,pt)&~((X>30)&(Y<47))]=NORTH_COURT_LEVEL;pin[on&(Y>60)&(Y<66)&(X>-33)&(X<-23)]=middle
    r=np.where(np.isnan(pin),z,pin);a=G(on.astype(float),1.)+1e-9
    for _ in range(900): r=np.where(np.isnan(pin),np.where(on,G(r*on,1.)/a,z),pin)
    w=np.clip(np.minimum.reduce([X-gx[0],gx[-1]-X,Y-gy[0],gy[-1]-Y])/12,0,1);r=np.where(on,r*w+z*(1-w),z)      # the border keeps the outer grid's height
    free=~on&(shapely.distance(pt,way)<9)&(w>=1)&(np.isnan(fix)|(Y>63.5))
    for _ in range(400): r=np.where(free,G(r,1.),r)
    return r
# --- final terrain rule: ground under every building stays below its lowest floor
NORTH_COURT_LEVEL=-1.72
STRIP=1.0      # ground from the hedge (y 26) to the retaining wall south of the Middle Yard; model.py has the same STRIP
SLITS=0.       # owner, 2027-01-02: the tunnel's small windows look out on this strip, so it lies .3 under their sills (1 m under the old lawn: confirmed); only the way from the garden door crosses it at STRIP
def ground_of(M):
    """Court levels, garden lawn and rings of buried rooms, all from model.json["ground"]; without the key: courts -.10 as before, and the photographed lawn at 2.2 (a new default, not the old terrain)."""
    g=M.get('ground') or {};return {k:float(g.get('courts',{}).get(k,-.10)) for k in('inner','middle','outer')},float(g.get('lawn',2.2)),[Polygon(r) for r in g.get('buried',[])]

def finalise_terrain(M,z,gx,gy):
    import shapely
    from shapely.geometry import box
    from detail_stone import SW_

    def poly(ext,holes=()):
        return shapely.make_valid(Polygon(ext,holes))

    levels_,lawn,rings=ground_of(M)
    buried=shapely.make_valid(unary_union(rings)) if rings else Polygon()   # rooms under the lawn do not pull the ground down
    over=unary_union([box(-62,20,-46.6,37.25),box(-46.7,20,-17.5,29.05),box(-17.6,20,-12.6,25.2),box(-12.7,20,-7.4,22.8)])   # garden lawn held up to the laundry house, the retaining wall and the low lean-to (SW View.jpeg)

    # One entry per floor level of each wing: the ground is held below a building part's own lowest floor, not the wing's.
    buildings=[];rooms_at={}
    for w in M['levels']:
        out_=lambda ps:unary_union(ps).difference(buried)
        hidden=lambda p:buried.contains(p.representative_point())
        rs=[(p,r['z0']) for r in M['rooms'] if r['wing']==w for p in [poly(r['poly'],r.get('holes',[]))] if r['floor']==1 and not hidden(p)]
        sl=[(p,e['z1']) for e in M['elements'] if e['wing']==w and e['kind']=='FloorSlab' and e['floor']==1 for p in [poly(e['ext'],e.get('holes',[]))] if not hidden(p)]
        parts={}
        for p,h in rs+sl: parts.setdefault(round(h,3),[]).append(p)
        if not parts: continue
        parts={h:out_(ps) for h,ps in parts.items()}
        whole=out_([poly(f['ext'],f.get('holes',[])) for k,fs in M['foot'].items() if k[:-1]==w for f in fs]+list(parts.values()))
        main=max(parts,key=lambda h:parts[h].area)
        near={h:g.buffer(.65).intersection(whole) for h,g in parts.items()}      # .65: with the walls round it
        near[main]=near[main].union(whole.difference(unary_union(list(near.values()))))
        for h,g in near.items():
            buildings.append((w,g,h-.05,whole));rooms_at[len(buildings)-1]=out_([p for p,z0 in rs if round(z0,3)==h])
    allb=unary_union([b[1] for b in buildings])

    O=[tuple(p) for p in SW_['outer']]
    yards={
        'inner':box(3.9,25.9,11.9,40.9),   # stops under the screen wall, which stands on y 40.78-41.40
        'middle':box(-39.2,37.9,-16.8,63.8),
        'outer':box(-91.4,40.3,-46.2,59.4),
    }
    north=poly([(-10.2,41.4)]+O[2:]+[(-10.2,O[-1][1])])
    courts=[(b,levels_[k]) for k,b in yards.items()]+[(north,NORTH_COURT_LEVEL)]

    # The inner court is held up behind the screen wall: its level must not run out into the forecourt.
    forecourt=unary_union([box(3.9,40.95,14.5,44),box(11.7,39.6,14.5,44)])      # with the corner between the wall's end and the East Wing

    def smooth(t):
        t=np.clip(t,0,1);return t*t*(3-2*t)

    def apply(x,y,src,step):
        shape=x.shape;xx=x.ravel();yy=y.ravel();pts=shapely.points(xx,yy)
        src=src.astype(float).ravel();out=src.copy()
        def mask(g): return shapely.covers(g,pts)
        def distance(g): return shapely.distance(pts,g)
        inside=mask(allb)

        # Flatten each enclosed court, blending outside its perimeter.
        for court,level in courts:
            d=distance(court);m=(d<1.5)&(~inside)
            if court is not north: m&=~mask(forecourt)
            t=smooth(d[m]/1.5)
            out[m]=level*(1-t)+out[m]*t

        for w,b,cap,whole in buildings:
            x0,y0,x1,y1=b.bounds
            ids=np.flatnonzero((xx>=x0-2)&(xx<=x1+2)&(yy>=y0-2)&(yy<=y1+2))
            d=np.full(len(out),np.inf);d[ids]=shapely.distance(pts[ids],b)
            m=d<1.9
            t=smooth((d[m]-.4)/1.5)
            out[m]=np.minimum(out[m],cap+(np.maximum(out[m],cap)-cap)*t)

            # The owner confirmed that the south driveway meets the front wall flush.
            # Keep that retained ground outside and within the outer half of the south wall.
            if w=='MainHouse':
                south=(yy<.7)&(xx>-4.5)&(xx<27.1)&(d<1.9)
                out[south]=src[south]
        keep=mask(over)&~inside;out[keep]=src[keep]
        sunk=mask(box(-45.9,28.95,-17.4,31))&~inside;out[sunk]=np.minimum(out[sunk],-.2)      # narrow sunken strip between the retaining wall (y 28.7 to 29.2) and the south range's lower windows
        sunk=mask(unary_union([box(-46.3,25.95,-29.15,28.8),box(-26.8,25.95,-17.45,28.8)]));out[sunk]=SLITS;sunk=mask(box(-17.45,25.95,-12.6,31))&~inside;out[sunk]=np.minimum(out[sunk],-1.2)      # before the tunnel's windows; the last of them opens on the paved place

        # Carry each flat court across its enclosing wall, up to the cells protecting the rooms.
        cellx=x[:-1,:-1];celly=y[:-1,:-1]
        cells=shapely.box(cellx.ravel(),celly.ravel(),cellx.ravel()+step,celly.ravel()+step)
        constraints={}
        forbidden=np.zeros(len(out),bool)
        for i,(w,b,cap,whole) in enumerate(buildings):
            rooms=rooms_at[i]
            if rooms.is_empty: continue
            hit=np.zeros(len(cells),bool)
            idx=shapely.STRtree(cells).query(rooms,predicate='intersects')
            hit[idx]=True
            h=hit.reshape(cellx.shape);v=np.zeros(shape,bool)
            v[:-1,:-1]|=h;v[1:,:-1]|=h;v[:-1,1:]|=h;v[1:,1:]|=h
            constraints[i]=(v.ravel(),cap)

        for court,level in courts:
            d=distance(court)
            out[(d<1e-6)&(~inside)]=level
            out[inside&(d<.65)]=level

        cover=mask(buried)&~inside;out[cover]=np.maximum(out[cover],lawn-.6)   # .6: the lawn's fall towards the laundry house

        # Final guarantee: every grid cell touching a room is below that room's floor.
        for w,b,cap,whole in buildings:
            interior=mask(b)&(distance(whole.boundary)>.6)
            out[interior]=np.minimum(out[interior],cap)
        for v,cap in constraints.values():
            out[v]=np.minimum(out[v],cap)
        f=mask(forecourt);out[f]=np.minimum(out[f],NORTH_COURT_LEVEL)
        return np.floor(out.reshape(shape)*100+.000001)/100

    allbounds=allb.bounds
    fx0=max(gx[0],math.floor(allbounds[0]-4));fx1=min(gx[-1],math.ceil(allbounds[2]+4))
    fy0=max(gy[0],math.floor(allbounds[1]-4));fx1=max(fx1,48);fy0=min(fy0,-52)      # the fine grid also carries the grass steps
    fy1=min(gy[-1],math.ceil(allbounds[3]+4))
    step=.25
    fx=np.arange(fx0,fx1+step/2,step);fy=np.arange(fy0,fy1+step/2,step)
    FX,FY=np.meshgrid(fx,fy)
    FZ=MC(z,[FY-gy[0],FX-gx[0]],order=1,mode='nearest')
    hill=(FY<0)&(FX>-35);d,h,w,_=terraces(FX[hill],FY[hill]);FZ[hill]+=w*(np.interp(FY[hill],[-15,-3,.5],[2.72,2.86,2.88])+h-FZ[hill])
    fine=apply(FX,FY,FZ,step)
    coarse=z.copy()
    i0=int(round(fx0-gx[0]));i1=int(round(fx1-gx[0]))
    j0=int(round(fy0-gy[0]));j1=int(round(fy1-gy[0]))
    coarse[j0:j1+1,i0:i1+1]=fine[::4,::4]
    detail=dict(x0=float(fx0),y0=float(fy0),n=[len(fx),len(fy)],step=step,z=np.round(fine,2).ravel().tolist())
    return coarse,detail


if __name__=='__main__':
    import shapely;M=json.load(open(C+'work/model.json'));osm=json.load(open(C+'geo/osm.json'))['elements']
    H=lambda g:list(zip(*ll2h([q['lon'] for q in g],[q['lat'] for q in g])))
    L={k:np.zeros((N,N),np.uint8) for k in 'fairway green tee bunker water wood gravel cobble lawn field path walled'.split()}
    walls=[];pins=[];rows=[];blds=[]
    for e in osm:
        t=e.get('tags',{});g=e.get('geometry')
        if e['type']=='node':
            if t.get('golf')=='pin': pins.append([round(float(v),2) for v in ll2h(e['lon'],e['lat'])])
            continue
        if e['type']=='relation':
            if t.get('natural')=='wood' or t.get('landuse')=='forest':
                for m in e['members']:
                    if m.get('role')=='outer' and m.get('geometry'): fill(L['wood'],H(m['geometry']),255)
                for m in e['members']:
                    if m.get('role')=='inner' and m.get('geometry'): fill(L['wood'],H(m['geometry']),0)
            continue
        if not g: continue
        p=H(g);k=t.get('golf')
        if t.get('building') and not(-105<np.mean([a for a,_ in p])<35 and -10<np.mean([b for _,b in p])<75): blds.append([[round(float(a),2),round(float(b),2)] for a,b in p])
        if k in('fairway','green','tee','bunker') : fill(L[k],p,255)
        elif t.get('natural')=='water' or k=='water_hazard' or k=='lateral_water_hazard': fill(L['water'],p,255)
        elif t.get('natural')=='wood' or t.get('landuse')=='forest': fill(L['wood'],p,255)
        elif t.get('landuse') in('farmland','meadow','grass'): fill(L['field'],p,255)
        elif e['id'] in(146734101,146734649): continue      # front and round drive: traced in LANES
        elif t.get('highway') in('service','track','unclassified','tertiary','residential','path','footway'):
            if math.hypot(np.mean([a for a,_ in p])+20,np.mean([b for _,b in p])-20)<115: continue
            w=WAYW.get(t['highway'],5.5);cv2.polylines(L['path'],[P(p)],False,255,max(1,round(w/R)),cv2.LINE_AA,shift=4)
        elif t.get('barrier')=='wall': walls.append([[round(float(a),2),round(float(b),2)] for a,b in p]);print('wall',len(p),[tuple(np.round(q)) for q in p[:6]])
        elif t.get('natural')=='tree_row' or t.get('barrier')=='hedge': rows.append(p)
    q=q19;L['lane']=np.zeros((N,N),np.uint8);fill(L['lane'],DRIVE,255)
    for ln,w in LANES: cv2.polylines(L['lane'],[P(chaikin(ln))],False,255,round(w/R),cv2.LINE_AA,shift=4)
    L['gravel']|=L['lane'];L['lane'][:,int((-10-X0)/R):]=0      # the round drive is the forecourt's golden gravel, the rest grey (drone film 9oWChmnZHaY, 2:30)
    for p in COURTS: fill(L['gravel'],p,255)
    fill(L['cobble'],[(-39.1,38.2),(-16.8,38.2),(-16.8,64.3),(-39.1,64.3)],255);
    for a_,b_ in ((-46.3,-29.15),(-26.8,-17.45)): fill(L['cobble'],[(a_,25.95),(b_,25.95),(b_,28.8),(a_,28.8)],255)      # the strip outside the tunnel's windows is cobbled (owner, 2027-01-02)
    fill(L['lawn'],[(max(x,-13),y) for x,y in LAWN],255)   # mown lawn, off the aerial
    # --- heights
    rng=np.random.default_rng(1)
    zg=dem('geo/dem14.png',7894,5354,14,*np.meshgrid([0.],[0.]))[0,0]
    def base(x,y): return dem('geo/dem14.png',7894,5354,14,x,y,2.0)
    b0=float(base(np.array([12.]),np.array([-14.]))[0]);print('DEM at forecourt',b0)
    gx=np.arange(-140,81,1.);gy=np.arange(-90,131,1.);XX,YY=np.meshgrid(gx,gy);Z=base(XX,YY)-b0+2.65
    fix=np.full(Z.shape,np.nan)
    def setp(poly,f):
        m=np.zeros(Z.shape,np.uint8);cv2.fillPoly(m,[np.int32([[round(x-gx[0]),round(y-gy[0])] for x,y in poly])],1);m=m>0;fix[m]=(f(XX,YY) if callable(f) else f)[m] if callable(f) else f
    setp([(-4,-15),(31,-15),(31,0.5),(-4,0.5)],lambda x,y:np.interp(y,[-15,-3,0.5],[2.72,2.86,2.88]))  # S2 fix: grade south driveway flush to front wall & steps (2.88)
    setp([(0,1.5),(24,1.5),(24,23),(0,23)],1.0);setp([(24,1),(30,1),(30,25),(28,42),(24,42)],lambda x,y:np.interp(y,[0,10,24,28,36,42],[1.0,.8,-.35,-.75,-1.35,-1.72]))  # EW-2: grade east flank down to -0.75 at extdoor-25 & stop MH pin at y=23
    setp([(11,23),(24,23),(24,40),(11,40)],-1.2);setp([(11.8,39.8),(29,39.8),(28,52),(11.8,52)],-1.72);setp([(4.0,41.0),(12.5,41.0),(12.5,52),(4.0,52)],-1.72);setp([(4,26),(11.3,26),(11.3,40.0),(4,40.0)],-1.72)  # EW-1 (S5): flat inner yard (one level with the north court, owner 2027-01-02) & flat north forecourt (-1.72) up to screen wall
    setp([(-10,41.5),(4.2,41.5),(4.2,52),(-10,52)],-1.72);setp([(-10,52),(6,52),(4,58),(-9,64)],lambda x,y:np.interp(y,[52,64],[-1.72,-1.15]));setp([(-9,23),(4,23),(4,41.3),(-9,41.3)],-.3)  # WW-1 (S4): stop WW pin at y=41.3 & grade WW north court flat to -1.72
    setp([(-5,4),(0,4),(0,23),(-5,23)],0.)   # fly1_001: flat gravel floor under the barred windows; level read off the garden door's steps, +-.25
    setp([(-47,4),(-9,4),(-9,23),(-46,23)],2.35);setp([(-46,30),(-10,30),(-10,38),(-46,38)],-.3)
    setp([(-46,22),(-17.6,22),(-17.6,29.1),(-46,29.1)],lambda x,y:np.interp(y,[23,26],[2.35,STRIP]))      # lawn level up to the retaining wall; the sunken strip behind it is cut in finalise_terrain
    setp([(-17.7,22),(-9.9,22),(-9.9,25.1),(-17.7,25.1)],lambda x,y:2.35-np.clip((x+16.5)/2,0,1)*np.interp(y,[20,23,25],[0,.5,.9]))      # falls to the lower wall and roof beside the lean-to
    setp([(-17,26),(-13,26),(-13,30),(-17,30)],-.2);setp([(-46,30),(-13,30),(-13,30.1),(-46,30.1)],-.2)      # wider sunken place before the corridor's windows
    setp([(-39,38),(-17,38),(-17,64),(-39,64)],-.08);setp([(-46,38),(-39,38),(-39,64),(-46,64)],-.3);setp([(-17,38),(-10,38),(-10,64),(-17,64)],-.3)
    setp([(-91,43),(-47,43),(-47,59),(-91,59)],-.06);setp([(-97,36),(-91,36),(-91,55),(-97,55)],-.3);setp([(-91,37),(-47,37),(-47,43),(-91,43)],-.3);setp([(-97,59),(-64,59),(-64,64),(-97,64)],-.3)
    setp([(-97,65),(-40,65),(-40,72),(-97,72)],lambda x,y:-.5+0*x);(lambda m:setp([(-40,64),(-9,64),(-9,72),(-40,72)],lambda x,y:m+(-.35-m)*(lambda t:t*t*(3-2*t))(np.clip((np.hypot(x+29.6,y-63.5)-3)/8,0,1))))(ground_of(M)[0]['middle'])   # the drive meets the Middle Yard gate at the court's level
    # West of the photographed windows the lawn falls to the west door's threshold (x -60.1 to -58.7, z 0); no picture shows this bit
    def lawn(x,y,g=ground_of(M)[1]): h=np.interp(y,[31,37],[g,g-.8]);return h-(h+.1)*np.clip((-55.6-x)/3,0,1)*np.clip((y-30)/4.5,0,1)
    setp([(-62,20),(-46,20),(-46,37),(-62,37)],lawn)   # SW View.jpeg, solved: lawn about 2.2 at the west gable, 1.4 at the laundry house, just under the sills
    setp([(-8,68),(10,60),(16,64),(-6,74)],-1.4)
    # The west lawn is cut into the ground: level floor, steep bank up to a rim on the drive side, round the west end and dying out at the north-west.
    # Rim heights: SW View.jpeg with its camera solved (24 windows, 3 px) at x -71, y -3.6, z 6.8, where the feet of the shrubs on the rim meet its line; +-.4. Floor outline: z19 aerial
    for i in np.argwhere((XX>-66)&(XX<-9)&(YY>-4)&(YY<33)&(XX+.45*np.clip(YY-10,0,99)<-46)): fix[tuple(i)]=np.nan      # the plain pins at the west end make way
    setp(LAWN,2.35);setp([(-54,24),(-46,21),(-46,37),(-62,37),(-62,33),(-56,32)],lawn)
    setp([(-72,-8),(-8,-8),(-8,0),(-66,0),(-72,-2)],lambda x,y:np.interp(x,RIM_X,RIM_Z))
    rim=LineString([p[:2] for p in RIM]);u=[rim.project(Point(p[:2])) for p in RIM];pt=shapely.points(XX,YY);m=shapely.distance(pt,rim)<1.1;fix[m]=np.interp(shapely.line_locate_point(rim,pt[m]),u,[p[2] for p in RIM])
    core=~np.isnan(fix);d=EDT(~core);edge=np.clip((d-6)/34,0,1);edge=edge*edge*(3-2*edge);z=np.where(core,fix,Z);idx=EDT(~core,return_indices=True)[1];near=fix[idx[0],idx[1]]
    z=np.where(core,fix,near*(1-edge)+Z*edge)
    for k in range(500):       # relax everything that is not pinned; far field pinned to the DEM
        l=G(z,1.0);z=np.where(core,fix,np.where(edge>=.999,Z,l))
    bw=np.minimum.reduce([XX-gx[0],gx[-1]-XX,YY-gy[0],gy[-1]-YY]);w=np.clip(bw/12,0,1);z=z*w+Z*(1-w)
    # outer 5 m grid
    ox=np.arange(X0,X1+1,5.);oy=np.arange(Y0,Y1+1,5.);OX,OY=np.meshgrid(ox,oy);OZ=base(OX,OY)-b0+2.65
    for j in range(len(gy)):   # match the inner patch border exactly to the outer grid's straight edges
        for i in (0,len(gx)-1): z[j,i]=np.interp(gy[j],oy,OZ[:,int((gx[i]-X0)/5)])
    for i in range(len(gx)):
        for j in (0,len(gy)-1): z[j,i]=np.interp(gx[i],ox,OZ[int((gy[j]-Y0)/5)])
    # far ring for the hills
    fx=np.arange(-6500,6501,100.);FX,FY=np.meshgrid(fx,fx);FZ=dem('geo/dem12.png',*[int(v) for v in (xy(52.82,-6.61,12)[0],xy(52.82,-6.61,12)[1])],12,FX,FY,1.0)-b0+2.65
    # bunkers/greens micro relief handled in viewer normal map
    print('finalising terrain under buildings and in courts')
    z=grade_roads(z,gx,gy,fix,ground_of(M)[0]['middle']);z,DETAIL=finalise_terrain(M,z,gx,gy)
    # --- trees from imagery: dark, textured canopy
    im=np.asarray(Image.open(C+'geo/sat17.png').convert('RGB')).astype(float);S2=1400;tx=np.linspace(X0,X1,S2);ty=np.linspace(Y1,Y0,S2);TX,TY=np.meshgrid(tx,ty);px,py=tilepx(*h2ll(TX,TY),17);co=[py-42841*256,px-63165*256]
    I=np.dstack([MC(im[...,k],co,order=1,mode='nearest') for k in range(3)]);V=I.mean(2);sd=np.sqrt(np.maximum(G(V*V,3)-G(V,3)**2,0));gr=I[...,1]-I[...,0]
    tree=(G(V,2.2)<62)&((sd>7)|(G(V,3)<46))
    down=lambda m:cv2.resize(m,(S2,S2),interpolation=cv2.INTER_AREA)>100
    ban=down(L['fairway'])|down(L['green'])|down(L['tee'])|down(L['bunker'])|down(L['water'])|down(L['gravel'])|down(L['path'])|down(L['lawn'])|down(L['cobble'])
    foot=np.zeros((S2,S2),np.uint8);k2=(X1-X0)/S2;pp=lambda pts:np.int32([[(x-X0)/k2,(Y1-y)/k2] for x,y in pts])
    for v in M['foot'].values():
        for f in v: cv2.fillPoly(foot,[pp(f['ext'])],1)
    cv2.fillPoly(foot,[pp([(-100,34),(30,-2),(30,44),(-8,66),(-100,66)])],1);foot=cv2.dilate(foot,np.ones((7,7)))>0
    clear=np.zeros((S2,S2),np.uint8);cv2.fillPoly(clear,[pp(q([(790,1060),(1060,1060),(1300,1160),(1370,900),(1660,980),(1660,1220),(1560,1420),(1330,1540),(1180,1420),(940,1420),(760,1250)]))],1)
    cv2.fillPoly(clear,[pp([(-14,0),(36,0),(48,-125),(-22,-125)]),pp([(-560,-50),(-430,-50),(-430,80),(-560,80)])],1)   # open south lawn; inside of the walled garden
    tree&=~ban&~foot&~(clear>0);tree=cv2.morphologyEx(tree.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))>0;dt=EDT(tree)*k2
    T=[];occ=np.zeros((S2,S2),bool);cand=np.argwhere(tree);rng.shuffle(cand);score=dt[cand[:,0],cand[:,1]]+rng.random(len(cand))*2.5;cand=cand[np.argsort(-np.minimum(score,5))]
    wood=down(L['wood']);D0=np.hypot(TX-0,TY-20)
    for r,cc in cand:
        if occ[r,cc]: continue
        dd=D0[r,cc];sp=(4.6 if dd<260 else 6.2 if dd<520 else 8.5);rad=int(sp/k2);yy,xx=np.ogrid[-rad:rad+1,-rad:rad+1];r0,c0=max(r-rad,0),max(cc-rad,0);occ[r0:r+rad+1,c0:cc+rad+1]|=(yy*yy+xx*xx<=rad*rad)[r0-r+rad:r0-r+rad+occ[r0:r+rad+1,c0:cc+rad+1].shape[0],c0-cc+rad:c0-cc+rad+occ[r0:r+rad+1,c0:cc+rad+1].shape[1]]
        con=G(V,4)[r,cc] if False else V[max(r-3,0):r+4,max(cc-3,0):cc+4].mean();T.append((TX[r,cc]+rng.uniform(-.8,.8),TY[r,cc]+rng.uniform(-.8,.8),con,dt[r,cc]))
    T=np.array(T);print('trees',len(T))
    def hz(x,y):
        ins=(x>gx[0])&(x<gx[-1])&(y>gy[0])&(y<gy[-1]);a=MC(z,[np.clip(y-gy[0],0,220),np.clip(x-gx[0],0,220)],order=1);b=MC(OZ,[(y-Y0)/5,(x-X0)/5],order=1,mode='nearest');return np.where(ins,a,b)
    tz=hz(T[:,0],T[:,1]);kind=[];med=np.median(T[:,2])
    lows=G(rng.standard_normal((S2,S2)),30);lows/=lows.std()
    out=[]
    for (x,y,b,dd),zz in zip(T,tz):
        ii,jj=int((Y1-y)/k2)%S2,int((x-X0)/k2)%S2;n=lows[ii,jj]+rng.normal()*.6;con=b<med-4 and n>.35 or n>1.5
        sz=(.75+.12*min(dd,4)+rng.uniform(-.12,.2));out.append([round(x,1),round(y,1),round(float(zz),2),1 if con and not(0<x<75 and 60<y<110) else 0,round(sz,2),round(rng.random(),2)])
    # drone-documented specimen trees and rhododendron banks (type 2 = shrub, 3 = big cedar/yew)
    spec=[(*[float(v[0]) for v in zip(*[q([(a,b)])[0]])],k,z) for a,b,k,z in [(858,1215,1,1.45),(985,1165,0,1.35),(1020,1215,0,1.1),(1245,1305,3,1.35),(1272,1352,3,1.0),(1518,1255,3,1.15),(1100,1440,0,1.2),(1030,1470,0,1.3),(960,1440,1,1.2),(1170,1450,1,1.1),(905,1330,0,1.0),(1040,400,0,1.25),(1060,330,1,1.2)]]
    spec=[q_ for q_ in spec if not(-14<q_[0]<36 and -100<q_[1]<0)]
    for x,y,k,sz in spec: out.append([x,y,round(float(hz(np.array([x*1.]),np.array([y*1.]))[0]),2),k,sz,.3])
    def bank(pts,w,n,a=.75,b=1.35):
        l=LineString(pts)
        for i in range(n): p=l.interpolate(rng.random(),normalized=True);x,y=p.x+rng.normal()*w,p.y+rng.normal()*w;out.append([round(x,1),round(y,1),round(float(hz(np.array([x]),np.array([y]))[0]),2),2,round(rng.uniform(a,b),2),round(rng.random(),2)])
    bank([(29.5,3),(33,8),(33.5,14),(31,21)],1.6,52,.55,.95);bank([(4,74),(14,70),(23,68.5),(33,64.5),(40.5,56),(43,48.5),(57,44)],1.3,85);bank([(-43,66),(-55,65.5),(-75,64.8)],.45,24,.6,1);bank([(-14.5,66.2),(-22,66.3)],.25,8,.5,.75)      # against the walls, clear of the lane: MAPS_VIEW.jpg
    # south-west lawn. SW View.jpeg with its camera solved gives places and heights; the aerial gives the lines
    bank([(-64,.9),(-58,.6)],.4,9,.34,.46)      # rhododendrons along the drive side, big at the west end
    for i in range(34): x,y=-57.5+i*1.25+rng.normal()*.15,.3+rng.normal()*.2;out.append([round(x,1),round(y,1),round(float(hz(np.array([x]),np.array([y]))[0]),2),2,round(rng.uniform(.3,.46)-.002*i,2),round(rng.random(),2)])
    for x,y,sz in((-45.2,22,.5),(-39.3,22.1,.4),(-37.6,22.1,.38),(-34.5,22.2,.45),(-33,22,.42),(-26.4,22.4,.6),(-24.4,22.4,.45)): out.append([x,y,round(float(hz(np.array([x]),np.array([y]))[0]),2),2,sz,round(rng.random(),2)])
    bank([(-22,22.3),(-13.5,21.8)],.12,12,.42,.5);bank([(-10.3,17.5),(-9.6,5)],.2,11,.38,.5)      # clipped hedge under the West Wing and the west front
    for a,b in((-45.5,-29.6),(-26.4,-14.5)): bank([(a,24.7),(b,24.7)],.08,round((b-a)/.42),.2,.3)      # cut hedge along the range with a gap at the garden door, web_ext_yard_south_front_2021
    bank([(-57.5,20.6),(-51,19)],.3,7,.22,.36);bank([(-66,12),(-61,18.5)],.8,8,.35,.5)      # saplings before the laundry house; rough bank west of them
    seen=Polygon([(-88,-18),(-76,-30),(0,-16),(-9,22),(-58,20)]);out=[t for t in out if t[3]==2 or not seen.covers(Point(t[:2]))]      # SW View.jpeg was taken from here and shows no tree in between
    for x,y,k,sz in((-98,30,1,.85),(-92,28.5,1,.95),(-86,30.5,1,.9),(-80,28,0,.7),(-74,30,1,.8),(-69,31,0,.55),(-95,25,1,.7),(-83,25.5,1,.75),(-77,24.5,0,.55)): out.append([x,y,round(float(hz(np.array([x*1.]),np.array([y*1.]))[0]),2),k,sz,round(rng.random(),2)])      # wood south of the Outer Yard, tall conifers in the drone film, kept clear of the garden view
    # the owner's open view, walled garden gate to the west front: no crown nearer than about 7.5 m to the line, edge left uneven; shrubs stay, they are lower than the line
    def off(x,y): u=np.clip((x+590)/587,0,1);return np.abs(y-(4.8+6.3*u))-7.5-1.6*(1+np.sin(x*.071+(y>8)*2))-.8*(1+np.sin(x*.19+(y>8)))+99*((x<-590)|(x>-3))
    for p in rows:
        l=LineString(p);n=int(l.length/8)
        for i in range(n): u=l.interpolate((i+.5)/n,normalized=True);
        for i in range(n):
            u=l.interpolate((i+.5)/n,normalized=True)
            if X0<u.x<X1 and Y0<u.y<Y1: out.append([round(u.x,1),round(u.y,1),round(float(hz(np.array([u.x]),np.array([u.y]))[0]),2),0,round(rng.uniform(.6,.9),2),round(rng.random(),2)])
    n0=len(out);out=[t for t in out if -551<t[0]<-439 or t[3]==2 or off(t[0],t[1])>[7.6,5,2.4,5.2][t[3]]*t[4]*.9];print('opened for the view:',n0-len(out),'plants')
    ride=off(TX,TY)<3;tree&=~ride;L['wood'][cv2.resize(np.uint8(ride),(N,N),interpolation=cv2.INTER_NEAREST)>0]=0
    print('total plants',len(out),'near',sum(math.hypot(t[0],t[1]-20)<200 for t in out))
    # --- land-cover colour + control masks
    nz=lambda s,sd:(lambda a:a/a.std())(cv2.resize(G(np.random.default_rng(sd).standard_normal((1024,1024)),s),(N,N),interpolation=cv2.INTER_CUBIC))
    n1,n2,n3=nz(40,1),nz(9,2),np.random.default_rng(3).standard_normal((N,N));m=lambda k:G(L[k].astype(np.float32)/255,1.2)[...,None]
    yy,xx=np.mgrid[0:N,0:N];wx=X0+xx*R;wy=Y1-yy*R
    col=np.ones((N,N,3),np.float32)*np.array([.35,.41,.145])                       # rough
    col+=(n1[...,None]*np.array([.030,.018,.008])+n2[...,None]*np.array([.018,.012,.006]))
    def lay(k,rgb,a=1.0,mod=0): 
        global col
        mm=m(k)*a;col=col*(1-mm)+(np.array(rgb)+(mod if np.ndim(mod) else 0))*mm
    lay('field',(.44,.47,.23));treeM=cv2.resize(tree.astype(np.float32),(N,N));treeM=np.maximum(G(treeM,3),G(L['wood']/255.,2)*.9)[...,None];col=col*(1-treeM)+np.array([.15,.125,.07])*treeM*(1+.12*n2[...,None])
    hill=(wy<0)&(wy>-55)&(wx>-35)&(wx<50);L['bank']=np.zeros((N,N),np.uint8);L['bank'][hill]=terraces(wx[hill],wy[hill])[3]*255;lay('bank',(.50,.48,.16),.85,n2[...,None]*.03)      # longer, drier grass on the steep parts
    st=(np.sign(np.sin((wx*.8+wy*.6)*2*np.pi/14))*.5)[...,None];lay('walled',(.40,.43,.2));lay('fairway',(.31,.44,.14),1,st*.022+n1[...,None]*.012);lay('tee',(.38,.47,.21),1,np.sign(np.sin(wx*3))[...,None]*.012);lay('green',(.41,.52,.25),1,np.sign(np.sin((wx-wy)*2.2))[...,None]*.012)
    lay('lawn',(.42,.45,.16),1,n2[...,None]*.02+np.sign(np.sin(wy*2.6))[...,None]*.012);lay('path',(.44,.42,.38),.95);lay('gravel',(.60,.525,.38),1,n2[...,None]*.02);lay('lane',(.42,.43,.385),1,n2[...,None]*.02);L['fore']=np.zeros((N,N),np.uint8);[fill(L['fore'],p,255) for p in COURTS];lay('fore',(.60,.525,.38),1,n2[...,None]*.02);lay('cobble',(.42,.41,.37))
    L['yard']=np.zeros((N,N),np.uint8);fill(L['yard'],[(-91,43.5),(-46.4,43.5),(-46.4,59.4),(-91,59.4)],255);fill(L['yard'],COURTS[2],255);lay('yard',(.37,.33,.27),1,n2[...,None]*.035)      # Outer Yard: worn grey-brown gravel, ext_stableyard_E.jpg
    L['yard'][:]=0;fill(L['yard'],[(-54,44),(-46.4,44),(-46.4,59.4),(-54,59.4)],255);lay('yard',(.52,.49,.44),.8,n2[...,None]*.02)      # paler concrete at the east end; its edge is not surveyed
    lay('bunker',(.80,.73,.58),1,n2[...,None]*.02);lay('water',(.09,.12,.09))
    col*=(1+.035*n3[...,None]);Image.fromarray(np.uint8(np.clip(col,0,1)*255)).save(C+'out/ground.jpg',quality=88)
    mk=np.dstack([np.maximum(L['gravel'],np.uint8(L['path']*.8)),np.maximum(np.uint8(np.clip(treeM[...,0],0,1)*200),0),L['cobble']]);Image.fromarray(cv2.resize(mk,(2048,2048),interpolation=cv2.INTER_AREA)).save(C+'out/mask.png')
    mk2=np.dstack([np.maximum(L['fairway'],np.maximum(L['green'],np.maximum(L['tee'],L['lawn']))),L['bunker'],L['water']]);Image.fromarray(cv2.resize(mk2,(2048,2048),interpolation=cv2.INTER_AREA)).save(C+'out/mask2.png')
    json.dump(dict(cover=[X0,Y0,X1,Y1],detail=DETAIL,inner=dict(x0=gx[0],y0=gy[0],n=[len(gx),len(gy)],step=1,z=np.round(z,2).ravel().tolist()),outer=dict(x0=X0,y0=Y0,n=[len(ox),len(oy)],step=5,z=np.round(OZ,2).ravel().tolist()),far=dict(x0=-6500,y0=-6500,n=[len(fx),len(fx)],step=100,z=np.round(FZ,1).ravel().tolist()),trees=out,pins=pins,walls=walls,buildings=blds,north=[round(float(s),4),round(float(c),4)],latlon=[52.75515,-6.4994]),open(C+'out/land.json','w'),separators=(',',':'))
