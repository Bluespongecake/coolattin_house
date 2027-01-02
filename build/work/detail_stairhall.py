"""Main stair hall MH-ST02 (L2 to the glazed dome) and East Wing north stair EW-ST001.
patch_model(G) runs inside model.py (shapely side: walls, slabs, records). build(g), skip(), roof_hole() run inside build.py (Blender side).
All sizes in metres. z of the hall is taken from the model's levels, so measured floor heights drop straight in."""
import math
# ============================================================ TABLE
# sources: [cam] solved camera bundle on the owner's photos (median 4.8 px); [A] SURVEY stair_dome.md; [B] SURVEY stairs_L1_L3.md, heights.md; [scan] tour floor plan 74.3 px/m;
#          [arch] family_level_stairwell_detail.jpeg, 2.30 mm per px at 1125 wide; [web] img/web_int_*_2026.jpg; [est] estimated by eye
REF=(6.32,8.50,13.57,15.16)             # x0,y0,x1,y1 of the hall in the frame the photo cameras were solved in (L3 plan sheet). fit() below moves the whole table to the gallery the model has now
XC,YS,YN,XE,XT=8.05,10.28,13.60,11.86,10.77   # stair free edge W; well S and N edges; gallery E strip edge; last riser. [cam] 8.09,10.27,13.56,11.86; [B] 10.8
N1,N2,N3=12,12,10                       # risers per flight: 34 in all, counted [A], [cam]
X1=11.36                                # first riser of flight 1 [cam], going .301 ([A] .315, [B] .31)
RAIL=.935                               # rail top above gallery floor [cam], [B] .93-.95
PITCH=.317                              # one bar + one ring panel [B] .33, W2/W3 have 4 panels in 1.27
ARCH=dict(hw=.637,T=2.255,ro=.808,pil=(.642,.807),plinth=(.612,.826),cap=(.610,.839),ph=.21)   # opening half width, springing above L3, outer radius [cam],[arch]; [B] springing 2.28, crown 3.03, outer width 1.64
#        wall centre depth-behind-face kind   hub  lunette-through   evidence
ARCHES=[('W',9.41,.725,'open','ring',True),   # W1 doorway to the west corridor [B][web]
        ('W',11.86,.725,'balcony','solid',True),('W',14.34,.71,'balcony','ring',True),   # W2 (owner's detail photo), W3 [B][web_int_family_gallery]
        ('S',7.35,.38,'door','ring',True),('S',9.95,.38,'blind','solid',True),('S',12.58,.38,'open','solid',True),   # S1; S2 owner's example; S3
        ('E',9.51,.33,'blind','ring',False),('E',11.83,.34,'open','ring',True),('E',14.23,.33,'blind','ring',False),   # E3, E2, E1 of survey B
        ('N',7.32,.40,'blind','ring',False),('N',9.95,.40,'blind','solid',False),('N',12.66,.83,'open','solid',True)]   # N1, N2 seen in img/L3_gallery_N_wall.jpg; N3 leaf deep in the passage
BLIND=.14                               # recess of blind panels [cam] .13-.19
FR,CO,PROJ=3.815,4.27,.247              # frieze bottom, cornice top above L3, projection: mean of [cam] 3.831/4.236 and [B] 3.80/4.35
COVE_A,COVE_TOP=1.10,5.11               # cove run; flat at [cam] 5.11, [B] 5.13
DOME=(9.996,11.903);R0,R1=1.905,1.736;ZG,ZH=5.70,6.50;NB=20   # centre, rim, glass edge radius [cam]; glass edge and hub heights: aerial pitch about 24 deg; [B] 5.6, 6.2; 20 bars counted [web]
def fit():                             # the gallery's wall faces in plan3.json (moved to the scan by CORE): on each side the face line with most wall on it
    import json,os
    try: R=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/plan3.json'))['rooms']
    except OSError: return REF
    r=next((r for r in R if r['code']=='MH-ST03'),None);out=[]
    if not r: return REF
    P=r['poly'];E=list(zip(P,P[1:]+P[:1]))
    for i,ref in enumerate(REF):
        k=i%2;L={}
        for a,b in E:
            if abs(a[k]-b[k])<.04 and abs(a[k]-ref)<.6: q=round((a[k]+b[k])/2,2);L[q]=L.get(q,0)+abs(a[1-k]-b[1-k])
        near_=lambda q:[(v,l) for v,l in L.items() if abs(v-q)<.08];q=max(L,key=lambda q:sum(l for _,l in near_(q)),default=None);out.append(ref if q is None else round(sum(v*l for v,l in near_(q))/sum(l for _,l in near_(q)),3))      # wall slightly out of true: mean
    return tuple(out)
HALL=fit()
mx=lambda x:round(HALL[0]+(x-REF[0])*(HALL[2]-HALL[0])/(REF[2]-REF[0]),4)
my=lambda y:round(HALL[1]+(y-REF[1])*(HALL[3]-HALL[1])/(REF[3]-REF[1]),4)
XC,X1,XT,XE=mx(XC),mx(X1),mx(XT),mx(XE);YS,YN=my(YS),my(YN);DOME=(mx(DOME[0]),my(DOME[1]));
def place(w,c,kind):                    # centre in the model's frame: openings that lead somewhere follow the plan's own opening when it is within .15; an arch never runs into the corner
    import json,os
    k=1 if w in'WE' else 0;c=my(c) if k else mx(c);f=HALL['WSEN'.index(w)];H_=os.path.dirname(os.path.abspath(__file__))+'/plan3.json';r=ARCH['ro']+.006
    if kind!='blind' and os.path.exists(H_):
        q=[o['c'][k] for o in json.load(open(H_))['ops'] if abs(o['c'][1-k]-f)<.75 and abs(o['c'][k]-c)<.15];c=min(q,key=lambda v:abs(v-c)) if q else c
    return round(min(max(c,HALL[k]+r),HALL[k+2]-r),4)
ARCHES=[(w,place(w,c,k),d,k,*q) for w,c,d,k,*q in ARCHES]
ROOFWELL=5.20                           # above L3: lead flat round the dome, so that the cove fits under it [est]; ridge is 15.15
FASCIA=.30                              # gallery edge [cam], [B] .28
#  L2 openings: wall, centre, half width, head, far face, leaf plane; [scan] positions, heads scaled from dining_room_entrance_detail.jpeg
#  far faces: flush with the rooms' walls beside them, or a line ran up the wall by each door (owner, 2027-01-02)
#  centres and widths: SURVEY/rooms_L2.json (Survey A, model frame); not moved by fit()
DOORS2=[('W',11.55,.500,2.00,5.29,5.94,'case'),   # study: under flight 2, so lower than the rest (img/L2_hall_W_study_door_stair.jpg) [est] head
        ('E',11.55,.55,2.30,14.369,14.27,'case'),('S',12.15,.55,2.30,7.3575,7.36,'case'),('N',7.10,.475,2.15,15.752,15.72,'case'),('N',12.75,.525,2.36,15.76,15.60,'tymp')]
FIRE=('N',9.90,.52,1.02,.38)           # chimneypiece opening [scan]; Joinery draws the chimneypiece
# ============================================================ common
WALLN={'W':(1,0),'E':(-1,0),'S':(0,1),'N':(0,-1)}
def face_xy(w,c): x0,y0,x1,y1=HALL;return {'W':(x0,c),'E':(x1,c),'S':(c,y0),'N':(c,y1)}[w]
def zrect(w,a,b,d0,d1):                  # plan rectangle: a..b along the wall, d0..d1 behind the hall face
    x0,y0,x1,y1=HALL
    return {'W':(x0-d1,a,x0-d0,b),'E':(x1+d0,a,x1+d1,b),'S':(a,y0-d1,b,y0-d0),'N':(a,y1+d0,b,y1+d1)}[w]
def depth2(w,far): x0,y0,x1,y1=HALL;return {'W':x0-far,'E':far-x1,'S':y0-far,'N':far-y1}[w]
inhall=lambda x,y,e=0:HALL[0]-e<x<HALL[2]+e and HALL[1]-e<y<HALL[3]+e
def thresholds(f): return [zrect(w,c-h,c+h,0,depth2(w,far)) for w,c,h,_,far,_,_ in DOORS2]+[zrect(*(FIRE[0],FIRE[1]-FIRE[2],FIRE[1]+FIRE[2]),0,FIRE[4])] if f==2 else [zrect(w,c-ARCH['hw'],c+ARCH['hw'],0,d) for w,c,d,k,_,_ in ARCHES if k!='blind']
def near(it,x,y,t=.25):
    a,b=it.get('a'),it.get('b')
    return a and b and abs((a[0]+b[0])/2-x)<t and abs((a[1]+b[1])/2-y)<t
def put(EL,w,f,k,g,z0,z1,mat=None,name=None):   # like model.py's add(), but keeps thin slices
    if z1-z0<.005: return
    for p in getattr(g,'geoms',[g]):
        if p.geom_type=='Polygon' and p.area>1e-5: EL.append(dict(wing=w,floor=f,kind=k,ext=[[round(x,4),round(y,4)] for x,y in list(p.exterior.coords)[:-1]],holes=[[[round(x,4),round(y,4)] for x,y in list(q.coords)[:-1]] for q in p.interiors],z0=round(z0,4),z1=round(z1,4),mat=mat,name=name))
