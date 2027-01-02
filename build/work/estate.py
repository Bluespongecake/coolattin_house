"""Runs after land.py: extends its ground to the whole estate and adds river, roads, drive, gate, title lines -> viewer/assets/.
Old pixels, heights and plants are copied unchanged; only the new land is painted. Sources and confidence: SURVEY/estate.md"""
import sys;sys.path.insert(0,'work');sys.argv=['x','none']
import json,math,numpy as np,cv2;from PIL import Image;from scipy.ndimage import gaussian_filter as G,map_coordinates as MC,distance_transform_edt as EDT
from shapely.geometry import shape,LineString,Point,box;from shapely.ops import unary_union,linemerge;from shapely import transform
from land import ll2h,h2ll,tilepx,dem,C,DRIVE,LANES,COURTS,MID,WAYW,chaikin,samp
L=json.load(open(C+'out/land.json'));OC=L['cover'];R=(OC[2]-OC[0])/4096;AX,AY=380,820      # new pixels west and north
N=4096+AY;X0,Y0,X1,Y1=OC[0]-AX*R,OC[1],OC[0]+(N-AX)*R,OC[3]+AY*R;COV=box(X0,Y0,X1,Y1)
osm={e['id']:e for e in json.load(open(C+'geo/osm.json'))['elements']};H=lambda i:np.column_stack(ll2h([q['lon'] for q in osm[i]['geometry']],[q['lat'] for q in osm[i]['geometry']]))
gd=np.asarray(Image.open(C+'out/ground.jpg')).astype(np.float32)/255;m1=np.asarray(Image.open(C+'out/mask.png'));m2=np.asarray(Image.open(C+'out/mask2.png'))
clip=lambda p,m=0:(lambda g:max(getattr(g,'geoms',[g]),key=lambda q:q.length))(LineString(p).intersection(box(X0+m,Y0+m,X1-m,Y1-m)))
# ---------- heights: land.py's own formula on a larger 5 m grid; the old part comes out identical
ox=np.arange(OC[0]-140,X1+5,5.);oy=np.arange(Y0,Y1+5,5.);b0=float(dem('geo/dem14.png',7894,5354,14,np.array([12.]),np.array([-14.]),2.)[0])
OZ=dem('geo/dem14.png',7894,5354,14,*np.meshgrid(ox,oy),2.)-b0+2.65;o=L['outer'];old=np.array(o['z']).reshape(o['n'][::-1]);sl=np.s_[:old.shape[0],28:28+old.shape[1]]
print('old/new height difference',np.abs(OZ[sl]-old).max());OZ[sl]=old
hz=lambda x,y:MC(OZ,[(np.atleast_1d(y)-oy[0])/5,(np.atleast_1d(x)-ox[0])/5],order=1,mode='nearest')
# ---------- river: OSM course, water level never rising downstream, valley floor eased to it
def fall(v):     # best fit that never rises downstream (pool adjacent violators)
    B=[]
    for x in v:
        B.append([x,1])
        while len(B)>1 and B[-2][0]<=B[-1][0]: x1,n1=B.pop();x0,n0=B.pop();B.append([(x0*n0+x1*n1)/(n0+n1),n0+n1])
    return np.repeat([x for x,_ in B],[n for _,n in B])
def river(ids,hw,name,end=None):
    p=np.vstack([H(i) for i in ids]);l=clip(chaikin(p,2));p=samp(l,3.);w=fall(G(hz(p[:,0],p[:,1]),8))-1.;w=G(w,25);s=np.arange(len(p))*3
    if end is not None: w=w+(end+.02-w[-1])*np.clip(s/s[-1],0,1);w=np.maximum(w,end+.02)
    w=np.minimum.accumulate(w)-s*4e-4+(0 if end is None else s[-1]*4e-4) # at least 0.4 m a kilometre
    return dict(name=name,hw=hw,pts=np.column_stack([p,w]))
