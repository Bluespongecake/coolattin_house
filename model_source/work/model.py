"""Plans + levels -> model.json: named solids for every wing/floor/element. Units m, z=0 at Main House L1 floor."""
import json,math,os,numpy as np
from shapely.geometry import Polygon,box,Point,LineString,MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
H=os.path.dirname(os.path.abspath(__file__))
PL={i:json.load(open(f'{H}/plan{i}.json')) for i in (1,2,3)}
off={1:0,2:737,3:0}
def P(i,x,y): o=PL[i]['origin'];return o[0]+(x+off[i])/26,o[1]-y/26
def PB(i,x0,y0,x1,y1): a=P(i,x0,y0);b=P(i,x1,y1);return box(min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1]))
def F1(px,py): return (275.5-px*72/110)/8.965,(py*72/110-106.9)/8.965      # from the 110-dpi sheet-1 raster
G_S=2.75                       # south forecourt level
LV={'MainHouse':{1:(0,3.5),2:(3.5,8.4),3:(8.4,12.4)},'EastWing':{1:(-.7,3.5),2:(3.5,8.5)},'WestWing':{1:(0,3.5),2:(3.5,7.3),3:(7.3,10.7)},
    'MiddleYard':{1:(0,3.3),2:(3.3,6.1)},'OuterYard':{1:(0,3.0),2:(3.0,5.3)}}
SL=.3
WIN={('MainHouse',1):(1.25,2.35),('MainHouse',2):(.66,3.37),('MainHouse',3):(.78,2.93),('EastWing',1):(1.0,2.9),('EastWing',2):(.7,3.3),
 ('WestWing',1):(1.0,2.7),('WestWing',2):(.9,3.1),('WestWing',3):(.65,2.55),('MiddleYard',1):(.95,2.4),('MiddleYard',2):(.75,2.2),('OuterYard',1):(.95,2.2),('OuterYard',2):(.6,1.8)}
DOOR={('MainHouse',2):2.55,('EastWing',2):2.6,('EastWing',1):2.5}
MHX=box(-3.2,-1.6,27.2,23.62);
REG={}
REG['MainHouse']=box(-4,-.05,28,23.64).difference(box(-10,22.9,-.02,24))
def reg(i):
    r={'MainHouse':REG['MainHouse']}
    r['WestWing']=unary_union([box(-9.62,22.9,0,48),box(0,23.64,4.12,48)]).difference(r['MainHouse'])
    r['EastWing']=unary_union([box(4.12,23.64,28,28),box(11.2,23.64,28,50)])
    r['MiddleYard']=box(-46.45,31.0 if i==1 else 30.4,-9.62,65).difference(box(xgW,62.6,xgE,65))
    r['OuterYard']=unary_union([box(-98.5,36.9,-46.45,58),box(-98.5,58,-64,65)])
    return r
xgW,xgE=-38.9,-17.0
def polys(g): return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>.004]
def ring(p): return [[round(x,4),round(y,4)] for x,y in list(p.exterior.coords)[:-1]]
def hol(p): return [[[round(x,4),round(y,4)] for x,y in list(r.coords)[:-1]] for r in p.interiors]
EL=[]   # elements: prisms grouped by wing/floor/kind
def add(w,f,k,g,z0,z1,mat=None,name=None):
    if z1-z0<.005: return
    for p in polys(g if hasattr(g,'geom_type') else Polygon(g)):
        EL.append(dict(wing=w,floor=f,kind=k,ext=ring(p),holes=hol(p),z0=round(z0,4),z1=round(z1,4),mat=mat,name=name))
mk=lambda i,L:unary_union([Polygon(p['ext'],p['holes']).buffer(0) for p in L])
WALL={i:mk(i,PL[i]['walls']) for i in PL};FOOT={i:mk(i,PL[i]['foot']) for i in PL}
_n=unary_union([PB(2,912,26,1104,43),PB(2,912,28,927,170)]).difference(unary_union([PB(2,948,20,986,50),PB(2,1037,20,1075,50),PB(2,905,60,930,104)]))
WALL[2]=WALL[2].union(_n)
for a_,b_,o_ in (((948,26),(986,43),(0,1)),((1037,26),(1075,43),(0,1)),((912,60),(927,104),(-1,0))):
    q_=PB(2,*a_,*b_);PL[2]['ops']=[o for o in PL[2]['ops'] if not q_.buffer(.1).contains(Point(o['c']))]
    PL[2]['ops'].append(dict(kind='window',quad=[list(c) for c in list(q_.exterior.coords)[:-1]],w=1.4,dep=.6,u=[abs(o_[1]),abs(o_[0])],out=list(o_),span=[],arc=0,c=list(q_.centroid.coords[0])))