# ============================================================ model.py side
def patch_model(G):
    from shapely.geometry import box,Polygon,Point
    from shapely.ops import unary_union
    EL,WINS,DOORS,ST,ROOMS,LV,add,polys,ring,hol=[G[k] for k in('EL','WINS','DOORS','ST','ROOMS','LV','add','polys','ring','hol')]
    Hb=box(*HALL);F2,F3=LV['MainHouse'][2][0],LV['MainHouse'][3][0];SL=G['SL'];zt={2:F3-SL,3:LV['MainHouse'][3][1]-SL}
    void=box(HALL[0],YS,XT,HALL[3]).union(box(HALL[0],YS,XE,YN));G['HOLES'][('MainHouse',3)]=G['HOLES'][('MainHouse',3)].difference(Hb.buffer(.6)).union(void)
    op={2:[],3:[]};A=ARCH;hw=A['hw']+.022                      # openings to cut: (wall, centre, half zone, depth, [(shape, half width, head, from depth, to depth)])
    for w,c,h,head,far,leaf,k in DOORS2: op[2].append((w,c,h,depth2(w,far),[('flat',h+.022,head+.022,0,9)]))      # clear of the sunk panels of the lining
    w,c,h,head,d=FIRE;op[2].append((w,c,h,d,[('flat',h,head,0,9)]))
    for w,c,d,k,hub,thru in ARCHES:
        op[3].append((w,c,A['ro'],d,[('flat',hw,A['T'],0,9 if k!='blind' else BLIND+.02),('arch',hw,A['T'],0,9 if thru else .25)]))
    ZM={2:.28,3:.03};FL={f:unary_union([Hb]+[box(*q) for q in thresholds(f)]) for f in(2,3)}      # J2 fix: widen L2 rebuilt piers to close old wider plan opening slots
    out=[]
    for e in EL:                                              # everything the generic model put inside the hall goes
        if e['wing']!='MainHouse': out.append(e);continue
        g=Polygon(e['ext'],e['holes']).buffer(0);f,k=e['floor'],e['kind']
        if k=='Dome' or (k=='Stairs' and (e['name'] or '').startswith('MH-ST02')): continue
        if k=='Joinery' and f in(2,3) and g.intersection(Hb.buffer(.3)).area>.5*g.area: continue
        keep=g
        if k=='Walls' and f in(2,3): keep=g.difference(unary_union([Hb.buffer(.12,join_style=2)]+[box(*zrect(w,c-h-ZM[f],c+h+ZM[f],-.6,d)) for w,c,h,d,_ in op[f]])).buffer(-.02,join_style=2).buffer(.02,join_style=2)      # no slivers of the old wall behind the new
        elif k=='CeilingSlab' and f==3: keep=g.difference(Hb)
        elif k=='FloorSlab' and f in(2,3):
            for p in polys(g.difference(FL[2] if f==2 else FL[3].union(Hb.buffer(.15,join_style=2)))): out.append(dict(e,ext=ring(p),holes=hol(p)))
            continue
        if keep.equals(g): out.append(e)
        else:
            for p in polys(keep): out.append(dict(e,ext=ring(p),holes=hol(p)))
    EL[:]=out
    add('MainHouse',2,'FloorSlab',FL[2],F2-SL,F2,name='MH-ST02 floor');add('MainHouse',3,'FloorSlab',FL[3].union(Hb.buffer(.15,join_style=2)).difference(void),F3-SL,F3,name='MH-ST02 gallery')
    for f,z0 in((2,F2),(3,F3)):
        band=Hb.buffer(.12,join_style=2).difference(Hb)
        add('MainHouse',f,'Walls',band.difference(unary_union([box(*zrect(w,c-h-ZM[f],c+h+ZM[f],0,d)) for w,c,h,d,_ in op[f]])),z0,zt[f])
        for w,c,h,d,cuts in op[f]:
            br=sorted({0,d}|{min(x,d) for _,_,_,a,b in cuts for x in(a,b)});n=40
            xs=sorted({c-h-ZM[f],c+h+ZM[f]}|{c+s*u for _,u,_,_,_ in cuts for s in(1,-1)}|({c+u*math.cos(math.pi*i/n) for t,u,_,_,_ in cuts if t=='arch' for i in range(1,n)}))
            for d0,d1 in zip(br,br[1:]):
                for a,b in zip(xs,xs[1:]):
                    if b-a<1e-4: continue
                    m=(a+b)/2;cut=[(t,z0+hd+(math.sqrt(max(0,u*u-min(abs(a-c),abs(b-c))**2)) if t=='arch' else 0),hd) for t,u,hd,q0,q1 in cuts if abs(m-c)<u and q0<=d0+1e-6 and d1<=q1+1e-6]
                    top=max([z0]+[q[1] for q in cut]);R=box(*zrect(w,a,b,d0,d1))
                    if cut and all(q[0]=='arch' for q in cut): put(EL,'MainHouse',f,'Walls',R,z0,z0+cut[0][2])     # blind panel below an open lunette
                    put(EL,'MainHouse',f,'Walls',R,top,zt[f])
    for w,c,d,k,*_ in ARCHES:
        if w=='E' and k=='blind':                         # drawn borrowed light, now a shallow niche in the bedroom behind: close its back, and give it a level head instead of the arch's stepped one
            add('MainHouse',3,'Walls',box(*zrect(w,c-.75,c+.75,d-.01,d+.04)),F3,zt[3]);add('MainHouse',3,'Walls',box(*zrect(w,c-.38,c+.38,d+.03,14.107-HALL[2])),F3+2.55,zt[3])
    zc=F3+CO+.02;add('MainHouse',3,'Walls',Hb.buffer(.3,join_style=2).difference(Hb),LV['MainHouse'][3][1],zc,name='MH-ST02 upstand')
    # records
    def kill(d):
        if d['wing']!='MainHouse' or d['floor'] not in(2,3): return False
        m=Point((d['a'][0]+d['b'][0])/2,(d['a'][1]+d['b'][1])/2)
        return any(box(*zrect(w,c-1.0,c+1.0,-.6,min(dd+.08,.75))).contains(m) for w,c,h,dd,_ in op[d['floor']])
    WINS[:]=[d for d in WINS if not kill(d)];old=((12.38,7.33),(6.79,14.84),(5.94,11.54),(12.73,15.54),(14.37,11.56))         # leaves of E2 (14.36,11.84) and N3 (12.72,16.0) stand beyond the arch and stay
    DOORS[:]=[d for d in DOORS if not kill(d) and not(d['wing']=='MainHouse' and d['floor']==2 and any(near(d,*q,.35) for q in old))]
    def door(f,w,c,h,z0,z1,D,dbl):
        n=WALLN[w];x,y=face_xy(w,c);u=(-n[1],n[0]);P=lambda s,d:[x+u[0]*s-n[0]*d,y+u[1]*s-n[1]*d]
        DOORS.append(dict(wing='MainHouse',floor=f,name=f'MainHouse-L{f}-door-SH-{w}{c:.1f}',a=P(-h,D),b=P(h,D),ai=P(-h,0),bi=P(h,0),out=[-n[0],-n[1]],z0=z0,z1=z1,ext=False,dbl=dbl,arcs=2 if dbl else 1,wide=False,fan=False,hall=True))
    for w,c,h,head,far,leaf,k in DOORS2: door(2,w,c,h,F2,F2+head,depth2(w,leaf),w=='E' or (w=='N' and c>10))     # J2 fix: Dining Room & north hall corridor doors are pairs
    for w,c,d,k,_,_ in ARCHES:
        if k=='door': door(3,w,c,A['hw'],F3,F3+A['T']-.08,d,False)
    r=(F3-F2)/(N1+N2+N3);ST[:]=[s for s in ST if not s['name'].startswith('MH-ST02')];x0,y0,x1,y1=HALL
    fl=lambda a,b,w,i,n,nm:ST.append(dict(wing='MainHouse',floor=2,a=a,b=b,width=w,z0=F2+i*r,z1=F2+(i+n)*r,n=n,name='MH-ST02 '+nm,style='stone'))
    fl([X1,(y0+YS)/2],[XC-(X1-XC)/(N1-1),(y0+YS)/2],YS-y0,0,N1,'flight 1');fl([(x0+XC)/2,YS],[(x0+XC)/2,YN+(YN-YS)/(N2-1)],XC-x0,N1,N2,'flight 2');fl([XC,(y1+YN)/2],[XT+(XT-XC)/(N3-1),(y1+YN)/2],y1-YN,N1+N2,N3,'flight 3')     # the last step is the landing
    G['landing']('MainHouse',2,box(x0,y0,XC,YS),F2+N1*r,'MH-ST02 landing SW');G['landing']('MainHouse',2,box(x0,YN,XC,y1),F2+(N1+N2)*r,'MH-ST02 landing NW')
    for rm in ROOMS:
        if rm['wing']=='MainHouse' and rm['floor'] in(2,3) and Polygon(rm['poly']).buffer(0).intersection(Hb).area>.6*Hb.area: rm.update(poly=ring(Hb),holes=[],area=round(Hb.area if rm['floor']==2 else Hb.difference(void).area,2),z1=round(zc,3) if rm['floor']==3 else F3,c=[12.7,11.0])
    for q in G['RF']:
        if q['name']=='Main hipped roof':
            for v in q['v'][8:]: v[2]=F3+ROOFWELL
    try: import stairhall_ew
    except ImportError: return
    stairhall_ew.patch_model(G)
# ============================================================ build.py side
def grid(p):                                                   # upright rectangle -> cells on one grid shared by the whole house, so that light joins up from face to face; else None
    if abs(p[0][2]-p[1][2])+abs(p[2][2]-p[3][2])+math.dist(p[0][:2],p[3][:2])+math.dist(p[1][:2],p[2][:2])>1e-6: return None
    k=0 if abs(p[1][0]-p[0][0])>abs(p[1][1]-p[0][1]) else 1
    def cuts(a,b): lo,hi=sorted((a,b));q=[i*.8 for i in range(math.ceil((lo+.12)/.8),math.floor((hi-.12)/.8)+1)];return [0]+sorted((v-a)/(b-a) for v in q)+[1]
    U,W=cuts(p[0][k],p[1][k]),cuts(p[0][2],p[3][2]);f=lambda u,w:(p[0][0]+(p[1][0]-p[0][0])*u,p[0][1]+(p[1][1]-p[0][1])*u,p[0][2]+(p[3][2]-p[0][2])*w)
    return [[f(a,c),f(b,c),f(b,d),f(a,d)] for a,b in zip(U,U[1:]) for c,d in zip(W,W[1:])]
def skip(kind,it):
    if kind in('dome','rail'): return True
    nm=(it.get('name') or '') if isinstance(it,dict) else ''
    if kind=='stair': return nm.startswith(('MH-ST02','EW-ST001'))
    if kind=='element': return it['kind']=='Stairs' and nm.startswith(('MH-ST02','EW-ST001'))
    if kind=='door': return bool(it.get('hall'))              # frame only: the leaf still comes from the generic builder
    if kind=='window': return bool(it.get('ew'))
    return False