derry=river([325042366,325018168],4.,'River Derry');jx=H(325043812)[-1];je=derry['pts'][np.hypot(*(derry['pts'][:,:2]-jx).T).argmin(),2]
cool=river([325017745,1362832203,1362832202,325043812],2.3,'Coolboy Stream',je);RV=[cool,derry]
for r in RV: d=np.diff(r['pts'][:,2]);assert (d<=1e-9).all();print(r['name'],'level',r['pts'][0,2].round(2),'->',r['pts'][-1,2].round(2),'length',round(3*len(r['pts'])))
XX,YY=np.meshgrid(ox,oy);Z0=OZ.copy()
for r in RV:       # natural ground meets the bank top 0.75 m over the water, back to the survey heights 60 m out
    q=r['pts'][::2];d=np.full(XX.shape,1e9);w=np.zeros(XX.shape)
    for x,y,z in q: e=np.hypot(XX-x,YY-y);k=e<d;d[k]=e[k];w[k]=z
    t=np.clip((d-9)/51,0,1);t=t*t*(3-2*t);t[(XX>-150)&(XX<90)&(YY>-100)&(YY<140)]=1;OZ=np.where(d<60,(w+.75)*(1-t)+OZ*t,OZ);print('ground moved near',r['name'],np.abs(OZ-Z0)[d<60].max().round(2),'m at most, mean',np.abs(OZ-Z0)[d<60].mean().round(2))
dr=np.min([np.hypot(XX-x,YY-y) for r in RV for x,y,_ in r['pts'][::2]],0)
# ---------- roads and drive
GATE=dict(c=[-816.75,-439.75],w=4.0,h=1.28,t=[.1,.995],fence=[[[-820.15,-439.85],[-825.9,-443.2],[-834.8,-448.9],[-841,-451.6]],[[-813.1,-440.3],[-811.45,-447.2],[-801.9,-450.2],[-789.9,-450.8]]]) # triangulated from two panoramas, +-1 m
CLUB=[[[16,-526],[24,-528.6],[29.5,-528],[32.5,-522.5]],[[39.6,-523.5],[42,-531],[50,-537],[64,-542],[80,-547.2]]] # low stone walls at the club entrance, off the aerial
DEF=[('L3216','tar',5.5,[325017748,1379418902,325023254]),('L7227','tar',6.,[32866867]),('R749','tar',6.,[142611212]),('','tar',4.5,[142611277]),('','tar',4.2,[1363853674]),('','tar',3.4,[325017742,563734461,563734460]),('Golf club drive','tar',3.6,[146734099]),('Front drive','gravel',3.2,[146734101])]
# ---------- walled garden: plan from the mapped walls, openings and paths from the golf film and the owner's photo; level coping (photo: 4.8 m at the arch, 3.4 m at the gate, ground rises 1.5 m between)
ARCH=[-549.1,5.22];EG=[-440.32,6.38];SD=-496.;sy=lambda x:-43.28+(x+548.39)*1.45/108.09
WG=dict(top=8.42,arch=ARCH,gate=EG,walls=[dict(p=[[-549.13,7.0],[-550.35,50.51],[-499.45,50.87]]),dict(p=[[-492.03,49.52],[-440.1,49.68],[-440.31,8.5]]),dict(p=[[-440.32,4.26],[-440.3,-41.83],[SD+.65,sy(SD+.65)]]),dict(p=[[SD-.65,sy(SD-.65)],[-548.39,-43.28],[-549.07,3.44]]),dict(p=[[SD+.65,sy(SD+.65)],[SD-.65,sy(SD-.65)]],over=2.15),dict(p=[[-548.51,72.31],[-492.91,72.44]],h=3.2)])
WP=[('tar',3.6,[(-553.4,-47.5),(-553.3,5),(-552.4,52),(-552,69),(-550,75),(-545,80)]),('tar',3.4,[(-553.4,-47),(-533,-46.6),(-496,-48),(-470,-49),(-443,-48.5),(-434.5,-44),(-433,-35),(-433,6.4)]),('tar',4.4,[(-549.9,5.2),(-564,5)]),('gravel',2.6,[(-563,5),(-592,4.2)]),('gravel',1.7,[(-550.5,5.2),(-545.5,5.4),(-541.8,8.5),(-541,17),(-541.5,25)]),('gravel',2.,[(-495.6,36),(-495.7,50),(-494,60)]),('tar',1.4,[(-496,-47),(-496,-41.5),(-491,-35)])]
def join(ids):
    p=H(ids[0])
    for i in ids[1:]: q=H(i);p=np.vstack([p,q[1:]]) if np.hypot(*(p[-1]-q[0]))<3 else np.vstack([p,q[::-1][1:]]) if np.hypot(*(p[-1]-q[-1]))<3 else np.vstack([p[::-1],q[1:]])
    return p