FOOT[2]=FOOT[2].union(PB(2,912,26,1104,60))
_gate=box(P(2,582,0)[0],62.5,P(2,671,0)[0],66)
# ---- stairs (plan-image px) ------------------------------------------------
ST=[];HOLES={}
def flight(w,f,a,b,width,z0,z1,n,name,kind='stone'):   # a->b centreline of first..last nosing
    ST.append(dict(wing=w,floor=f,a=list(a),b=list(b),width=width,z0=z0,z1=z1,n=n,name=name,style=kind))
def hole(w,f,g): HOLES[(w,f)]=unary_union([HOLES.get((w,f),Polygon()),g])
def landing(w,f,g,z,name): add(w,f,'Stairs',g,z-.18,z,'stone',name)
def ustair(w,fl,B,z0,z1,axis,n,name,up=1):
    x0,y0,x1,y1=B.bounds;h=(z0+z1)/2
    if axis=='y':
        wd=(x1-x0)/2-.06;L=wd if up>0 else -wd;ys,ye=(y0,y1-wd) if up>0 else (y1,y0+wd)
        flight(w,fl,(x1-wd/2,ys),(x1-wd/2,ye),wd,z0,h,n//2,name+' lower');flight(w,fl,(x0+wd/2,ye),(x0+wd/2,ys),wd,h,z1,n-n//2,name+' upper')
        landing(w,fl,box(x0,min(ye,ye+L),x1,max(ye,ye+L)),h,name+' landing')
    else:
        wd=(y1-y0)/2-.06;L=wd if up>0 else -wd;xs,xe=(x0,x1-wd) if up>0 else (x1,x0+wd)
        flight(w,fl,(xs,y1-wd/2),(xe,y1-wd/2),wd,z0,h,n//2,name+' lower');flight(w,fl,(xe,y0+wd/2),(xs,y0+wd/2),wd,h,z1,n-n//2,name+' upper')
        landing(w,fl,box(min(xe,xe+L),y0,max(xe,xe+L),y1),h,name+' landing')
    hole(w,fl+1,B)
# main stair
r=4.9/32;z=3.5
a=P(2,1655,1459);b=P(2,1585,1459);w1=43/26
flight('MainHouse',2,a,b,w1,z,z+10*r,10,'MH-ST02 flight 1')
c0=P(3,446,837);c1=P(3,494,752);c2=P(3,562,710)
landing('MainHouse',2,box(c0[0],P(2,0,1480)[1],b[0],c0[1]).union(box(c0[0],b[1]-w1/2,b[0],b[1]+w1/2)),z+10*r,'MH-ST02 landing SW')
flight('MainHouse',2,((c0[0]+c1[0])/2,c0[1]),((c0[0]+c1[0])/2,c1[1]),c1[0]-c0[0],z+10*r,z+21*r,11,'MH-ST02 flight 2')
landing('MainHouse',2,box(c0[0],c1[1],c1[0]+.15,c2[1]),z+21*r,'MH-ST02 landing NW')
flight('MainHouse',2,(c1[0]+.15,(c1[1]+c2[1])/2),(c2[0],(c1[1]+c2[1])/2),c2[1]-c1[1],z+21*r,8.4,11,'MH-ST02 flight 3')
hole('MainHouse',3,PB(3,446,710,562,837).union(PB(3,494,750,592,837)))
ustair('MainHouse',1,PB(3,668,508,742,612),0,3.5,'y',20,'MH-ST03 L1-L2');ustair('MainHouse',2,PB(3,668,508,742,612),3.5,8.4,'y',28,'MH-ST03 L2-L3')
# east wing stair 8+9+9
r=4.2/26;z=-.7
ax,ay=P(2,1790,716);bx,_=P(2,1735,716);yw=66/26;sx0,sx1=P(2,1668,0)[0],P(2,1716,0)[0]
flight('EastWing',1,(ax,ay),(bx,ay),yw,z,z+8*r,8,'EW-ST001 flight 1')
Y=lambda v:P(2,0,v)[1]
landing('EastWing',1,box(sx0,Y(772),bx,Y(683)),z+8*r,'EW-ST001 landing 1')
flight('EastWing',1,((sx0+sx1)/2,Y(772)),((sx0+sx1)/2,Y(832)),sx1-sx0,z+8*r,z+17*r,9,'EW-ST001 flight 2')
landing('EastWing',1,box(sx0,Y(938),sx1,Y(832)),z+17*r,'EW-ST001 landing 2')
flight('EastWing',1,((sx0+sx1)/2,Y(938)),((sx0+sx1)/2,Y(998)),sx1-sx0,z+17*r,3.5,9,'EW-ST001 flight 3')
hole('EastWing',2,box(sx0,Y(998),sx1,Y(683)).union(box(sx0,Y(750),ax,Y(683))))
# MH/EW 0.7 m change of level at L1
sB=PB(1,3275*.62+840,1093,3275*.62+890,1113) if False else None
i1w=int(3275*.62)
q0=P(1,i1w+865,1090);q1=P(1,i1w+865,1114);flight('EastWing',1,(q0[0],q0[1]+.55),(q0[0],q0[1]-.35),1.9,-.7,0,4,'EW-L1003 steps')
ustair('MiddleYard',1,PB(2,608,772,651,872),0,3.3,'y',18,'MY-ST001');ustair('MiddleYard',1,PB(2,166,423,238,499),0,3.3,'x',18,'MY-ST002',-1);ustair('MiddleYard',1,PB(2,1028,423,1089,499),0,3.3,'x',18,'MY-ST01')
# ---- walls, openings, slabs per wing/floor ----------------------------------
WINS=[];DOORS=[];ROOMS=[]
def slices(o,z0,z1,spring,rise,n=14):  # solid above an arched head, as thin prisms across the opening
    a0,a1,b0,b1=o['A0'],o['A1'],o['B0'],o['B1']
    for k in range(n):
        t0,t1=k/n,(k+1)/n;tm=(t0+t1)/2;zz=spring+rise*math.sqrt(max(0,1-(2*tm-1)**2))
        q=Polygon([a0+(b0-a0)*t0,a0+(b0-a0)*t1,a1+(b1-a1)*t1,a1+(b1-a1)*t0]).buffer(0)
        yield q,zz,z1
def ends(o):
    u=np.array(o['u']);v=np.array([-u[1],u[0]]);c=np.array(o['c']);out=np.array(o['out']) if any(o['out']) else v
    Q=np.array(o['quad']);t=(Q-c)@u;s=(Q-c)@out
    # jamb A = smaller t; outer = larger s
    A=Q[np.argsort(t)[:2]];B=Q[np.argsort(t)[-2:]]
    f=lambda J:sorted(J,key=lambda p:-((p-c)@out))
    A=f(A);B=f(B);return dict(A0=A[0],A1=A[1],B0=B[0],B1=B[1],outv=out)
for i in (1,2,3):
    RG=reg(i)
    for w,rg in RG.items():
        if i not in LV[w]: continue
        z0,z1=LV[w][i];zt=z1-SL
        fo=FOOT[i].intersection(rg)
        if i==2 and w=='OuterYard': fo=unary_union([Polygon(p.exterior) for p in polys(WALL[2].intersection(rg).buffer(.8,join_style=2).buffer(-.8,join_style=2)) if p.area>8])
        if fo.area<3: continue
        wl=WALL[i].intersection(rg).intersection(fo.buffer(.03))
        ops=[]
        for o in PL[i]['ops']:
            if not rg.contains(Point(o['c'])) or not fo.buffer(.3).contains(Point(o['c'])): continue
            ops.append(o)
        q_=[Polygon(o['quad']).buffer(0) for o in ops]
        wl=wl.difference(unary_union(q_)) if q_ else wl
        low=(i==1 and w=='WestWing')
        if w=='MainHouse' and i==3:
            nb=box(2.52,-.3,3.92,.17);add(w,i,'Walls',wl.intersection(nb),z0,z0+.78);add(w,i,'Walls',wl.intersection(nb),z0+2.93,zt);wl=wl.difference(nb)
        add(w,i,'Walls',wl,z0,zt)
        for n,o in enumerate(ops):
            k=o['kind'];q=Polygon(o['quad']).buffer(0);e=ends(o);g=q
            nm=f'{w}-L{i}-{k}-{n}'
            wdt=float(np.hypot(*(e['B0']-e['A0'])))
            if k=='gap': k='window' if o['w']<1.9 and i>1 else 'gap'
            if k=='gap': add(w,i,'Walls',q,z0+2.3,zt);continue
            if k=='fire': add(w,i,'Walls',q,z0+1.05,zt);back=Polygon([e['A0'],e['B0'],e['B0']+(e['B1']-e['B0'])*.5,e['A0']+(e['A1']-e['A0'])*.5]).buffer(0);add(w,i,'Walls',back,z0,z0+1.05);continue
            if k=='intwindow' and o['w']>1.2 and w=='EastWing': k='cased'
            if k=='window' and w=='EastWing' and i==1 and o['w']>1.9: add(w,i,'Walls',q,z0+2.7,zt);continue
            if k in('window','intwindow'):
                s,h=WIN[(w,i)]
                if w=='MainHouse' and i==1 and o['c'][1]<.8: add(w,i,'Walls',q,z0,zt);continue      # opening buried under the south steps
                if k=='window' and i==1 and o['w']>2.0 and w in('OuterYard','MiddleYard'): add(w,i,'Walls',q,z0+2.7,zt);continue   # open cart bay
                arch=w=='EastWing' and i==2 and (o['c'][0]<13.2 or (o['c'][1]>39 and o['c'][0]<16.6))
                if w=='WestWing' and i==1 and o['c'][1]>41.5: s,h=1.0,2.8
                add(w,i,'Walls',q,z0,z0+s)
                if arch:
                    for qq,a,b in slices(e,z0+s,zt,z0+h-wdt/2,wdt/2): add(w,i,'Walls',qq,a,b)
                else: add(w,i,'Walls',q,z0+h,zt)
                WINS.append(dict(wing=w,floor=i,name=nm,a=e['A0'].tolist(),b=e['B0'].tolist(),out=e['outv'].tolist(),z0=z0+s,z1=z0+h,arch=arch,ext=k=='window',ai=e['A1'].tolist(),bi=e['B1'].tolist()))
            else:
                h=DOOR.get((w,i),2.1)
                if k=='extdoor': h={'MiddleYard':2.7,'MainHouse':3.55 if i==2 else 2.2,'EastWing':2.7}.get(w,2.3)
                gal=w=='MainHouse' and i==3 and 5.6<o['c'][0]<14.6 and 7.6<o['c'][1]<16.2 and o['w']>.8
                if gal:
                    hw=wdt/2
                    for qq,a,b in slices(e,z0,zt,z0+2.35,min(hw,.62)): add(w,i,'Walls',qq,a,b)
                else: add(w,i,'Walls',q,z0+h,zt)
                if k in('door','extdoor'): DOORS.append(dict(wing=w,floor=i,name=nm,a=e['A0'].tolist(),b=e['B0'].tolist(),ai=e['A1'].tolist(),bi=e['B1'].tolist(),out=e['outv'].tolist(),z0=z0,z1=z0+(2.35 if gal else h),ext=k=='extdoor',dbl=wdt>1.35,wide=wdt>2.0,fan=(w=='MainHouse' and i==2 and k=='extdoor')))
        hl=HOLES.get((w,i),Polygon())
        add(w,i,'FloorSlab',(fo.intersection(FOOT[i-1]) if i>1 and w=='MainHouse' else fo).difference(hl),z0-SL if i>1 else z0-.25,z0)
        top=max(LV[w]);low_top=None
        if i==top: add(w,i,'CeilingSlab',fo.difference(Point(P(3,540,795)).buffer(2.35,32) if w=='MainHouse' else Polygon()),zt,z1)
        elif i<top:   # any single-storey projection gets a flat lead roof + parapet
            up=unary_union([FOOT[j].intersection(reg(j)[w]) for j in (i+1,)])
            pr=fo.difference(up.buffer(.45,join_style=2)).buffer(-.25,join_style=2).buffer(.25,join_style=2)
            for p in polys(pr):
                if p.area>6 and w in('WestWing','EastWing'): add(w,'Roof','FlatRoof',p,z1-SL,z1,'lead','Flat roof');add(w,'Roof','Parapet',p.difference(p.buffer(-.35,join_style=2)).difference(up.buffer(.5)),z1,z1+.45,'ashlar')
        for rm in PL[i]['rooms']:
            p=Polygon(rm['poly'],rm['holes']).buffer(0)
            if p.area<1.2 or not rg.contains(p.representative_point()): continue
            if not fo.contains(p.representative_point()): continue
            ROOMS.append(dict(wing=w,floor=i,code=rm['code'],printed=rm['printed'],poly=rm['poly'],holes=rm['holes'],area=round(p.area,2),z0=z0,z1=zt,c=list(p.representative_point().coords[0])))
WINS.append(dict(wing='MainHouse',floor=3,name='MainHouse-L3-dummy',a=[2.52,0],b=[3.92,0],out=[0,-1],z0=8.4+.78,z1=8.4+2.93,arch=False,ext=True,dummy=True,ai=[2.52,.3],bi=[3.92,.3]))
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
# merge duplicate / missing codes
cnt={}
for r in ROOMS:
    if not r['code']: k=f"{r['wing']}{r['floor']}";cnt[k]=cnt.get(k,0)+1;r['code']={'MainHouse':'MH','EastWing':'EW','WestWing':'WW','MiddleYard':'MY','OuterYard':'OY'}[r['wing']]+f"-L{r['floor']}-u{cnt[k]:02d}";r['uncoded']=True
# ---- foundations down to the graded ground, SE retaining wall
for w_ in LV:
    f_=FOOT[1].intersection(reg(1)[w_]).buffer(.02);add(w_,1,'Foundation',f_.difference(f_.buffer(-.35,join_style=2)),-3.0,LV[w_][1][0]-.25,'cement' if w_=='MainHouse' else 'ashlar')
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
_nw=box(-9,-9,.6,60).union(box(-9,22.9,60,60));band('MainHouse',2,'Trim',M2,.07,-.4,4.02,'plinth',o_ew.union(porch).union(box(4,23.2,13,27)).union(box(.6,-9,60,22.9)));band('MainHouse',2,'Trim',M2,.07,-.4,4.02,'render',o_ew.union(porch).union(_nw));band('MainHouse',2,'Trim',M2,.12,4.02,4.15,'limestone',o_ew.union(porch).union(box(4,23.2,13,27)))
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
hip('OuterYard','South range roof',s[0]-1.6,s[1],s[2],s[3],3.0,1.95,gable=(1,1),ov=.2);hip('OuterYard','West range roof',w_[0],w_[1],w_[2],w_[3],3.0,1.95,gable=(1,1),ov=.2)
hip('OuterYard','North low roof',n1[0],n1[1],n1[2],n1[3],3.0,1.5,gable=(1,1),ov=.2);hip('OuterYard','Yard house roof',n2[0],n2[1],n2[2],n2[3],5.3,1.7,ov=.25)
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
for px,py in ((336,322),(560,322)): x,y=p3r(px,py);ch('OuterYard',x,(s[1]+s[3])/2,.9,.9,4.3,6.0,0)
for px,z0,z1 in ((168,3.9,5.6),(257,6.0,8.4),(411,6.0,8.4)): x,y=p3r(px,37);ch('OuterYard',x,(n1[1]+n1[3])/2,.75,1.1,z0,z1,2)
# ---- porticoes ------------------------------------------------------------------
PO=dict(south=dict(x=11.88,w=4.0,y=0,d=1.75,z0=G_S+.6,zc=6.85,cols=[10.62,13.14],apex=8.45))
nc=[F1(x,776) for x in (114,124,167,178)];PO['north']=dict(cols=[list(c) for c in nc],yb=F1(0,742)[1],z0=-.7,zc=3.0,ztop=3.5,zbal=4.4)
colm=[list(P(2,1511,1521)),list(P(2,1511,1653))]
# ---- free-standing site walls ------------------------------------------------------
built=unary_union([FOOT[1].intersection(r) for r in reg(1).values()]+[r for k,r in reg(1).items() if k in('MainHouse',)])
site=WALL[1].difference(built.buffer(.05)).difference(_gate).intersection(box(-99,-1,30,70))
for p in polys(site.buffer(-.04).buffer(.04)):
    if p.area<.25: continue
    c=p.representative_point();y=c.y
    if y<31.2 and c.x<-9: z0,z1,m=0,3.2,'rubble'            # terrace / retaining walls south of the yards
    elif y<1.2: z0,z1,m=1.5,4.0,'rubble'
    elif c.x>-9.7 and y>36 : z0,z1,m=-2.2,2.6,'mossy'
    else: z0,z1,m=-1.2,2.6,'rubble'
    add('SiteWalls',1,'Walls',p,z0,z1,m)
    if m=='mossy': add('SiteWalls',1,'Coping',p.buffer(.08,join_style=2),z1,z1+.18,'limestone')
# ---- porticoes, bridge, garden steps ----------------------------------------------
CY=[]
def cyl(w,x,y,r,z0,z1,mat='limestone',r1=None): CY.append(dict(wing=w,x=round(x,3),y=round(y,3),r=r,r1=r1 or r,z0=z0,z1=z1,mat=mat))
def column(w,x,y,r,z0,z1): add(w,'Portico','Portico',box(x-r*1.35,y-r*1.35,x+r*1.35,y+r*1.35),z0,z0+.16,'limestone');cyl(w,x,y,r*1.2,z0+.16,z0+.28);cyl(w,x,y,r,z0+.28,z1-.3,r1=r*.84);cyl(w,x,y,r*1.12,z1-.3,z1-.16);add(w,'Portico','Portico',box(x-r*1.3,y-r*1.3,x+r*1.3,y+r*1.3),z1-.16,z1,'limestone')
for k in range(5): e=.32*(4-k);add('MainHouse','Portico','Portico',box(10.0-e,-1.95-e,13.76+e,.0),G_S-.3 if k==0 else G_S+.15*k,G_S+.15*(k+1),'limestone')
for x in (10.55,13.21): column('MainHouse',x,-1.45,.21,3.5,6.75);add('MainHouse','Portico','Portico',box(x-.2,-.16,x+.2,0),3.5,6.75,'limestone')
add('MainHouse','Portico','Portico',box(10.25,-1.75,13.51,0),6.75,7.2,'limestone');add('MainHouse','Portico','Portico',box(10.0,-2.0,13.76,0),7.2,7.36,'limestone')
RF.append(dict(wing='MainHouse',name='Portico pediment',gable=True,mat='limestone',x0=10.1,x1=13.66,y=-1.85,n=-1,z=7.36,h=.95,raking=True))
roof('MainHouse','Portico roof',[(10.0,-1.7,7.36),(13.76,-1.7,7.36),(13.76,0,7.36),(10.0,0,7.36),(11.88,-1.7,8.42),(11.88,0,8.42)],[[3,2,1,0],[0,1,4],[1,2,5,4],[2,3,5],[3,0,4,5]],'lead')
nx0,nx1=min(c[0] for c in nc),max(c[0] for c in nc);ny=nc[0][1];nb=F1(0,744)[1]
for c in nc: column('EastWing',c[0],c[1],.24,-.7,3.0)
for k in range(6): e=.3*(5-k);add('EastWing','Portico','Portico',box((nx0+nx1)/2-1.55,ny-1.2,(nx0+nx1)/2+1.55,ny+.35+e),-1.6-.15*(k==0) + .15*k,-1.6+.15*(k+1),'granite')
add('EastWing','Portico','Portico',box(nx0-.4,nb-.6,nx1+.4,ny+.36),-1.9,-.7,'granite')
add('EastWing','Portico','Portico',box(nx0-.32,nb-.5,nx1+.32,ny+.3),3.0,3.42,'limestone');add('EastWing','Portico','Portico',box(nx0-.55,nb-.5,nx1+.55,ny+.52),3.42,3.6,'limestone')
pb=box(nx0-.35,nb-.3,nx1+.35,ny+.32);add('EastWing','Portico','Portico',pb.difference(box(nx0-.05,nb-1,nx1+.05,ny+.02)),3.6,4.45,'limestone');add('EastWing','Portico','Portico',pb.buffer(.07,join_style=2).difference(box(nx0-.12,nb-1,nx1+.12,ny-.05)),4.45,4.58,'limestone')
br=PB(2,609,888,652,1010);add('SiteWalls',1,'Coping',br,3.05,3.28,'limestone');flight('SiteWalls',1,(br.centroid.x,br.bounds[1]),(br.centroid.x,br.bounds[1]-1.8),br.bounds[2]-br.bounds[0],3.28,2.4,6,'Garden steps')
g=PB(2,1137,1093,1228,1158);flight('SiteWalls',1,(g.centroid.x,g.bounds[3]),(g.centroid.x,g.bounds[1]),g.bounds[2]-g.bounds[0],3.5,2.0,10,'West Wing garden steps')
for c in colm: cyl('MainHouse',c[0],c[1],.23,3.7,7.5,'white');add('MainHouse',2,'Joinery',box(c[0]-.32,c[1]-.32,c[0]+.32,c[1]+.32),3.5,3.72,'white');add('MainHouse',2,'Joinery',box(c[0]-.32,c[1]-.32,c[0]+.32,c[1]+.32),7.5,7.66,'white')
xb=colm[0][0];ya,yb_=sorted((colm[0][1],colm[1][1]));add('MainHouse',2,'Joinery',box(xb-.27,ya-1.0,xb+.27,yb_+1.0),7.66,8.1,'white')
# dome drum + skirtings and ceiling cornices
dc=P(3,540,795);dr=Point(dc);add('MainHouse','Roof','Dome',dr.buffer(2.42,32).difference(dr.buffer(2.3,32)),12.1,13.25,'white')
dq={i:unary_union([Polygon(o['quad']).buffer(.13,join_style=2) for o in PL[i]['ops'] if o['kind'] in('door','extdoor','cased','fire') or (o['kind']=='intwindow')]) for i in PL}
for r in ROOMS:
    if r['wing'] in('OuterYard',) or (r['wing']=='MiddleYard' and r['floor']==1): continue
    p=Polygon(r['poly'],r['holes']).buffer(0).buffer(-.01);i=r['floor'];hh=.24 if r['wing']=='MainHouse' and i==2 else .16
    hx=HOLES.get((r['wing'],i),Polygon()).buffer(.02)
    add(r['wing'],i,'Joinery',p.difference(p.buffer(-.025,join_style=2)).difference(dq[i]).difference(hx),r['z0'],r['z0']+hh,'white')
    if r['wing'] in('MainHouse','EastWing') and i>1 and r['area']>9 or (r['wing']=='EastWing' and r['area']>30):
        cz=r['z1'];hu=HOLES.get((r['wing'],i+1),Polygon()).buffer(.02)
        for d,a,b in ((.07,.3,.2),(.14,.2,.1),(.22,.1,0)): add(r['wing'],i,'Joinery',p.difference(p.buffer(-d,join_style=2)).difference(hu),cz-a,cz-b,'white')
from shapely.strtree import STRtree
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
    zf,zc=LV[k[0]][k[1]];_u[k]=(unary_union([p for a,b,p in v if a<=zf+.01]),unary_union([p for a,b,p in v if b>=zc-SL-.01]))
for e in EL:
    if e['kind'] in('FloorSlab','CeilingSlab'):
        g=Polygon(e['ext'],e['holes']).buffer(0);w,f=e['wing'],e['floor']
        if e['kind']=='FloorSlab': e['top']=cells(g.difference(_u[(w,f)][0]))
        below=(w,f-1) if e['kind']=='FloorSlab' else (w,f)
        e['bot']=cells(g.difference(_u[below][1])) if below in _u else []

for e in EL:
    pass
json.dump(dict(elements=EL,windows=WINS,doors=DOORS,stairs=ST,roofs=RF,cylinders=CY,chimneys=CH,portico=PO,intcols=colm,rooms=ROOMS,foot={w+str(i):[dict(ext=ring(p),holes=hol(p)) for p in polys(FOOT[i].intersection(reg(i)[w]))] for i in (1,2,3) for w in reg(i)},levels={k:{str(a):b for a,b in v.items()} for k,v in LV.items()},dome=dict(c=list(P(3,540,795)),r=2.3,z=12.7)),open(f'{H}/model.json','w'))
import collections;print(len(EL),'solids',len(WINS),'windows',len(DOORS),'doors',len(ROOMS),'rooms');print({k:round(sum(r['area'] for r in ROOMS if r['wing']==k)) for k in LV});print('EW x',ex0,exm,ex1,'N',eyn,eyN,'MY',yb,xW1,xE0,yr,'OY',s,w_,n1,n2)