def roof_hole(i):                                              # holes in the flat faces of the Main hipped roof: 0 = eaves soffit, 1 = lead well
    x0,y0,x1,y1=HALL;e=.29
    if i==0: return [(x0-e,y0-e),(x1+e,y0-e),(x1+e,y1+e),(x0-e,y1+e)]
    return [(DOME[0]+2.0*math.cos(2*math.pi*k/64),DOME[1]+2.0*math.sin(2*math.pi*k/64)) for k in range(64)]
ORN={'sh_guil':.16,'sh_hfrieze':.34,'sh_leaf':.045,'sh_dent':.036,'sh_flute':.05}      # pattern period along the run; the height always fills the band
MTS=dict(sh_yellow2=('j_wash',2.6,(1,.81,.36),.9),sh_yellow3=('j_wash',2.6,(1,.81,.36),.9),sh_hex=('sh_hex',1,(1,1,1),.62),sh_boards=('sh_boards',2.4,(1,1,1),.8),sh_cove=(None,1,(.50,.49,.465),.95),sh_step=('sh_step',1.6,(1,1,1),.75),sh_soffit=('sh_step',1.6,(.86,.84,.85),.9),
 sh_ochre=('sh_ochre',2.6,(1,1,1),.95),sh_guil=('sh_guil',1,(1,1,1),.6),sh_hfrieze=('sh_hfrieze',1,(1,1,1),.6),sh_leaf=('sh_leaf',1,(1,1,1),.6),sh_dent=('sh_dent',1,(1,1,1),.6),sh_flute=('sh_flute',1,(1,1,1),.6),sh_pil=('sh_pil',1,(1,1,1),.55),sh_capleaf=('sh_capleaf',1,(1,1,1),.6),sh_dfrieze=('sh_dfrieze',1,(1,1,1),.6),
 sh_white=(None,1,(.83,.82,.78),.5),sh_black=(None,1,(.03,.03,.033),.45),sh_mahog=(None,1,(.062,.021,.011),.26),sh_dark=(None,1,(.05,.045,.04),.9),sh_brass=(None,1,(.45,.33,.12),.35),sh_sienna=(None,1,(.62,.52,.33),.3),sh_soot=(None,1,(.012,.011,.010),.9))
WH='sh_white'
def kit(g):
    V=g['Vector'];Z=V((0,0,1));B=g['B']
    class SB(B):                                               # adds lofts, mitred runs and panelled faces; welds and smooths on export
        def __init__(s): super().__init__(False)
        def loft(s,rows,mats,U=None,flip=False):               # normal = along the rows x along the profile
            for i in range(len(rows)-1):
                a,b=rows[i],rows[i+1]
                for j in range(len(a)-1):
                    m=mats if isinstance(mats,str) else mats[j]
                    if m is None: continue
                    p=[a[j],b[j],b[j+1],a[j+1]];uv=None
                    if m in ORN: k=ORN[m];u0,u1=(U[i]/k,U[i+1]/k) if U else (0,1);uv=[(u0,0),(u1,0),(u1,1),(u0,1)]
                    if (p[0]-p[1]).length<1e-6: p=p[1:];uv=uv and uv[1:]
                    elif (p[2]-p[3]).length<1e-6: p=p[:3];uv=uv and uv[:3]
                    if flip: p=p[::-1];uv=uv and uv[::-1]
                    s._f(p,m,uv)
        def run(s,pts,prof,z,mats,closed=False,step=.7):       # moulding along a plan polyline, its out side on the right; prof = (out, up) from bottom to top
            P=[V((p[0],p[1],0)) for p in pts];n=len(P);seg=n if closed else n-1;D=[(P[(i+1)%n]-P[i]).normalized() for i in range(seg)];R=[d.cross(Z) for d in D]
            def mit(i):
                if not closed and i==0: return R[0]
                if not closed and i==n-1: return R[-1]
                a,b=R[(i-1)%seg],R[i%seg];q=(a+b);return q/max(.2,q.dot(a))
            u=0
            for i in range(seg):
                a,b=P[i],P[(i+1)%n];L=(b-a).length;k=max(1,math.ceil(L/step));ma,mb=mit(i),mit((i+1)%n);rows=[]
                for t in range(k+1): t/=k;o=a.lerp(b,t);q=ma.lerp(mb,t);rows.append([o+q*d+Z*(z+h) for d,h in prof])
                s.loft(rows,mats,[u+L*t/k for t in range(k+1)]);u+=L
        def pan(s,fr,x0,y0,x1,y1,cols,rows,m,dep=.014,bv=.016): # flat face with sunk panels; fr(a,b,c) -> point, right-handed, c = out
            X=sorted({x0,x1}|{q for c in cols for q in c});Y=sorted({y0,y1}|{q for c in rows for q in c})
            for a,b in zip(X,X[1:]):
                for c,d in zip(Y,Y[1:]):
                    if any(p[0]-1e-6<=a and b<=p[1]+1e-6 for p in cols) and any(p[0]-1e-6<=c and d<=p[1]+1e-6 for p in rows):
                        o=[(a,c),(b,c),(b,d),(a,d)];i=[(a+bv,c+bv),(b-bv,c+bv),(b-bv,d-bv),(a+bv,d-bv)]
                        for k in range(4): j=(k+1)%4;s._f([fr(*o[k],0),fr(*o[j],0),fr(*i[j],-dep),fr(*i[k],-dep)],m)
                        s._f([fr(*q,-dep) for q in i],m)
                    else: s._f([fr(a,c,0),fr(b,c,0),fr(b,d,0),fr(a,d,0)],m)
        def obj(s,name,par,origin=None,smooth=False):
            ob=super().obj(name,par,origin,False)
            if ob:
                import bmesh;me=ob.data;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-4);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-5);bm.to_mesh(me);bm.free();me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(38))
            return ob
    return V,Z,SB
def balusters(V,Z):
    U0=[(0,0)]*4
    def ring4(b,c,a,w,r1,r0,m,n=12,z=Z):                        # flat iron ring standing in the plane (a, z), w = half thickness = a x z
        q=[(math.cos(2*math.pi*i/n),math.sin(2*math.pi*i/n)) for i in range(n+1)]
        for (x,y),(x2,y2) in zip(q,q[1:]):
            o,o2,i,i2=[c+a*(e*r)+z*(f*r) for e,f,r in((x,y,r1),(x2,y2,r1),(x,y,r0),(x2,y2,r0))]
            b._f([i+w,o+w,o2+w,i2+w],m,U0);b._f([i2-w,o2-w,o-w,i-w],m,U0);b._f([o2-w,o2+w,o+w,o-w],m,U0);b._f([i-w,i+w,i2+w,i2-w],m,U0)
    def stick(b,p,h,a,wa,wb,m='sh_black'):                      # upright bar without caps
        n=a.cross(Z);c=[p-a*wa-n*wb,p-a*wa+n*wb,p+a*wa+n*wb,p+a*wa-n*wb];c=c if (c[1]-c[0]).cross(c[2]-c[0]).z>0 else c[::-1]
        for i in range(4): q,r=c[i],c[(i+1)%4];b._f([q,r,r+Z*h,q+Z*h],m,U0)
    def panel(b,p,h,a,sl=0):                                    # two uprights with a column of rings [web] L3_gallery_2026, [B] 10 rings, .11 wide
        for s in(-1,1): stick(b,p+a*(s*.0505),h+sl*s*.05,a,.0065,.008)
        n=int(h/.0865);gap=(h-n*.0865)/2;w=a.cross(Z)*.006
        for k in range(n): ring4(b,p+Z*(gap+.0865*(k+.5)),a,w,.0445,.0325,'sh_black')
        if gap>.012:
            for zc in(gap*.5,h-gap*.5): b.box(p-a*.044-w+Z*(zc-.003),a*.088,w*2,Z*.006,'sh_black')
    return ring4,stick,panel
RAILP=[(-.034,-.020),(-.026,-.048),(.026,-.048),(.034,-.020),(.030,-.004),(.016,.0),(-.016,.0),(-.030,-.004)]    # mahogany section, origin at the top [est] from dining and gallery photos
def handrail(b,pts,V,Z,prof=RAILP,m='sh_mahog'):
    P=[V(p) for p in pts];rows=[]
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();sd=V((t.x,t.y,0)).normalized().cross(Z);up=sd.cross(t)
        rows.append([p+sd*x+up*y for x,y in prof+prof[:1]])
    b.loft(rows,m);b._f(rows[0][:-1],m);b._f(rows[-1][:-1][::-1],m)
def corner(a,c,b_,r,n=6):                                      # rounded plan corner as points
    (ax,ay),(cx,cy),(bx,by)=a,c,b_;la,lb=math.hypot(ax-cx,ay-cy),math.hypot(bx-cx,by-cy);p=(cx+(ax-cx)/la*r,cy+(ay-cy)/la*r);q=(cx+(bx-cx)/lb*r,cy+(by-cy)/lb*r)
    return [((1-t)**2*p[0]+2*t*(1-t)*cx+t*t*q[0],(1-t)**2*p[1]+2*t*(1-t)*cy+t*t*q[1]) for t in[i/n for i in range(n+1)]]
def gaps(lo,hi,G_):                                            # free stretches of a wall between openings
    r=[];a=lo
    for p,q in sorted((max(p,lo),min(q,hi)) for p,q in G_ if q>lo and p<hi):
        if p-a>.03: r.append((a,p))
        a=max(a,q)
    if hi-a>.03: r.append((a,hi))
    return r