DB=(-262.,-62.,51.,92.);DR=.1;RD=[]      # DB: where drive.png draws the gravel, junctions and all; beyond it the lanes are strips
for name,kind,w,ids in DEF:
    p=join(ids)
    if not LineString(p).intersects(COV): continue
    if name=='Front drive': w=LANES[0][1];p=np.vstack([LANES[0][0],p[p[:,0]<-340]])      # traced as far as the aerial shows it
    RD.append(dict(name=name,kind=kind,w=w,pts=samp(clip(chaikin(p,2)),2.5)))
LK=[dict(name='',kind='gravel',w=3.8,pts=samp(LineString(MID),2.5))]+[dict(name='',kind='gravel',w=w,pts=samp(LineString(chaikin(p,2)),2.5)) for p,w in LANES[1:]]
RD+=LK+[dict(name='',kind=k,w=w,pts=samp(LineString(chaikin(p,2)),2.5)) for k,w,p in WP]
ease=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));I0=L['inner'];out_=np.maximum.reduce([I0['x0']-XX,XX-I0['x0']-I0['n'][0]+1,I0['y0']-YY,YY-I0['y0']-I0['n'][1]+1])      # outside land.py's fine ground every road gets a smooth, level bed too (owner, 2027-01-02); the land is as surveyed again 20 m out
for sg in(8,8,6,4,4,4):
    dn_=np.full(XX.shape,1e9);hs=np.zeros(XX.shape);ws=hs+1e-12
    for r in RD:
        d=np.full(XX.shape,1e9);hr=hs*0
        for (x,y),h in zip(r['pts'],G(hz(r['pts'][:,0],r['pts'][:,1]),sg,mode='nearest')): e=np.hypot(XX-x,YY-y);k=e<d;d[k]=e[k];hr[k]=h
        w=1/(d*d+9)**2;hs+=hr*w;ws+=w;dn_=np.minimum(dn_,d)      # where roads meet they share a level
    bed=(1-ease((dn_-6)/14))*ease((out_-5)/15)*ease((dr-12)/45);OZ=OZ*(1-bed)+hs/ws*bed
BR=[]   # any mapped way that crosses the water: [x0,y0,x1,y1,width]
for i,e in sorted(osm.items(),key=lambda q:'bridge' not in q[1].get('tags',{})):
    t=e.get('tags',{})
    if not e.get('geometry') or not t.get('highway'): continue
    l=LineString(H(i))
    for r in RV:
        c=l.intersection(LineString(r['pts'][:,:2]))
        for q in getattr(c,'geoms',[c]):
            if q.is_empty or not COV.buffer(-15).contains(q) or any(np.hypot(q.coords[0][0]-(b[0]+b[2])/2,q.coords[0][1]-(b[1]+b[3])/2)<14 for b in BR): continue
            s=l.project(q);a,b=(np.array(l.interpolate(v).coords[0]) for v in(max(0,s-2),min(l.length,s+2)));u=(b-a)/np.hypot(*(b-a));k=r['hw']+4.5;c0=np.array(q.coords[0]);w={'path':1.6,'footway':1.6,'track':3.4}.get(t['highway'],4.4);BR.append([*(c0-u*k),*(c0+u*k),w]);print('bridge',i,t.get('name'),np.round(c0))
# ---------- paint
big=np.zeros((N,N,3),np.float32);ix,iy=np.meshgrid(np.arange(N),np.arange(N));wx=X0+(ix+.5)*R;wy=Y1-(iy+.5)*R;new=np.ones((N,N),bool);new[AY:,AX:AX+4096]=False
P=lambda p:np.int32(np.column_stack([(np.asarray(p)[:,0]-X0)/R*16,(Y1-np.asarray(p)[:,1])/R*16]))
if not __import__('os').path.exists(C+'geo/satw.png'):      # 25 MB of tiles, fetched once and not kept in git
    from tiles import get,E as SAT;lo,la=h2ll([-1300,1250,-1300,1250],[-1150,-1150,900,900]);get(SAT,17,min(la),min(lo),max(la),max(lo),C+'geo/satw.png')