NOSE=[(0,-.052),(.010,-.048),(.013,-.036),(.026,-.032),(.034,-.022),(.034,-.012),(.026,-.002),(.018,0),(0,0)]      # tread nosing [est]
SKIRT2=[(.022,0),(.022,.165),(.030,.170),(.030,.180),(.018,.196),(.010,.215),(0,.22)]            # .22 high, scaled from dining_room_entrance_detail.jpeg
SKIRT3=[(.020,0),(.020,.155),(.028,.160),(.024,.180),(.010,.205),(0,.21)]                        # level with the plinths, [B] .21
def fans(b,V,zones,drop=None,cuts=()):                                 # replaces the wall face round each arch by rings of cells that follow the curve, so that baked light has no streaks
    old=[];off=0
    for q,m in zip(b.f,b.m): old.append(([V(b.v[j]) for j in q],b.ms[m],b.uv[off:off+len(q)]));off+=len(q)
    b.v,b.f,b.m,b.uv=[],[],[],[];Z=V((0,0,1))
    def cell(O,S,n,m,P): K=MTS[m][1] if m in MTS else 1;t=V((-n.y,n.x,0));W=[O+S*s+Z*z for s,z in P];b._f(W,m,[(e.dot(t)/K,e.z/K) for e in W])
    for O,N,sl,zl in cuts:                                      # split a wall plane where a moulding ends, so that no visible cell has all its corners in the dark behind one
        S=Z.cross(N);new=[]
        for p,m,uv in old:
            n=(p[1]-p[0]).cross(p[2]-p[0])
            if len(p)!=4 or n.length<1e-9 or n.normalized().dot(N)<.99 or abs((sum(p,V((0,0,0)))/4-O).dot(N))>.004: new.append((p,m,uv));continue
            s=[(e-O).dot(S) for e in p];z=[e.z-O.z for e in p];C=[]
            for a,c,L in((min(s),max(s),sl),(min(z),max(z),zl)): C.append([a]+sorted(q for q in L if a+.015<q<c-.015)+[c])
            if len(C[0])+len(C[1])==4: new.append((p,m,uv));continue
            K=MTS[m][1] if m in MTS else 1;t=V((-n.normalized().y,n.normalized().x,0))
            for a,c in zip(C[0],C[0][1:]):
                for d,e in zip(C[1],C[1][1:]): P=[O+S*u+Z*w for u,w in((a,d),(c,d),(c,e),(a,e))];new.append((P,m,[(q.dot(t)/K,q.z/K) for q in P]))
        old=new
    for p,m,uv in old:
        n=(p[1]-p[0]).cross(p[2]-p[0]);c=sum(p,V((0,0,0)))/len(p)
        if n.length<1e-9: continue
        n.normalize()
        if drop and drop(c,n): continue
        for O,N,a0,a1,h,ro,mat in zones:
            if n.dot(N)<.99 or abs((c-O).dot(N))>.004: continue
            S=Z.cross(N);s=[(e-O).dot(S) for e in p];z=[e.z-O.z for e in p];s0,s1,z0,z1=min(s),max(s),min(z),max(z);u0,u1,w0,w1=max(s0,a0),min(s1,a1),max(z0,0),min(z1,h)
            if u1-u0<1e-4 or w1-w0<1e-4: continue
            for q0,q1,r0,r1 in((s0,u0,z0,z1),(u1,s1,z0,z1),(u0,u1,z0,w0),(u0,u1,w1,z1)):
                if q1-q0>1e-4 and r1-r0>1e-4: cell(O,S,N,m,[(q0,r0),(q1,r0),(q1,r1),(q0,r1)])
            break
        else: b._f(p,m,uv)
    for O,N,a0,a1,h,ro,mat in zones:
        S=Z.cross(N);th=sorted({math.pi*i/32 for i in range(33)}|{math.atan2(h,a1),math.atan2(h,a0)});G=[]
        for t in th:
            x,y=math.cos(t),math.sin(t);R=min(a1/x if x>1e-9 else 9,a0/x if x<-1e-9 else 9,h/y if y>1e-9 else 9);r=min(ro-.01,R);G.append([((r+(R-r)*k)*x,(r+(R-r)*k)*y) for k in(0,.12,.45,1)])
        for a,c in zip(G,G[1:]):
            for j in range(3):
                P=[q for i,q in enumerate([a[j],a[j+1],c[j+1],c[j]])];P=[q for i,q in enumerate(P) if math.dist(q,P[i-1])>1e-5]
                if len(P)>2: cell(O,S,N,mat,P)
STUDY='8d6c4f'                          # the Study's floor colour, rooms_L2.json
def finishes(g,V):                                             # recolour the generic walls and floors of the hall
    bs=g['bs']
    for f in(2,3):
        for k in('Walls','FloorSlab','CeilingSlab'):
            b=bs.get(('MainHouse',f,k))
            if not b: continue
            off=0;TH=thresholds(f)
            for i,q in enumerate(b.f):
                o0=off;off+=len(q);p=[V(b.v[j]) for j in q];c=sum(p,V((0,0,0)))/len(p)
                if k=='FloorSlab':                             # a floor cell notched round a doorway has its middle by area, not by corners: the hall's flags lay out over the Billiards Room's boards (owner, 2027-01-02)
                    t=[(.5*((u-p[0]).cross(v-p[0])).z,(p[0]+u+v)/3) for u,v in zip(p[1:],p[2:])];A=sum(a for a,_ in t);c=sum((m*a for a,m in t),V((0,0,0)))/A if abs(A)>1e-6 else c
                if not inhall(c.x,c.y,.004) and not(k=='FloorSlab' and (any(a<c.x<e and d<c.y<h for a,d,e,h in TH) or b.ms[b.m[i]]=='boards' and inhall(c.x,c.y,1.1))): continue      # with the sills, and the odd corners there that belong to no room
                n=(p[1]-p[0]).cross(p[2]-p[0])
                if n.length<1e-9: continue
                n.normalize()
                if abs(n.z)<.1 and inhall(c.x+n.x*.02,c.y+n.y*.02): m='sh_yellow2' if f==2 else 'sh_yellow3';K=MTS[m][1];t=V((-n.y,n.x,0));uv=[(e.dot(t)/K,e.z/K) for e in p]
                elif n.z>.9 and f==2 and c.x<HALL[0]: m='jb_'+STUDY;assert m in g['MT'],'joinery finishes first';uv=[(e.y/2.4,e.x/2.4) for e in p]      # Study doorway: its boards run through to the flags
                elif n.z>.9 and f==2 and c.x>HALL[2]: m='sh_boards';uv=[(e.x/2.4,e.y/2.4) for e in p]                          # dining room doorway [img/L2_hall_E_wall.jpg]
                elif n.z>.9 and f==2: m='sh_hex';uv=[((e.x-9.9)/4.736,(e.y-11.8)/4.44) for e in p]
                elif n.z>.9 and c.x<XE and c.y>YN-.02: m='sh_step';uv=[(e.x/1.6,e.y/1.6) for e in p]
                elif n.z>.9: m='sh_boards';uv=[(e.y/2.4,e.x/2.4) if c.y<YS and c.x<XE else (e.x/2.4,e.y/2.4) for e in p]          # boards run along each strip [B]
                else: continue
                if m not in b.ms: b.ms.append(m)
                b.m[i]=b.ms.index(m);b.uv[o0:off]=uv
    F3=g['M']['levels']['MainHouse']['3'][0];x0,y0,x1,y1=(HALL[0]-.003,HALL[1]-.003,HALL[2]+.003,HALL[3]+.003);b=bs[('MainHouse',2,'Walls')]
    for P,Q in(((x0,y1),(x0,y0)),((x1,y0),(x1,y1)),((x0,y0),(x1,y0)),((x1,y1),(x0,y1))): b._f([V((*c,F3+z)) for c,z in((Q,-.04),(P,-.04),(P,.04),(Q,.04))],'sh_yellow3',[(0,0),(1,0),(1,.03),(0,.03)])      # behind the joint of the two storeys, where specks of dark showed through
    T,ro=ARCH['T'],ARCH['ro'];ZN=[]
    for w,c,*_ in ARCHES:
        n=V((*WALLN[w],0));sg=sum(V((0,0,1)).cross(n));k=1 if w in'WE' else 0;lo,hi=sorted((sg*(HALL[k]-c),sg*(HALL[k+2]-c)));ZN.append((V((*face_xy(w,c),F3+T)),n,max(lo,-ro-.03),min(hi,ro+.03),ro+.25,ro,'sh_yellow3'))
    def plane(w,f,cs,zl): n=V((*WALLN[w],0));sg=sum(V((0,0,1)).cross(n));p=V((*face_xy(w,0),0));return n*p.dot(n)+V((0,0,g['M']['levels']['MainHouse'][str(f)][0])),n,[sg*c for c in cs],zl
    fans(bs[('MainHouse',3,'Walls')],V,ZN,None,[plane(w,3,[c+e*q for v,c,*_ in ARCHES if v==w for e in(-1,1) for q in(.812,.838)],[.215,T,T+ro+.25,FR-.004]) for w in'WESN'])
    fans(bs[('MainHouse',2,'Walls')],V,[],None,[plane(w,2,[c+e*(h+q) for v,c,h,_,_,_,k in DOORS2 if v==w for e in(-1,1) for q in((.18,.30) if k=='case' else (.15,))]+([FIRE[1]-.90,FIRE[1]+.90] if w=='N' else []),[.225]+[d[3]+.44 for d in DOORS2 if d[0]==w]+([1.76] if w=='N' else [])) for w in'WESN'])
    fans(bs[('MainHouse',3,'FloorSlab')],V,[],lambda c,n:n.x<-.9 and abs(c.x-XT)<.004 and YN<c.y<HALL[3])     # the last riser covers this edge
def arches(g,K,nb):
    V,Z,SB=K;ring4,stick,panel=balusters(V,Z);F3=g['M']['levels']['MainHouse']['3'][0];A=ARCH;hw,T=A['hw'],A['T'];ob=nb(3,'GalleryArches_nocollide');gl=nb(3,'GalleryGlass_nocollide');ba=nb(3,'Balustrade_nocollide');bc=nb(3,'Balustrade_col')
    for w,c,dep,kind,hub,thru in ARCHES:
        n=V((*WALLN[w],0));S=Z.cross(n);O=V((*face_xy(w,c),F3));L=lambda s,z,d:O+S*s+Z*z+n*d;plan=lambda s,d:tuple((O+S*s+n*d).xy)      # S x Z = n
        over=(w=='W' and c>YS) or (w=='N' and c<XT)             # stands over the stair void: sill and scroll brackets instead of a floor
        U=lambda p0,p1,pj:[plan(p0,-.01),plan(p0,pj),plan(p1,pj),plan(p1,-.01)]
        for e in(-1,1):                                         # pilasters
            (a,b_),(p0,p1),(q0,q1)=[sorted((e*A[k][0],e*A[k][1])) for k in('pil','plinth','cap')];zb=A['ph'];zc=T-.235;pj=.042;zl=zc+.022;zu=T-.085
            ob.run(U(p0,p1,pj+.03),[(0,0),(0,.165),(-.004,.172),(-.008,.18),(-.026,zb)],F3,WH)
            for i in range(6):
                za,zd=zb+(zc-zb)*i/6,zb+(zc-zb)*(i+1)/6;ob._f([L(a,za,pj),L(b_,za,pj),L(b_,zd,pj),L(a,zd,pj)],'sh_pil',[(0,za/.0206),(1,za/.0206),(1,zd/.0206),(0,zd/.0206)])
                ob._f([L(a,za,0),L(a,za,pj),L(a,zd,pj),L(a,zd,0)],WH);ob._f([L(b_,za,pj),L(b_,za,0),L(b_,zd,0),L(b_,zd,pj)],WH)
            ob.run(U(a,b_,pj),[(0,0),(.009,.006),(.009,.016),(0,.022)],F3+zc,WH);ob.run(U(a,b_,pj),[(0,0),(.004,.03),(.012,zu-zl)],F3+zl,WH)          # necking, bell
            ob._f([L(a,zl,pj+.002),L(b_,zl,pj+.002),L(b_+.012,zu,pj+.016),L(a-.012,zu,pj+.016)],'sh_capleaf',[(0,0),(1,0),(1,1),(0,1)])
            for s_ in(a+.004,b_-.004):                           # volutes
                ctr=L(s_,zu-.024,0);k=10;R=.027;pt=lambda i,d:ctr+S*(R*math.cos(2*math.pi*i/k))+Z*(R*math.sin(2*math.pi*i/k))+n*d
                ob.loft([[pt(i,0),pt(i,pj+.028)] for i in range(k+1)],WH);ob._f([pt(i,pj+.028) for i in range(k)],WH)
            ob.run(U(q0,q1,pj),[(0,0),(.006,0),(.006,.032),(.012,.034),(.022,.064),(.028,.068),(.028,.085),(-.03,.085)],F3+T-.085,[WH,'sh_dent',WH,'sh_leaf',WH,WH,WH])
            if over:                                            # scroll bracket under the sill, .33 deep [B]
                ob.run(U(p0-.022,p1+.022,pj+.03),[(-.02,-.045),(.004,-.04),(.014,-.024),(.022,-.02),(.022,0),(-.04,0)],F3,WH)
                prof=[(.0,-.33),(.022,-.325),(.040,-.305),(.044,-.28),(.032,-.255),(.026,-.225),(.034,-.18),(.058,-.135),(.080,-.10),(.088,-.07),(.080,-.045)]
                for i in range(4): s0,s1=[p0+.006+(p1-p0-.012)*(i+k)/4 for k in(0,1)];ob.loft([[L(s,z,d+q) for d,z in prof] for s,q in((s0,0),((s0+s1)/2,.012),(s1,0))],WH)
                for s,fl in((p0+.006,False),(p1-.006,True)): r=[L(s,z,d) for d,z in prof]+[L(s,-.045,0)];ob._f(r[::-1] if fl else r,WH)
        if over:                                                # sill band between the brackets, a skirting on top of it in blind arches
            q=.13 if kind=='blind' else .02;ob.run([plan(-A['plinth'][0],0),plan(A['plinth'][0],0)],[(0,-.05),(.03,-.045),(.04,-.02),(.04,.0),(.012,.004),(.012,q-.01),(.0,q),(-.2,q)],F3,WH)
        ob.run([plan(-A['cap'][0]-.01,0),plan(A['cap'][0]+.01,0)],[(-.10,0),(.0,0),(.004,.03),(.010,.034),(.016,.062),(.022,.066),(.022,.085),(-.10,.085)],F3+T-.085,[WH,'sh_dent',WH,'sh_leaf',WH,WH,WH])      # transom
        k=36;pr=[(.625,-.03),(.625,.016),(.648,.016),(.650,.010),(.690,.012),(.692,.018),(.706,.020),(.708,.016),(.748,.018),(.752,.024),(.798,.040),(.808,.040),(.808,-.005)];mt=[WH,WH,WH,WH,WH,'sh_leaf',WH,WH,WH,'sh_leaf',WH,WH]
        rad=lambda r,t,d:L(r*math.cos(t),T+r*math.sin(t),d)
        ob.loft([[rad(r,t,d) for r,d in pr] for t in[math.pi*(1-i/k) for i in range(k+1)]],mt,[math.pi*.75*i/k for i in range(k+1)])            # archivolt
        gd=-.075;kk=24;arc=[math.pi*i/kk for i in range(kk+1)];Rl=.632
        ob.loft([[rad(Rl,t,d) for d in(-.02,gd,-dep if thru else -.25)] for t in arc],WH)
        ob.loft([[rad(r,t,d) for r,d in((Rl,gd-.01),(Rl,gd+.022),(.594,gd+.022),(.585,gd-.01))] for t in arc],WH)                               # sash rim
        if not thru: ob._f([rad(Rl,t,-.245) for t in arc],'sh_dark')
        q=dep if thru else .25;ob.box(L(-hw,T-.004,-q),S*(2*hw),n*(q-.09),Z*.012,WH);rh=.16
        for t in(45,90,135): t=math.radians(t);d=S*math.cos(t)+Z*math.sin(t);q=d.cross(n);ob.box(L(0,T,gd-.006)+d*(rh-.01)-q*.0125,d*(.592-rh),q*.025,n*.026,WH)
        ob.loft([[rad(r,t,d) for r,d in(((.128,gd-.006),(.128,gd+.02)) if hub=='ring' else ((.0,gd+.022),))+((rh,gd+.022),(rh,gd-.006))] for t in[math.pi*(1-i/12) for i in range(13)]],WH)
        gl._f([rad(.588,t,gd) for t in arc],'glass')
        Tz=T-.085;wd=hw-.004                                    # below the transom
        def jamb(e,d1,rows):                                    # panelled lining, e = side
            fr=(lambda a,b,c:L(-(wd-c),b,-a)) if e<0 else (lambda a,b,c:L(wd-c,b,-(d1-a)));cols=[(.07,d1-.07)] if d1>.24 else [];ob.pan(fr,0,0,d1,Tz,cols,rows if cols else [],WH)
        for e in(-1,1): jamb(e,BLIND if kind=='blind' else dep,[(.10,.62),(.74,1.36),(1.46,Tz-.10)])
        if kind=='blind':
            for i in range(2):
                for j in range(5):
                    s0,s1=-hw+hw*i,-hw+hw*(i+1);za,zd=Tz*j/5,Tz*(j+1)/5;ob._f([L(s0,za,-BLIND),L(s1,za,-BLIND),L(s1,zd,-BLIND),L(s0,zd,-BLIND)],'sh_yellow3',[(u/2.6,v/2.6) for u,v in((s0,za),(s1,za),(s1,zd),(s0,zd))])
            ob._f([L(-hw,Tz,-.02),L(-hw,Tz,-BLIND),L(hw,Tz,-BLIND),L(hw,Tz,-.02)],WH)
            if not over: ob.run([plan(-hw,-BLIND),plan(hw,-BLIND)],SKIRT3,F3,WH)
        else:
            big=dep>.3;ob.pan(lambda a,b,c:L(-a,Tz-c,-b),-hw,.0,hw,dep,[(-hw+.10,hw-.10)] if big else [],[(.09,dep-.09)] if big else [],WH)
            if kind!='door':                                    # plain band round the far side hides the stepped wall edge
                ob.loft([[rad(r,t,-dep-.015) for r in(.628,.80)] for t in arc],WH)
                for e in(-1,1): ob.box(L(e*.628,0,-dep-.015),S*(e*.172),n*.02,Z*T,WH)
        if kind=='balcony':                                     # rail between the pilasters, 4 panels [B]
            d=-.10;zr=RAIL+.02;handrail(ba,[tuple(L(s,zr,d)) for s in(-hw,0,hw)],V,Z);bc.box(L(-hw,0,d-.01),S*(2*hw),n*.02,Z,WH)
            for i in range(4): panel(ba,L(-hw+2*hw*(i+.5)/4,.02,d),zr-.068,S)
            for i in range(1,4): stick(ba,L(-hw+2*hw*i/4,.02,d),zr-.06,S,.009,.009)
    po=A['plinth'][1]
    for w,lo,hi in(('S',HALL[0],HALL[2]),('E',HALL[1],HALL[3]),('N',XT,HALL[2]),('W',HALL[1],YS)):      # skirting only where there is a floor
        for a,c in gaps(lo,hi,[(c-po,c+po) for q,c,*_ in ARCHES if q==w]): skirt(ob,w,max(a,lo),min(c,hi),F3,SKIRT3)