im=np.asarray(Image.open(C+'geo/satw.png')).astype(np.float32);S=1680;sx=X0+(np.arange(S)+.5)*(X1-X0)/S;sy=Y1-(np.arange(S)+.5)*(Y1-Y0)/S;SX,SY=np.meshgrid(sx,sy);px,py=tilepx(*h2ll(SX,SY),17);co=[py-42837*256,px-63160*256]
I=np.dstack([MC(im[...,k],co,order=1,mode='nearest') for k in range(3)]);V=I.mean(2);sd=np.sqrt(np.maximum(G(V*V,3)-G(V,3)**2,0));tree=(G(V,2.2)<62)&((sd>7)|(G(V,3)<46));k2=(X1-X0)/S
fairs={k:np.zeros((N,N),np.uint8) for k in 'fairway green tee bunker water'.split()}
for e in osm.values():
    k=e.get('tags',{}).get('golf');k='water' if e.get('tags',{}).get('natural')=='water' else k
    if k in fairs and e.get('geometry') and e['type']=='way': cv2.fillPoly(fairs[k],[P(H(e['id']))],255,cv2.LINE_AA,shift=4)
dn=lambda m:cv2.resize(np.uint8(m),(S,S),interpolation=cv2.INTER_AREA)>100
for m in fairs.values(): tree&=~dn(m)
tree=cv2.morphologyEx(np.uint8(tree),cv2.MORPH_OPEN,np.ones((3,3)))>0;brown=G(I[...,0]-I[...,1],8)>6     # land cover is only sorted into classes; no aerial pixel is used
up=lambda m,s:np.clip(G(cv2.resize(m.astype(np.float32),(N,N)),s),0,1)[...,None]
nz=lambda s,q:(lambda a:a/a.std())(cv2.resize(G(np.random.default_rng(q).standard_normal((1024,1024)),s),(N,N),interpolation=cv2.INTER_CUBIC))[...,None];n1,n2=nz(40,1),nz(9,2);n3=np.random.default_rng(3).standard_normal((N,N))[...,None]
tm=up(tree,3);bm=up(brown,3);col=np.float32([.40,.45,.19])+n1*np.float32([.030,.018,.008])+n2*np.float32([.018,.012,.006]);col=col*(1-bm)+np.float32([.52,.45,.29])*(1+.05*n1)*bm;col=col*(1-tm)+np.float32([.15,.125,.07])*tm*(1+.12*n2)
for k,c in dict(fairway=(.31,.44,.14),tee=(.38,.47,.21),green=(.41,.52,.25),bunker=(.80,.73,.58),water=(.09,.12,.09)).items(): a=G(fairs[k]/np.float32(255),1.2)[...,None];col=col*(1-a)+np.float32(c)*a
col*=1+.035*n3;big[:]=col;big[AY:,AX:AX+4096]=gd
def line(pts,w): m=np.zeros((N,N),np.uint8);cv2.polylines(m,[P(pts)],False,255,max(1,round(w/R)),cv2.LINE_AA,shift=4);return m
def tint(m,c,s=1.): 
    global big
    a=G(m/np.float32(255),s)[...,None];big=big*(1-a)+np.float32(c)*a
trk=np.zeros((N,N),np.uint8)
for i,e in osm.items():
    if e.get('geometry') and e.get('tags',{}).get('highway') in('track','path','footway','service'): trk|=line(H(i),3 if e['tags']['highway'] in('track','service') else 1.6)
trk[~new]=0;tint(trk,(.44,.42,.38))
tar=np.zeros((N,N),np.uint8);grv=np.zeros((N,N),np.uint8);verge=np.zeros((N,N),np.uint8);wet=np.zeros((N,N),np.uint8)
for r in RD:
    if r['kind']=='tar': tar|=line(r['pts'],r['w']+.2);verge|=line(r['pts'],r['w']+3.4)
    else:
        for g in getattr(LineString(r['pts']).difference(box(*DB).buffer(6)),'geoms',[LineString(r['pts']).difference(box(*DB).buffer(6))]):      # inside the box land.py has painted it
            if not g.is_empty: grv|=line(np.array(g.coords),r['w']-.9);verge|=line(np.array(g.coords),r['w']+2.)