def skirt(b,w,a,c,z,pr): p,q=face_xy(w,a),face_xy(w,c);b.run([p,q] if w in'WN' else [q,p],pr,z,WH)       # interior on the right hand
def upper(g,K,nb):                                             # entablature, cove, dome
    V,Z,SB=K;ring4,_,_=balusters(V,Z);F3=g['M']['levels']['MainHouse']['3'][0];x0,y0,x1,y1=HALL
    co=nb(3,'HallCornice_nocollide');h=CO-FR;ptsH=[(x0,y0),(x0,y1),(x1,y1),(x1,y0)]
    co.run(ptsH,[(0,0),(.016,0),(.016,.070),(.030,.076),(.030,.092),(.018,.096),(.018,h-.215),(.030,h-.21),(.044,h-.175),(.048,h-.172),(.048,h-.125),(.205,h-.120),(.205,h-.082),(.212,h-.078),(.236,h-.03),(PROJ,h-.024),(PROJ,h),(0,h)],F3+FR,[WH,WH,WH,WH,WH,'sh_hfrieze',WH,'sh_leaf',WH,WH,WH,WH,WH,'sh_leaf',WH,WH,WH],closed=True)
    for i in range(4):                                          # modillion blocks and guttae
        a,b_=V((*ptsH[i],0)),V((*ptsH[(i+1)%4],0));d=(b_-a);Lw=d.length;d/=Lw;r=d.cross(Z);k=round((Lw-.5)/.34)
        for j in range(k+1): p=a+d*(.25+(Lw-.5)*j/k)+Z*(F3+FR+h-.168);co.box(p-d*.05+r*.046,d*.10,r*.135,Z*.045,WH)
        for j in range(int(Lw/.34)): p=a+d*((j+.25)*.34)+Z*(F3+FR+.058);co.box(p-d*.06+r*.014,d*.12,r*.012,Z*.013,WH)
    cv=nb(3,'Ceiling_nocollide');e=PROJ-.01;bx=(x0+e,y0+e,x1-e,y1-e);B_=COVE_TOP-CO;cx,cy=DOME;RR=R0+.03
    def zc(x,y):                                                # quarter ellipse off every wall, groins softened towards the top
        f=lambda d:B_*math.sqrt(max(0,1-(1-min(max(d,0),COVE_A)/COVE_A)**2));a,b_=f(min(x-bx[0],bx[2]-x)),f(min(y-bx[1],bx[3]-y));k=.10*min(1,min(a,b_)/.25)
        if k<1e-6: return CO+min(a,b_)
        hh=max(0,min(1,.5+.5*(b_-a)/k));return CO+b_*(1-hh)+a*hh-k*hh*(1-hh)
    ang=sorted({2*math.pi*i/96 for i in range(96)}|{math.atan2(q-cy,p-cx)%(2*math.pi) for p in(bx[0],bx[2]) for q in(bx[1],bx[3])});rows=[]
    for t in ang+[ang[0]]:
        c,s_=math.cos(t),math.sin(t);L_=min(((bx[2] if c>0 else bx[0])-cx)/c if abs(c)>1e-9 else 9e9,((bx[3] if s_>0 else bx[1])-cy)/s_ if abs(s_)>1e-9 else 9e9);r=[]
        for j in range(17): q=RR+(L_-RR)*(1-(1-j/16)**1.7);x,y=cx+c*q,cy+s_*q;r.append(V((x,y,F3+(COVE_TOP if j==0 else zc(x,y)))))
        rows.append(r)
    for a,b in zip(rows,rows[1:]):                             # plan mapping, so that the stains run through
        for j in range(16): p=[a[j],b[j],b[j+1],a[j+1]];cv._f(p,'sh_cove',[((q.x+.35*q.z)/3.2,(q.y+.35*q.z)/3.2) for q in p])
    dk=nb('Roof','DomeKerb_nocollide');dg=nb('Roof','DomeGlass_nocollide');db=nb('Roof','DomeRibs_nocollide');n=80;C5=COVE_TOP;P=lambda r,t,z:V((cx+r*math.cos(t),cy+r*math.sin(t),F3+z));th=[2*math.pi*i/n for i in range(n+1)]
    kp=[(RR,C5),(RR,C5-.018),(R0+.005,C5-.024),(R0-.012,C5-.018),(R0-.075,C5+.062),(R0-.080,C5+.075),(R0-.092,C5+.078),(R0-.092,C5+.118),(R0-.106,C5+.124),(R0-.110,ZG-.21),(R0-.100,ZG-.20),(R0-.108,ZG-.175),(R0-.130,ZG-.16),(R1+.018,ZG-.02),(R1-.012,ZG)]
    sv=dict(ORN);ORN['sh_leaf']=2*math.pi*R0/round(2*math.pi*R0/.075);ORN['sh_flute']=2*math.pi*R0/round(2*math.pi*R0/.052)
    dk.loft([[P(r,t,z) for r,z in kp] for t in th],[WH,WH,WH,'sh_leaf',WH,WH,'sh_leaf',WH,'sh_flute',WH,WH,WH,WH,WH],[R0*t for t in th],flip=True);ORN.update(sv)
    dk.loft([[P(r,t,z) for r,z in((2.02,ROOFWELL-.05),(2.02,ZG-.10),(2.06,ZG-.09),(2.06,ZG-.03),(R1,ZG+.012))] for t in th],['lead','lead',WH,'lead'])    # upstand and flashing outside
    zr=lambda r:ZG+(ZH-ZG)*(R1-r)/R1;dg.loft([[P(r,t,zr(r)) for r in(R1+.03,1.1,.10)] for t in th[::2]],'glass')
    for i in range(NB):
        t=2*math.pi*(i+.5)/NB;a,b_=P(R1+.03,t,zr(R1+.03)),P(.09,t,zr(.09));d=b_-a;sd=V((-math.sin(t),math.cos(t),0))*.034;up=sd.cross(d).normalized();up=up if up.z>0 else -up;db.box(a-sd/2-up*.045,d,sd,up*.06,WH)
        t0,t1=t,t+2*math.pi/NB;tm=(t0+t1)/2                       # interlaced ring between two hoops: in every half bay two arcs cross
        for ra in(1.555,1.425): db.loft([[P(r,t0+(t1-t0)*j/8,zr(r)-.05+dz) for r,dz in((ra-.007,0),(ra+.007,0),(ra+.007,.012),(ra-.007,.012),(ra-.007,0))] for j in range(9)],'sh_black')
        for q0,q1 in((0,.5),(.5,1)):
            for a0,b0 in((1.425,1.555),(1.555,1.425)):
                f=lambda s:a0+(b0-a0)*(math.sin(math.pi*s/2) if a0<b0 else 1-math.cos(math.pi*s/2))
                db.loft([[P(f(j/6)+dr,t0+(t1-t0)*(q0+(q1-q0)*j/6),zr(f(j/6))-.05+dz) for dr,dz in((-.006,0),(.006,0),(.006,.01),(-.006,.01),(-.006,0))] for j in range(7)],'sh_black')
        ring4(db,P(.225,t0,zr(.225)-.055),V((math.cos(t0),math.sin(t0),0)),Z*.004,.030,.021,'sh_black',10,V((-math.sin(t0),math.cos(t0),0)))
        a=P(.10,tm,zr(.1)-.05);d=V((math.cos(tm),math.sin(tm),0));sd=V((-d.y,d.x,0))*.012;db.box(a-sd/2,d*.23-Z*.05,sd,Z*.008,'sh_black')
    db.loft([[P(r,2*math.pi*i/20,ZH-.06+z) for r,z in((.0,-.11),(.045,-.105),(.07,-.08),(.095,-.075),(.115,-.05),(.125,-.02),(.12,.02),(.0,.05))] for i in range(21)],'sh_black')