apron=[(-829,-456.5),(-824,-451),(-819.2,-441),(-814.6,-441),(-810,-450),(-803,-455.5)];cv2.fillPoly(grv,[P(apron)],255,cv2.LINE_AA,shift=4)   # gravel mouth between road and gate, from the panorama
for r in RV: wet|=line(r['pts'],2*r['hw']+7)
ol=line([(-545.8,5.3),(-520,6.3)],3);tint(ol,(.36,.42,.15),1.5);tint(verge,(.36,.40,.16),2);tint(wet,(.25,.24,.13),4);tint(grv,(.55,.50,.42));tint(tar,(.30,.30,.30))
N2=2048*N//4096;q=lambda a:cv2.resize(a,(N2,N2),interpolation=cv2.INTER_AREA);A2,B2=AY//2,AX//2
def ext(oldm,ch): o=np.dstack([q(c) for c in ch]);o[A2:A2+2048,B2:B2+2048]=oldm;return o
tk=np.uint8(255*np.clip(tm[...,0],0,1)*.78);tk[~new]=0
a=ext(m1,[np.uint8(trk*.8),tk,np.zeros((N,N),np.uint8)]).astype(int);a[...,0]=np.where(q(ol)>60,0,a[...,0]);hard=q(np.maximum(grv,np.uint8(tar*.62)));a[...,0]=np.maximum(np.where(q(tar)>90,0,a[...,0]),hard);a[...,1]=np.where(np.maximum(q(verge),q(wet))>90,a[...,1]//4,a[...,1]);b=ext(m2,[np.maximum(np.maximum(fairs['fairway'],fairs['green']),fairs['tee']),fairs['bunker'],fairs['water']])
O=C+'viewer/assets/';Image.fromarray(np.uint8(np.clip(big,0,1)*255)).save(O+'ground.jpg',quality=88);Image.fromarray(np.uint8(a)).save(O+'mask.png');Image.fromarray(b).save(O+'mask2.png')
r_=np.random.default_rng(4);bk=np.full((512,512,3),(134,122,108),np.float32)   # brick, 1.8 m square, 24 courses
for j in range(24):
    for i in range(9): x=int((i-.5*(j%2))*512/8);c_=np.float32((136,80,62))*r_.uniform(.72,1.18)+r_.normal(0,5,3);bk[int(j*512/24)+2:int((j+1)*512/24)-1,max(x+2,0):max(x+62,0)]=c_
bk*=1+.1*G(r_.standard_normal((512,512)),1.2,mode='wrap')[...,None]*3;Image.fromarray(np.uint8(np.clip(bk,0,255))).save(O+'brick.jpg',quality=86)
gn=lambda s:(lambda a:a/a.std())(G(r_.standard_normal((512,512)),s,mode='wrap'));gr=np.float32((150,144,131))*(1+.07*gn(1)+.10*gn(14))[...,None];li=np.clip((gn(9)+.4*gn(3)-1.35)*3,0,1)[...,None];Image.fromarray(np.uint8(np.clip(gr*(1-li)+np.float32((205,203,194))*li,0,255))).save(O+'granite.jpg',quality=86)
# ---------- plants: keep land.py's, clear them off roads, drive, water and gate; add the new woods and road hedges
rng=np.random.default_rng(5);keep=[]
clr=unary_union([LineString(r['pts']).buffer(r['w']/2+(1.6 if r['kind']=='tar' else 1.3)) for r in RD]+[LineString(r['pts'][:,:2]).buffer(r['hw']+3.6) for r in RV]+[Point(GATE['c']).buffer(6)]+[LineString([b[:2],b[2:4]]).buffer(b[4]/2+1.5) for b in BR]);import shapely;from shapely.geometry import Polygon;clr=unary_union([clr,Polygon(apron).buffer(1.5)]);shapely.prepare(clr)
T0=L['trees'];on=shapely.contains_xy(clr,[t[0] for t in T0],[t[1] for t in T0]);keep=[t for t,c in zip(T0,on) if not c];print('plants moved off roads and water:',int(on.sum()),'of',len(T0))
dt=EDT(tree)*k2;occ=np.zeros((S,S),bool);newS=cv2.resize(np.uint8(new),(S,S),interpolation=cv2.INTER_NEAREST)>0;cand=np.argwhere(tree&newS);rng.shuffle(cand);med=np.median(V[tree]);lows=G(rng.standard_normal((S,S)),30);lows/=lows.std();rad=int(8.5/k2);yy,xx=np.ogrid[-rad:rad+1,-rad:rad+1];disc=yy*yy+xx*xx<=rad*rad;add=[]
for r_,c_ in cand[np.argsort(-np.minimum(dt[cand[:,0],cand[:,1]]+rng.random(len(cand))*2.5,5))]:
    if occ[r_,c_]: continue
    a0,b0_=max(r_-rad,0),max(c_-rad,0);v=occ[a0:r_+rad+1,b0_:c_+rad+1];v|=disc[a0-r_+rad:a0-r_+rad+v.shape[0],b0_-c_+rad:b0_-c_+rad+v.shape[1]];x,y=SX[r_,c_],SY[r_,c_]
    if clr.contains(Point(x,y)): continue
    n=lows[r_,c_]+rng.normal()*.6;con=V[max(r_-3,0):r_+4,max(c_-3,0):c_+4].mean()<med-4 and n>.35 or n>1.5;add.append([round(x,1),round(y,1),0,int(con),round(.75+.12*min(dt[r_,c_],4)+rng.uniform(-.12,.2),2),round(rng.random(),2)])
nt=len(add);gaps=unary_union([Point(p).buffer(11) for r in RD for p in(r['pts'][0],r['pts'][-1])]+[Point(GATE['c']).buffer(22)]+[LineString(H(i)).buffer(5) for i,e in osm.items() if e.get('geometry') and e.get('tags',{}).get('highway') in('service','track')])
for r in RD:       # hedge line both sides of the L3216, seen at the gate, 100 m east of it and at the club entrance
    if r['name']!='L3216': continue
    for sgn in(-1,1):
        l=LineString(r['pts']).offset_curve(sgn*(r['w']/2+3.2))
        for p in samp(l,2.4):
            if not gaps.contains(Point(p)) and not clr.contains(Point(p)): add.append([round(p[0]+rng.normal()*.25,1),round(p[1]+rng.normal()*.25,1),0,2,round(rng.uniform(.7,1.05),2),round(rng.random(),2)])
for k,(p,sg) in enumerate(zip(GATE['fence'],(1,-1))):   # laurel behind the timber fence, conifer and maples inside the gate, as pictured
    for q in samp(LineString(p).offset_curve(-3.1 if k==0 else 3.1),1.9): add.append([round(q[0],1),round(q[1],1),0,2,round(rng.uniform(.95,1.2),2),round(rng.random(),2)])
for x,y,k,z in((-810.6,-432,1,.62),(-806,-438,0,.8),(-824.5,-433,0,.95),(-828.5,-439,0,.85)): add.append([x,y,0,k,z,.4])
gx=lambda px,py:(-549+(1440-px)*.1135,5.2+(py-625)*.1135)   # garden plants read off the film frame seen straight down
GP=[(1060,960,0,.85),(1195,955,0,.85),(1220,290,0,.45),(1300,340,0,.4),(1330,440,0,.42),(1240,535,0,.36),(1275,450,0,.38),(1320,270,0,.36),(1200,235,0,.4),(1005,295,0,.42),(1262,575,2,1.2),(1340,520,2,1.5),(1350,360,2,1.4),(1230,370,2,1.4),(1360,250,2,1.2),(1290,560,2,1.1),(1100,245,2,.6),(535,440,0,.42),(530,668,2,.75),(540,722,2,.4),(665,855,0,.2),(1310,720,2,.7),(530,905,2,.8),(575,925,2,.7),(1600,662,2,1.15),(1590,545,2,1.2),(1535,460,2,.9),(1610,300,2,1.5),(1500,980,2,.9),(300,715,2,.8),(295,830,2,.8),(325,345,2,.8),(215,250,0,.4),(210,300,2,1.4),(110,345,0,.7),(130,205,0,.6),(410,105,2,.9)]+[(880-i*62,1075,0,.5+.04*(i%3)) for i in range(5)]
wr=np.random.default_rng(8)
for a,b,k,z in GP: add.append([*(round(v,1) for v in gx(a,b)),0,k,z,round(wr.random(),2)])
for x0,y0,x1,y1,n in((-441.9,14,-441.6,48,12),(-441.8,-40,-441.8,-2,10),(-486,47.9,-446,48,12),(-549,12,-549.8,44,8),(-540,-41.6,-502,-41,8)):   # low planting under the walls: placing is a guess
    for i in range(n): q=(i+wr.uniform(.1,.9))/n;add.append([round(x0+(x1-x0)*q,1),round(y0+(y1-y0)*q,1),0,2,round(wr.uniform(.28,.5),2),round(wr.random(),2)])
print('new trees',nt,'hedge plants',len(add)-nt)
I_=L['inner'];inn=lambda x,y:I_['x0']<x<I_['x0']+I_['n'][0]-1 and I_['y0']<y<I_['y0']+I_['n'][1]-1
# no crown over a road, a court or the entrance: what counts is the crown's reach, not the trunk (owner, 2027-01-02)
REACH=(7.6,5.,2.4,5.2);reach=lambda t:REACH[t[3]]*t[4]*(.9+.25*t[5])      # half widths and scale as in viewer/src/plants.js
ways=[LineString(r['pts']).buffer(r['w']/2) for r in RD if r['w']>2.2]+[LineString(H(i)).buffer(WAYW[e['tags']['highway']]/2) for i,e in osm.items() if i not in(146734101,146734649) and e.get('geometry') and e.get('tags',{}).get('highway') in WAYW]
ROADS=unary_union(ways+[Polygon(p).buffer(0) for p in [apron,*COURTS]]+[Polygon(np.vstack([chaikin(DRIVE[:21]),chaikin(DRIVE[21:])])).buffer(0)]);GA=unary_union([LineString([p for p in RD[[r['name'] for r in RD].index('Front drive')]['pts'] if np.hypot(*(p-GATE['c']))<130]),Point(GATE['c']).buffer(7)])
def over(ts): q=shapely.points([t[0] for t in ts],[t[1] for t in ts]);r=np.array([reach(t) for t in ts]);tall=np.array([t[3]!=2 for t in ts]);return (shapely.distance(q,ROADS)<r+np.where(tall,.8,.25))|tall&(shapely.distance(q,GA)<r+5)      # the way in from the gate is open to the sky
for l in(keep,add): b=over(l);print('crowns cleared off the roads:',int(b.sum()),'of',len(l));l[:]=[t for t,c in zip(l,b) if not c]
rz=[];ST=[(r,shapely.STRtree([Point(p[:2]) for p in r['pts']])) for r in RV]
for t in keep+add:
    if not inn(t[0],t[1]): t[2]=round(float(hz(t[0],t[1])[0]),2)
    rz.append(t)
# ---------- title lines
f=lambda A_:np.column_stack(ll2h(A_[:,0],A_[:,1]));PC={q['properties']['SP_ID']:transform(shape(q['geometry']),f) for q in json.load(open(C+'geo/parcels.json'))['features']}
HOUSE=5661144;OTH=[5661142,5661145,5661117,5661118,5661140,5661043,5661071,5661082,5661097,5659414,5659417,5659421,4915627]
assert PC[HOUSE].contains(Point(12,12))
def lines(g): g=linemerge(g) if g.geom_type!='LineString' else g;return [np.round(samp(l,max(2.,min(4.,l.length/2))),1).tolist() for l in getattr(g,'geoms',[g]) if l.length>1.5]
hb=PC[HOUSE].boundary;ob=unary_union([PC[i].boundary for i in OTH]).difference(hb.buffer(1.2));print('house title',round(PC[HOUSE].area/4046.86,2),'acres; others',round(unary_union([PC[i] for i in OTH]).area/4046.86,2))
js=lambda p,n=2:np.round(p,n).tolist()
# ---------- drive.png: distances from the gravel's edge, from the middle of the lane and from the courts' edge, .1 m a pixel (what each channel holds: viewer/src/gravel.js)
W_,H_=round((DB[2]-DB[0])/DR),round((DB[3]-DB[1])/DR);dp=lambda p:np.int32(np.column_stack([((np.asarray(p)[:,0]-DB[0])/DR-.5)*16,((DB[3]-np.asarray(p)[:,1])/DR-.5)*16]));db=box(*DB).buffer(8);px1=lambda q:(int((q[0]-DB[0])/DR),int((DB[3]-q[1])/DR));parts=lambda g:[q for q in getattr(g,'geoms',[g]) if q.length>.5]
LN=[(LineString(r['pts']),r['w']) for r in RD if r['kind']=='gravel' and LineString(r['pts']).intersects(db)]
for i,e in osm.items():      # the same mapped ways as land.py paints
    t=e.get('tags',{})
    if i!=146734649 and i not in{k for d in DEF for k in d[3]} and e.get('geometry') and t.get('highway') in('service','track','path','footway'):
        p=H(i)
        if LineString(p).intersects(db) and np.hypot(*(p.mean(0)+(20,-20)))>=115: LN.append((LineString(chaikin(p)),WAYW[t['highway']]))
on,ct,ln_,jn=(np.zeros((H_,W_),np.uint8) for _ in range(4));ml=np.full((H_,W_),255,np.uint8)
MEET=[p for k,(l,w) in enumerate(LN) for p in(l.coords[0],l.coords[-1]) if any(Point(p).distance(m)<w_/2 for m,w_ in LN[:k])]      # where a lane ends on another
for l,w in LN: cv2.polylines(ln_,[dp(l.coords)],False,255,round(w/DR),shift=4)
for p in MEET: cv2.circle(jn,px1(p),round(14/DR),255,-1)
ln_[(EDT(EDT(ln_==0)<2.5/DR)>2.5/DR)&(jn>0)]=255      # wheels cut the corners: the gravel swells to a 2.5 m radius where two lanes meet
on|=ln_;cv2.fillPoly(on,[dp(np.vstack([chaikin(DRIVE[:21]),chaikin(DRIVE[21:])]))],255,shift=4)
for p in COURTS: cv2.fillPoly(on,[dp(p)],255,shift=4);cv2.fillPoly(ct,[dp(p)],255,shift=4)
for k,(l,w) in enumerate(LN):      # the middle strip: the lesser lane's stops short of the other's wheel track, the greater one's opens at the mouth
    if w<2.5: continue
    for q in parts(l.difference(unary_union([m.buffer(1.9) for m,_ in LN[:k]]+[Point(p).buffer(2.6) for p in MEET]))): cv2.polylines(ml,[dp(q.coords)],False,0,1,shift=4)
sd_=lambda m:EDT(m)-EDT(~m)
on=G(np.float32(on)/255,5)>.5;ct=G(np.float32(ct)/255,3)>.5      # corners eased over half a metre
Image.fromarray(np.dstack([np.uint8(np.clip(128+sd_(on)*DR*40,0,255)),np.uint8(np.clip(EDT(ml)*DR*100,0,255)),np.uint8(np.clip(128-sd_(ct)*DR*40,0,255))])).save(O+'drive.png')
L['walls']=[]
L.update(drive=list(DB),cover=[round(float(v),3) for v in(X0,Y0,X1,Y1)],outer=dict(x0=float(ox[0]),y0=float(oy[0]),n=[len(ox),len(oy)],step=5,z=np.round(OZ,2).ravel().tolist()),trees=rz,
 estate=dict(rivers=[dict(name=r['name'],hw=r['hw'],pts=js(r['pts'])) for r in RV],roads=[dict(name=r['name'],kind=r['kind'],w=r['w'],pts=js(r['pts']),n=int(np.argmax([*shapely.contains_xy(Polygon(apron),r['pts']),True])) if r['name']=='Front drive' else len(r['pts'])) for r in RD],bridges=js(np.array(BR)),gate=GATE,club=CLUB,garden=WG,apron=apron,house=lines(hb),others=lines(ob)))
json.dump(L,open(O+'land.json','w'),separators=(',',':'));print('cover',L['cover'],'plants',len(rz))