def stair(g,K,nb):                                             # flights, landings, gallery edge, balustrade, rail
    V,Z,SB=K;ring4,stick,panel=balusters(V,Z);LV=g['M']['levels']['MainHouse'];F2,F3=LV['2'][0],LV['3'][0];x0,y0,x1,y1=HALL;X=V((1,0,0));Y=V((0,1,0))
    ge=nb(3,'GalleryEdge_nocollide');ba=nb(3,'Balustrade_nocollide');bc=nb(3,'Balustrade_col');zs=F3-FASCIA
    ge.run([(XT,YN),(XE,YN),(XE,YS),(x0,YS)],[(.0,-.300),(.016,-.300),(.016,-.262),(.026,-.252),(.026,-.236),(.012,-.230),(.012,-.066),(.030,-.056),(.036,-.040),(.036,-.012),(.028,0),(-.04,.002)],F3,[WH,WH,WH,WH,WH,'sh_guil',WH,WH,WH,WH,WH])
    ge.run([(XE,y1),(x1,y1),(x1,y0),(x0,y0)],[(.0,-.125),(.012,-.125),(.012,-.095),(.030,-.085),(.030,-.052),(.052,-.045),(.075,-.012),(.080,0)],zs,[WH,'sh_leaf',WH,'sh_dent',WH,'sh_leaf',WH])
    for p,q in(((XE+.10,YS-.02),(x1,YS-.02)),((XE+.02,y0),(XE+.02,YS-.10)),((XE,YN),(x1,YN)),((XE,YN),(XE,y1))):      # cross beams of the soffit [img/L2_hall_gallery_soffit.jpg]
        for a,b_ in((p,q),(q,p)): ge.run([a,b_],[(0,-.135),(.070,-.135),(.070,-.10),(.085,-.09),(.085,-.03),(.10,0)],zs,[WH,WH,WH,'sh_dent',WH])
    zR=F3+RAIL;ins=.07;R_=(F3-F2)/(N1+N2+N3);g1=(X1-XC)/(N1-1);g2=(YN-YS)/(N2-1);g3=(XT-XC)/(N3-1);HR=.90;under=.047
    nz1=lambda x:F2+R_*(1+(X1-x)/g1);nz2=lambda y:F2+R_*(N1+1+(y-YS)/g2);nz3=lambda x:F2+R_*(N1+N2+1+(x-XC)/g3)        # nosing lines
    # one continuous mahogany rail: volute, flight 1, wreath, flight 2, wreath, flight 3, gallery
    c1,c2=(XC-ins,YS-ins),(XC-ins,YN+ins);vx,vy=X1-.06,YS+.115;zv=F2+R_+HR;pts=[];m=40
    for i in range(m+1): q=i/m;t=-math.pi/2+2*math.pi*1.6*(1-q);r=.045+.140*q;pts.append((vx+r*math.cos(t),vy+r*math.sin(t),zv))
    rz1=lambda x:(lambda q:zv+(nz1(x)+HR-zv)*(q*q*(3-2*q)))(min(1,max(0,(vx-x)/.55)))-HR      # rail line over flight 1, eased into the volute
    for i in range(1,7): x=vx-.55*i/6;pts.append((x,YS-ins,rz1(x)+HR))
    pts+=[(x,YS-ins,nz1(x)+HR) for x in[vx-.55-(vx-.55-(XC+.22))*i/8 for i in range(1,9)]]
    za,zb=nz1(XC+.10)+HR,nz2(YS+.10)+HR;m1=(za+zb)/2-HR;pts+=[(XC+.10,c1[1],za)]+[(*p,za+.015+(zb-za-.015)*i/6) for i,p in enumerate(corner((XC+.3,c1[1]),c1,(c1[0],YS+.3),.075))]
    pts+=[(c1[0],y,nz2(y)+HR) for y in[YS+.10+(YN-.10-YS-.10)*i/10 for i in range(11)]]
    za,zb=nz2(YN-.02)+HR,nz3(XC+.12)+HR;m2=(za+zb)/2-HR;pts+=[(*p,za+(zb-za)*i/6) for i,p in enumerate(corner((c2[0],YN-.3),c2,(XC+.3,c2[1]),.075))]+[(x,c2[1],nz3(x)+HR) for x in[XC+.12+(XT-.08-XC-.12)*i/9 for i in range(10)]]
    e1,e2=(XE+ins,YN+ins),(XE+ins,YS-ins)
    pts+=[(XT+.12,c2[1],zR)]+[(*p,zR) for p in corner((XT,c2[1]),e1,(e1[0],YS),.07)]+[(e1[0],YN-(YN-YS)*i/5,zR) for i in range(1,5)]+[(*p,zR) for p in corner((e2[0],YN),e2,(x0,e2[1]),.07)]+[(XE-(XE-x0)*i/8,e2[1],zR) for i in range(1,9)]
    handrail(ba,pts,V,Z)
    for p,q,a in(((XT+.02,e1[1]),e1,X),(e1,e2,Y),(e2,(x0,e2[1]),X)):
        p,q=V((*p,F3)),V((*q,F3));k=round((q-p).length/PITCH)
        for i in range(k): stick(ba,p.lerp(q,i/k),RAIL-under,a,.009,.009);panel(ba,p.lerp(q,(i+.5)/k),RAIL-under,a)
    bar=lambda x,y,zt,zl,a:stick(ba,V((x,y,zt)),zl+HR-under-zt,a,.009,.009);pnl=lambda x,y,zt,zl,a,sl:panel(ba,V((x,y,zt)),zl+HR-under-zt,a,sl)
    for i in range(1,N1-1): t=F2+R_*(i+1);x=X1-g1*i;bar(x-.02,YS-ins,t,rz1(x-.02),X);pnl(x-g1/2,YS-ins,t,rz1(x-g1/2),X,(rz1(x-g1/2+.05)-rz1(x-g1/2-.05))/.1)      # a bar at each riser, a panel on each tread
    for i in range(N2-1):
        t=F2+R_*(N1+i+1);y=YS+g2*i;pnl(c1[0],y+g2/2,t,nz2(y+g2/2),Y,R_/g2)
        if i: bar(c1[0],y+.02,t,nz2(y+.02),Y)
    for i in range(N3-1):
        t=F2+R_*(N1+N2+i+1);x=XC+g3*i;pnl(x+g3/2,c2[1],t,nz3(x+g3/2),X,R_/g3)
        if i: bar(x+.02,c2[1],t,nz3(x+.02),X)
    bar(*c1,F2+N1*R_,m1,X);bar(*c2,F2+(N1+N2)*R_,m2,X)
    for i in range(9): t=2*math.pi*i/9;p=V((vx+.135*math.cos(t),vy+.135*math.sin(t),F2+R_));panel(ba,p,zv-under-p.z,V((-math.sin(t),math.cos(t),0)))      # newel: ring panels in a circle under the volute [img/L2_hall_W_up_flight1.jpg]
    ba.cyl(vx,vy,.05,.05,F2+R_,zv-.02,'sh_black',14,False);ba.cyl(vx,vy,.20,.20,zv-.052,zv-.040,'sh_mahog',32);ba._f([V((vx+.20*math.cos(t),vy-.20*math.sin(t),zv-.052)) for t in[2*math.pi*i/32 for i in range(32)]],'sh_mahog');ba.cyl(vx,vy,.045,.03,zv-.04,zv+.018,'sh_brass',16)
    for p,q in zip(pts[m:],pts[m+1:]): a,b_=V(p),V(q);bc._f([a-Z,b_-Z,b_+Z*.05,a+Z*.05],WH)            # hidden collision sheet along every rail
    bc.cyl(vx,vy,.2,.2,F2,zv,WH,10)
    # stone: each step a cantilever with moulded nosing, returned on the free end, and a scrolled underside
    st=nb(2,'MainStair');sc=nb(2,'MainStair_col');SM='sh_step'
    und=[(0,-.0),(.0,-.022),(.035,-.030),(.075,-.022),(.115,.010),(.150,.055),(.185,.090),(.225,.106),(.302,.110)]      # underside as (going, height above the lower stone's soffit) [img/L2_hall_W_wall_flights.jpg], [est]
    def tread(o,G_,W,wd,t,go,first=False):                      # o = front corner at the wall, G_ = up the flight, W = from wall to free end; free end on the right when climbing
        c=lambda a,b,z:o+G_*a+W*b+Z*z;assert G_.cross(W).z<0;st.run([c(0,0,0).xy,c(0,wd,0).xy,c(go,wd,0).xy],NOSE,t,SM);k=3;base=t-R_-.055
        for i in range(k): b0,b1=wd*i/k,wd*(i+1)/k;st._f([c(0,b1,t),c(go,b1,t),c(go,b0,t),c(0,b0,t)],SM);st._f([c(0,b1,t-R_),c(0,b1,t-.05),c(0,b0,t-.05),c(0,b0,t-R_)],SM)
        if first: st._f([c(0,wd,t-R_),c(go,wd,t-R_),c(go,wd,t-.05),c(0,wd,t-.05)],WH);return
        low=[(a/.302*go,base+(b/.110*R_ if b>0 else b)) for a,b in und];st._f([c(a,wd,z) for a,z in low]+[c(go,wd,t-.05),c(0,wd,t-.05)],WH);st.loft([[c(a,wd*i/k,z) for a,z in low] for i in range(k+1)],'sh_soffit',flip=True)
    for i in range(N1-1): tread(V((X1-g1*i,y0,0)),-X,Y,YS-y0,F2+R_*(i+1),g1,i==0)
    for i in range(N2-1): tread(V((x0,YS+g2*i,0)),Y,X,XC-x0,F2+R_*(N1+i+1),g2)
    for i in range(N3-1): tread(V((XC+g3*i,y1,0)),X,-Y,y1-YN,F2+R_*(N1+N2+i+1),g3)
    t=F2+R_;cr=.235;a16=[2*math.pi*i/28 for i in range(29)];st.loft([[V((vx+(cr+d)*math.cos(a),vy+(cr+d)*math.sin(a),t+z)) for d,z in[(0,-R_)]+NOSE] for a in a16],SM);st._f([V((vx+cr*math.cos(a),vy+cr*math.sin(a),t+.0006)) for a in a16[:-1]],SM)      # curtail end of step 1
    def landing(b0,t,front,side):                               # flat slab, nosed on its entry edge, sunk panel below [A]
        X0,Y0,X9,Y9=b0;d=.17
        for i in range(3):
            for j in range(3): st._f([V((X0+(X9-X0)*(i+a)/3,Y0+(Y9-Y0)*(j+b)/3,t)) for a,b in((0,0),(1,0),(1,1),(0,1))],SM)
        st.run(front,NOSE,t,SM);st.run(front,[(0,-d),(0,-.05)],t,SM);st.run(side,[(0,-d),(0,0)],t,SM);st.pan(lambda a,b,c:V((X0+X9-a,b,t-d-c)),X0,Y0,X9,Y9,[(X0+.22,X9-.22)],[(Y0+.22,Y9-.22)],'sh_soffit',.025,.03)
    z1_,z2_=F2+N1*R_,F2+(N1+N2)*R_;landing((x0,y0,XC,YS),z1_,[(XC,y0),(XC,YS)],[(XC,YS),(x0,YS)]);landing((x0,YN,XC,y1),z2_,[(x0,YN),(XC,YN)],[(XC,YN),(XC,y1)])
    st.run([(XT,y1),(XT,YN)],NOSE,F3,SM);st.run([(XT,y1),(XT,YN)],[(0,-.30),(0,-.05)],F3,WH)
    def string(w,a,b_,za,zb):                                   # wall string: raking band above the treads, level on the landings
        p,q=V((*face_xy(w,a),0)),V((*face_xy(w,b_),0));n_=V((*WALLN[w],0));k=6;st.loft([[p.lerp(q,i/k)+n_*d+Z*(za+(zb-za)*i/k+h) for d,h in((.022,-.165),(.022,.115),(.030,.120),(.026,.138),(.012,.150),(.0,.155))] for i in range(k+1)],WH,flip=(q-p).cross(Z).dot(n_)<0)
    for q in(('S',X1+.25,X1,F2+.07,nz1(X1)),('S',X1,XC,nz1(X1),nz1(XC)),('S',XC,x0,z1_,z1_),('W',y0,YS,z1_,z1_),('W',YS,YN,nz2(YS),nz2(YN)),('W',YN,y1,z2_,z2_),('N',x0,XC,z2_,z2_),('N',XC,XT,nz3(XC),nz3(XT))): string(*q)
    for i in range(N1-1): sc.box((X1-g1*(i+1),y0,F2),(g1,0,0),(0,YS-y0,0),(0,0,R_*(i+1)-.03),WH)           # blockers where the stair is too low to walk under
    sc.box((x0,y0,F2),(XC-x0,0,0),(0,YS-y0,0),(0,0,R_*N1-.03),WH)
    for i in range(N2-1):
        if R_*(N1+i)-.06<1.80: sc.box((x0,YS+g2*i,F2),(XC-x0,0,0),(0,g2,0),(0,0,R_*(N1+i)-.06),WH)
def chimneypiece(b,V,Z,F2):                                    # white, five festoons, yellow marble slip, stove [img/L2_hall_N_wall.jpg, 152 px per m; the N corridor door, 1.05 wide, gives the scale]
    w,c,ho,hh,_=FIRE;kk=.955;ho/=kk;hh/=kk;n=V((*WALLN[w],0));S=Z.cross(n);O=V((*face_xy(w,c),F2));L=lambda s,z,d:O+S*(s*kk)+Z*(z*kk)+n*d;pl=lambda s,d:tuple(L(s,0,d).xy);bx=lambda s0,z0,d0,s1,z1,d1,m:b.box(L(s0,z0,d0),S*((s1-s0)*kk),n*(d1-d0),Z*((z1-z0)*kk),m)
    U=lambda h,d:[pl(-h,-.01),pl(-h,d),pl(h,d),pl(h,-.01)];HW=.88
    for e in(-1,1):
        a,d=sorted((e*(HW-.13),e*HW));bx(a,0,-.01,d,1.20,.07,WH);bx(min(a,d)-.012,0,-.01,max(a,d)+.012,.15,.085,WH);bx(a-.02,1.20,-.01,d+.02,1.32,.095,WH)      # leg, plinth, block
        q=sorted((e*(HW-.105),e*(HW-.025)));b._f([L(q[0],.20,.074),L(q[1],.20,.074),L(q[1],1.16,.074),L(q[0],1.16,.074)],'sh_leaf',[(0,0),(2,0),(2,1),(0,1)])
        a,d=sorted((e*(ho-.0),e*(HW-.13)));bx(a,0,-.01,d,hh+.17,.03,'sh_sienna')
    bx(-ho,hh,-.01,ho,hh+.17,.03,'sh_sienna');b.run([pl(-HW+.13,.0),pl(-HW+.13,.06),pl(HW-.13,.06),pl(HW-.13,.0)],[(-.05,0),(0,0),(.012,.02),(.012,.05),(.02,.06),(.02,.08),(-.05,.08)],F2+1.24*kk,WH)
    bx(-HW+.02,1.32,-.01,HW-.02,1.62,.07,WH);f5=(2*HW-.20)/5
    for i in range(5):                                         # festoons and the drops between them
        s0=-HW+.10+f5*i;rows=[]
        for k in range(11): t=k/10;s=s0+f5*(.06+.88*t);z=1.555-.115*4*t*(1-t);h=.012+.016*math.sin(math.pi*t);rows.append([L(s,z+h,.070),L(s,z+h*.5,.070+h*.8),L(s,z-h*.5,.070+h*.8),L(s,z-h,.070)])
        b.loft(rows,WH,flip=True)
    for i in range(6):
        s=-HW+.10+f5*i
        for z,h in((1.565,.020),(1.525,.015),(1.49,.018),(1.455,.011)): b.loft([[L(s+q*h,z+h,.07),L(s+q*h,z,.07+(.02 if abs(q)<.5 else .008)),L(s+q*h,z-h,.07)] for q in(-1,-.4,.4,1)],WH,flip=True)
    b.run(U(HW-.02,.07),[(0,0),(.012,.004),(.020,.022),(.034,.028),(.034,.050),(.070,.062),(.105,.085),(.150,.092),(.150,.120),(-.09,.121)],F2+1.62*kk,WH)
    for a,d,m in((-.36,.36,'sh_black'),): bx(a,.06,-.33,d,.74,-.06,m);bx(a-.03,.74,-.34,d+.03,.77,-.04,m);bx(-.06,.77,-.24,.06,hh,-.14,m)      # stove and flue
    for e in(-.30,.24): bx(e,0,-.28,e+.06,.06,-.10,'sh_black')
    D=FIRE[4]-.004                                             # firebox
    for p in([L(-ho+.004,0,-.0),L(-ho+.004,0,-D),L(-ho+.004,hh,-D),L(-ho+.004,hh,-.0)],[L(ho-.004,0,-D),L(ho-.004,0,0),L(ho-.004,hh,0),L(ho-.004,hh,-D)],[L(-ho,0,-D),L(ho,0,-D),L(ho,hh,-D),L(-ho,hh,-D)],[L(-ho,hh-.003,-D),L(ho,hh-.003,-D),L(ho,hh-.003,0),L(-ho,hh-.003,0)]):
        m=(p[1]-p[0]).cross(p[2]-p[0]);t=L(0,hh/2,-D/2)-p[0];b._f(p if m.dot(t)>0 else p[::-1],'sh_soot')
def lower(g,K,nb):                                             # principal floor: skirting, doorcases
    V,Z,SB=K;F2=g['M']['levels']['MainHouse']['2'][0];x0,y0,x1,y1=HALL;hj=nb(2,'HallJoinery_nocollide');G2={w:[] for w in'WESN'}
    for w,c,h,head,far,leaf,k in DOORS2:
        cw_=.175 if k=='case' else .145;G2[w].append((c-h-cw_,c+h+cw_));n=V((*WALLN[w],0));S=Z.cross(n);O=V((*face_xy(w,c),F2));L=lambda s,z,d:O+S*s+Z*z+n*d;D=depth2(w,far);plan=lambda s,d:tuple((O+S*s+n*d).xy);W2=h-.003;big=D>.3
        rw=([(.12,.70),(.80,1.45),(1.55,head-.12)] if head>2.1 else [(.12,.62),(.72,1.25),(1.35,head-.12)]) if big else []
        for e in(-1,1): hj.pan((lambda a,b,c_:L(-(W2-c_),b,-a)) if e<0 else (lambda a,b,c_:L(W2-c_,b,-(D-a))),0,0,D,head,[(.09,D-.09)] if big else [],rw,WH)
        hj.pan(lambda a,b,c_:L(-a,head-.003-c_,-b),-h,0,h,D,[(-h+.1,-.05),(.05,h-.1)] if big else [],[(.09,D-.09)] if big else [],WH)
        for a_,b_,z_,y_ in((-h-.06,-W2,0,head+.06),(W2,h+.06,0,head+.06),(-h,h,head-.003,head+.06)): hj._f([L(b_,z_,-D-.002),L(a_,z_,-D-.002),L(a_,y_,-D-.002),L(b_,y_,-D-.002)],WH)      # the far edge of the lining, out to the room's architrave: a strip of the hall's yellow wall showed between
        if k=='case':                                           # two-fascia architrave, fret frieze, cornice [dining_room_entrance_detail.jpeg]
            ap=[(-.004,-.01),(-.004,.018),(.006,.024),(.062,.024),(.066,.032),(.076,.034),(.132,.036),(.138,.046),(.160,.058),(.175,.058),(.175,-.01)]
            hj.loft([[L(sg*(h+w_),(z_+w_) if zf else 0,d) for w_,d in ap] for sg,zf,z_ in((-1,0,0),(-1,1,head),(1,1,head),(1,0,0))],WH)
            wt=h+.175;zf=head+.175;fh=.13 if head>2.1 else .10;U=[plan(-wt,-.01),plan(-wt,.045),plan(wt,.045),plan(wt,-.01)]
            hj.run(U,[(0,0),(0,fh)],F2+zf,WH);hj._f([L(-wt,zf,.049),L(wt,zf,.049),L(wt,zf+fh,.049),L(-wt,zf+fh,.049)],'sh_dfrieze',[(0,0),(1,0),(1,1),(0,1)])
            hj.run(U,[(0,0),(.012,.004),(.022,.022),(.034,.026),(.034,.045),(.090,.050),(.090,.078),(.098,.082),(.116,.110),(.116,.122),(-.05,.126)],F2+zf+fh,WH)
        else:                                                   # corridor arch: plain moulded surround, white recessed tympanum [img/L2_hall_E_dining_door_N_corridor_arch.jpg]
            ap=[(-.004,-.01),(-.004,.014),(.045,.020),(.050,.028),(.105,.032),(.112,.044),(.140,.044),(.145,.036),(.145,-.01)];q=24;zz=head+.12;ap=[(.09+x*.62 if x>0 else x,d) for x,d in ap]     # recess 1.23 wide, transom 2.48, crown 3.1 [rooms_L2.json]

            hj.loft([[L(-(h+w_),0,d) for w_,d in ap]]+[[L((h+w_)*math.cos(t),zz+(h+w_)*math.sin(t),d) for w_,d in ap] for t in[math.pi*(1-i/q) for i in range(q+1)]]+[[L(h+w_,0,d) for w_,d in ap]],WH)
            hj._f([L((h+.01)*math.cos(t),zz+(h+.01)*math.sin(t),.006) for t in[math.pi*i/q for i in range(q+1)]],WH);hj.box(L(-h,head,-.02),S*(2*h),n*.05,Z*.12,WH)
    chimneypiece(hj,V,Z,F2)
    G2['N'].append((FIRE[1]-.88,FIRE[1]+.88))
    for w,lo,hi in(('S',X1+.27,x1),('E',y0,y1),('N',x0,x1),('W',YS,y1)):
        for a,c in gaps(lo,hi,G2[w]): skirt(hj,w,max(a,lo),min(c,hi),F2,SKIRT2)
def build(g):
    bs=g['bs'];g['MT'].update(MTS);K=kit(g);V,Z,SB=K
    def nb(f,k,w='MainHouse'): return bs.setdefault((w,f,k),SB())
    finishes(g,V)
    for part in(arches,upper,stair,lower): part(g,K,nb)
    try: import stairhall_ew
    except ImportError: pass
    else: stairhall_ew.build(g,K,nb)
    cnt={k:sum(len(f)-2 for f in b.f) for k,b in bs.items() if isinstance(b,SB)};print('stairhall triangles',sum(cnt.values()),{f'{k[0][0]}{k[1]}{k[2]}':v for k,v in cnt.items()})
def check():                                                   # arithmetic that must hold whatever levels come in
    import json,os;F2,F3=[json.load(open(os.path.dirname(os.path.abspath(__file__))+'/model.json'))['levels']['MainHouse'][k][0] for k in'23'];n=N1+N2+N3;r=(F3-F2)/n;assert .14<r<.18 and all(.28<q<.33 for q in((X1-XC)/(N1-1),(YN-YS)/(N2-1),(XT-XC)/(N3-1)))
    for w,c,*_ in ARCHES:
        a,b=(HALL[1],HALL[3]) if w in'WE' else (HALL[0],HALL[2]);assert a<=c-ARCH['ro'] and c+ARCH['ro']<=b,(w,c)
    assert HALL[0]<DOME[0]-R0 and DOME[0]+R0<HALL[2] and DOME[1]-R0>HALL[1]+.2 and DOME[1]+R0<HALL[3]-.2
    assert CO+.02<COVE_TOP<ROOFWELL<ZG;print('stairhall table ok, riser %.4f'%r)
if __name__=='__main__': check()
