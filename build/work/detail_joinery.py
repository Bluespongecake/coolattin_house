"""Joinery and interior fittings: sashes, shutters, doors, linings, mouldings, chimneypieces, Library, room finishes.
build.py calls build(g) just before its meshes are written, skip(kind,item) for every generic item, leaf(...) for door leaves.
Room data: joinery_rooms.py (+ SURVEY/rooms_*.json) through joinery_prep.py. Dimensions below: P = scaled from a photo, E = estimated."""
import json,math,os,subprocess
from detail_stone import MT as XT
from joinery_rooms import FLAT
XC={}
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__));V=Vector;Z=V((0,0,1))
WINGS=('MainHouse','EastWing','WestWing')
# ---------- dimensions
SASH=dict(frame=.05,stile=.045,top=.05,bottom=.085,meet=.034,bar=.02,depth=.036)   # P dining_room_entrance_detail.jpeg, ext_south_zoom_*.jpg (no horns visible)
SHUT_ROWS=[(.03,.095),(.14,.375),(.415,.475),(.525,.59),(.635,.865),(.905,.97)]     # P: upper and lower shutter, three fields each, from the bottom
DOOR_ROWS=[(.045,.345),(.41,.815),(.85,.96)]                                        # P L2_hall_E_dining_door_N_corridor_arch.jpg, six panels, from the bottom
ARCHI={2:.15,3:.12,1:.1}                                                            # P L2, E elsewhere
# profiles: architrave (e out from the opening, d proud); mouldings (d out from the wall, h up)
def P_ARCH(w): return [(0,0),(0,.014),(.03*w/.15,.014),(.034*w/.15,.02),(.085*w/.15,.02),(.09*w/.15,.027),(.12*w/.15,.027),(.125*w/.15,.04),(w,.046),(w,0)]
def P_SKIRT(h): return [(.024,0),(.024,h*.78),(.017,h*.82),(.02,h*.9),(.008,h),(-.03,h)] if h>.19 else [(.018,0),(.018,h*.85),(.006,h),(-.03,h)]
P_DADO=[(-.03,-.045),(.012,-.045),(.016,-.02),(.032,-.008),(.034,.012),(.02,.02),(-.03,.02)]
P_IMP=[(-.03,-.17),(.015,-.17),(.02,-.08),(.05,-.06),(.055,-.025),(.075,-.015),(.075,.0),(-.03,.004)]      # impost moulding of a vault
P_PIC=[(-.03,-.02),(.01,-.02),(.024,.0),(.024,.012),(-.03,.02)]
CORN=dict(   # d, h below the ceiling (negative), 'tex' marks an ornament band
 small=[(-.06,-.09),(.015,-.09),(.02,-.06),(.055,-.02),(.06,0)],
 plain=[(-.06,-.15),(.018,-.15),(.02,-.12),(.04,-.105),(.045,-.075),(.09,-.03),(.11,-.022),(.115,0)],
 grand3=[(-.06,-.26),(.02,-.26),(.02,-.2),(.035,-.19),(.035,-.13),(.1,-.12),(.1,-.09),(.15,-.03),(.17,-.02),(.17,0)],
 grand=[(-.06,-.34),(.02,-.34),(.028,-.32),(.02,-.31),(.02,-.2),(.04,-.18),(.04,-.13),(.14,-.12),(.14,-.085),(.19,-.03),(.21,-.02),(.21,0)],
 library=[(-.06,-.44),(.02,-.44),(.034,-.425),(.024,-.41),(.03,-.22),(.05,-.2),(.05,-.14),(.17,-.13),(.17,-.09),(.23,-.03),(.25,-.02),(.25,0)],
 band=[(-.06,-.07),(.02,-.07),(.045,-.035),(.40,-.02),(.42,-.035),(.45,0)],
 drawW=[(-.06,-.34),(.02,-.34),(.028,-.32),(.02,-.31),(.02,-.2),(.04,-.18),(.04,-.13),(.14,-.12),(.14,-.085),(.19,-.03),(.21,-.02),(.21,0)],
 cove=[(-.06,-.72),(.02,-.72),(.03,-.69),(.055,-.67),(.06,-.62)]+[(.06+.62*(1-math.cos(a*math.pi/16)),-.62+.6*math.sin(a*math.pi/16)) for a in range(1,9)]+[(.7,-.02),(.72,0)])
DENT=dict(library=(.055,.05,-.2,-.14,.055,.075),grand=(.045,.04,-.18,-.13,.045,.045),grand3=(.035,.035,-.19,-.13,.04,.045))   # width, gap, h0, h1, d0, depth
J=None;G=None;MT=None;SK={}
TONE=.68            # the viewer's film curve deepens and saturates paint; the stated colours are lifted by this power so that they come out as photographed. 1 = off
def lin(h): h=h.lstrip('#');return tuple((((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92)**TONE for i in(0,2,4))
def paint(h,rough=.45):                       # joinery paint: smooth, satin
    n='jp_'+h.lstrip('#').lower();MT.setdefault(n,(None,1,lin(h),rough));return n
def dim(m,k):
    b,t,c,r=MT[m];n=f'{m}_{int(k*100)}';MT.setdefault(n,(b,t,tuple(x*k for x in c),r));return n
def tinted(base,h,tile,rough,mean,p):          # texture x tint, with the texture's own mean divided out so the wall comes out the stated colour
    n=f'{p}_{h.lstrip("#").lower()}';MT.setdefault(n,(base,tile,tuple(min(1,c/mean) for c in lin(h)),rough));return n
def wallm(h,r=None):
    if r and r['code']=='MH-L2-u01': return tinted('j_wash',h,2.6,.93,.80,'jq_wash')      # Study: soft paint texture, still under the one even light of the flat rooms (bake.py)
    if r and r['code'] in FLAT: MT.setdefault('jq_'+h.lstrip('#').lower(),(None,1,lin(h),.93));return 'jq_'+h.lstrip('#').lower()
    return tinted('j_paint',h,3.0,.93,.89,'jw')
def jibm(z,o): r=next(ROOM[(c['wing'],z['floor'],c['room'])] for c in z['con'] if V((*c['n'],0)).dot(V(o) if len(o)>2 else V((*o,0)))<0);return wallm(r['spec'].get('wall') or '#dedad0',r)      # the paint of the room on a jib door's hidden side
ceilm=lambda h,r=None:wallm(h,dict(code='MH-L3010')) if r and r['code'] in FLAT else tinted('j_paint',h,3.0,.95,.89,'jc')
def fixed():
    MT.update(j_mahog=('j_mahog',1.1,(1,1,1),.38),j_marble=('j_marble',1.3,(1,1,1),.3),j_soot=('j_soot',1.6,(1,1,1),.95),j_books=('j_books',1,(1,1,1),.75),j_damask=('j_damask',1,(1,1,1),.8),j_mirror=('j_mirror',1,(1,1,1),.12),
        j_brass=(None,1,(.42,.28,.10),.32),j_knob=(None,1,(.03,.028,.025),.35),j_iron=(None,1,(.03,.03,.032),.55),j_slab=('limestone',2.5,(.42,.45,.47),.6),j_white=('j_paint',3,(.87,.86,.82),.5),j_grille=(None,1,(.045,.035,.028),.7),
        j_frieze=('j_frieze',1,(1,.98,.93),.6),j_scroll=('j_scroll',1,(1,.98,.93),.6),j_band=('j_band',1,(1,.98,.93),.6),j_libfrieze=('j_libfrieze',1,(1,.98,.93),.7),j_drawfrieze=('j_drawfrieze',1,(1,.98,.93),.7),j_rose=('j_rose',1,(.95,.93,.88),.8),j_shadow=(None,1,(.16,.15,.135),1))
# ---------- one swatch texture for every plain paint and metal, so that a leaf, or a floor's joinery, is one draw call and not one per colour
PAL={};PALF=H+'/../tex/j_palette_diff.jpg'
def srgb(x): return max(0,min(1,12.92*x if x<.0031308 else 1.055*x**(1/2.4)-.055))
def palette(b):
    MT.setdefault('j_pal',('j_palette',1,(1,1,1),.42));MT.setdefault('j_palm',('j_palette',1,(1,1,1),.8))
    if not os.path.exists(PALF): im=G['bpy'].data.images.new('p0',256,256);im.filepath_raw=PALF;im.file_format='JPEG';im.save()
    ms=[];o=0
    for i,f in enumerate(b.f):
        n=b.ms[b.m[i]];bs_,_,c,r=MT[n]
        if bs_ is None and n!='glass':
            c=tuple(round(srgb(x),2) for x in c);k=PAL.setdefault((c,0),len(PAL));assert k<256,'palette full: use 8 px cells'
            b.uv[o:o+len(f)]=[((k%16+.5)/16,(k//16+.5)/16)]*len(f);n='j_pal' if r<.6 else 'j_palm'
        if n not in ms: ms.append(n)
        b.m[i]=ms.index(n);o+=len(f)
    b.ms=ms
# ---------- mesh helpers
def nrm(p):
    n=V((0,0,0))
    for i in range(1,len(p)-1): n+=(p[i]-p[0]).cross(p[i+1]-p[0])
    return n
def q(b,p,ref,m,uv=None):                       # face turned to look along ref
    p=[V(a) for a in p];n=nrm(p)
    if n.length<1e-9: return
    if n.dot(ref)<0: p=p[::-1];uv=uv[::-1] if uv else None
    b._f(p,m,uv)
class F:                                        # wall frame: origin, right, up, out
    def __init__(s,o,u,n,v=Z): s.o,s.u,s.v,s.n=V(o),V(u),V(v),V(n)
    def __call__(s,x,y,d=0): return s.o+s.u*x+s.v*y+s.n*d
    def at(s,x,y,d=0): return F(s(x,y,d),s.u,s.n,s.v)
def rect(b,f,x0,y0,x1,y1,d,m,uv=None): q(b,[f(x0,y0,d),f(x1,y0,d),f(x1,y1,d),f(x0,y1,d)],f.n,m,uv)
def grid(b,f,x0,y0,x1,y1,d,m,s=.12,uv=None):              # subdivided plate, so the light bake has points away from the shaded edges
    nx,ny=max(1,round((x1-x0)/s)),max(1,round((y1-y0)/s))
    for i in range(nx):
        for j in range(ny): u0,u1,v0,v1=i/nx,(i+1)/nx,j/ny,(j+1)/ny;rect(b,f,x0+(x1-x0)*u0,y0+(y1-y0)*v0,x0+(x1-x0)*u1,y0+(y1-y0)*v1,d,m,uv and [(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
def bx(b,f,x0,y0,x1,y1,d0,d1,m,back=False,ends='lrtb'):
    if x1<x0: x0,x1=x1,x0
    rect(b,f,x0,y0,x1,y1,d1,m)
    if back: q(b,[f(x0,y0,d0),f(x1,y0,d0),f(x1,y1,d0),f(x0,y1,d0)],-f.n,m)
    for k,(p,r,nn) in dict(l=((x0,y0),(x0,y1),-f.u),r=((x1,y0),(x1,y1),f.u),b=((x0,y0),(x1,y0),-f.v),t=((x0,y1),(x1,y1),f.v)).items():
        if k in ends: q(b,[f(*p,d0),f(*r,d0),f(*r,d1),f(*p,d1)],nn,m)
def panels(b,f,x0,y0,x1,y1,cols,rows,m,d=0,sunk=.011,raised=True,edge=0,shade=None):
    """framed panelling on a rectangle: cols/rows are fractions; each cell gets an ovolo, a sunk margin and a raised field"""
    w,h=x1-x0,y1-y0;C=[(x0+a*w,x0+c*w) for a,c in cols];R=[(y0+a*h,y0+c*h) for a,c in rows]
    e=[y0]+[v for r in R for v in r]+[y1]
    for a,c in zip(e[::2],e[1::2]):
        if c-a>.002: rect(b,f,x0,a,x1,c,d,m)
    for r0,r1 in R:
        e=[x0]+[v for c in C for v in c]+[x1]
        for a,c in zip(e[::2],e[1::2]):
            if c-a>.002: rect(b,f,a,r0,c,r1,d,m)
        for c0,c1 in C:
            t=min(c1-c0,r1-r0);st=[(0,0),(min(.012,t*.12),-sunk)]
            if raised and t>.11: st+=[(min(.026,t*.2),-sunk),(min(.055,t*.34),-.002)]
            ring=lambda i,z:[f(c0+i,r0+i,d+z),f(c1-i,r0+i,d+z),f(c1-i,r1-i,d+z),f(c0+i,r1-i,d+z)]
            for (i0,z0),(i1,z1) in zip(st,st[1:]):
                A,B=ring(i0,z0),ring(i1,z1)
                for k in range(4): q(b,[A[k],A[(k+1)%4],B[(k+1)%4],B[k]],f.n,shade[min(len(shade)-1,st.index((i1,z1))-1)] if shade else m)
            q(b,ring(*st[-1]),f.n,m)
    if edge:
        for p,r,nn in(((x0,y0),(x0,y1),-f.u),((x1,y0),(x1,y1),f.u),((x0,y0),(x1,y0),-f.v),((x0,y1),(x1,y1),f.v)): q(b,[f(*p,d-edge),f(*r,d-edge),f(*r,d),f(*p,d)],nn,m)
def sweep(b,pts,side,out,prof,m,sign=1,closed=False,mats=None,seg=1.5,caps=True):
    """profile (a along side, b along out) swept with mitres. side: function(direction)->unit vector. sign +1 for mouldings on a wall, -1 for architraves"""
    P=[V(p) for p in pts];n=len(P);k=n if closed else n-1
    D=[(P[(i+1)%n]-P[i]).normalized() for i in range(k)];S=[side(d) for d in D];M_=[]
    for i in range(n):
        a=S[i-1] if (closed or i>0) else S[0];c=S[i] if i<k else S[-1];t=1+a.dot(c);M_.append((a+c)/max(t,.35))
    pt=lambda i,p:P[i]+M_[i]*p[0]+out*p[1]
    run=0
    for i in range(k):
        j=(i+1)%n;L=(P[j]-P[i]).length;c=max(1,int(L/seg+.5))
        for z,(p0,p1) in enumerate(zip(prof,prof[1:])):
            r=(S[i]*(p1[1]-p0[1])-out*(p1[0]-p0[0]))*sign;A0,A1,B0,B1=pt(i,p0),pt(i,p1),pt(j,p0),pt(j,p1);mm=mats.get(z,m) if mats else m
            if isinstance(mm,tuple): mm,tl=mm
            else: tl=0
            for s in range(c):
                t0,t1=s/c,(s+1)/c;Q=[A0.lerp(B0,t0),A0.lerp(B0,t1),A1.lerp(B1,t1),A1.lerp(B1,t0)];uv=None
                if tl: u0,u1=(run+L*t0)/tl,(run+L*t1)/tl;uv=[(u0,0),(u1,0),(u1,1),(u0,1)]
                q(b,Q,r,mm,uv)
        run+=L
    if caps and not closed:
        for i,s in((0,-1),(n-1,1)): q(b,[pt(i,p) for p in prof],D[0 if i==0 else -1]*s,m)
def lathe(b,c,ax,prof,m,n=8):                  # prof: (radius, along ax)
    ax=V(ax).normalized();u=ax.orthogonal().normalized();v=ax.cross(u);r=lambda a,p:c+(u*math.cos(a)+v*math.sin(a))*p[0]+ax*p[1]
    for i in range(n):
        a0,a1=2*math.pi*i/n,2*math.pi*(i+1)/n;mid=u*math.cos((a0+a1)/2)+v*math.sin((a0+a1)/2)
        for p0,p1 in zip(prof,prof[1:]):
            p=[r(a0,p0),r(a1,p0),r(a1,p1),r(a0,p1)];p=[p[0]]+([p[1]] if p0[0]>1e-6 else [])+([p[2],p[3]] if p1[0]>1e-6 else [p[3]]);q(b,p,mid*(p1[1]-p0[1])+ax*(p0[0]-p1[0]),m)
# ---------- lookup
def load():
    global J,ROOM,RG
    if J is None:
        r=subprocess.run([H+'/../venv/bin/python',H+'/joinery_prep.py'],capture_output=True,text=True);print(r.stdout)
        if r.returncode: raise RuntimeError(r.stderr[-1500:])
        J=json.load(open(H+'/joinery.json'));ROOM={(r['wing'],r['floor'],r['code']):r for r in J['rooms']};RG={}
        for r in J['rooms']:
            xs,ys=zip(*r['ring']);r['bb']=(min(xs),min(ys),max(xs),max(ys))
            for i in range(int(r['bb'][0]//2),int(r['bb'][2]//2)+1):
                for j in range(int(r['bb'][1]//2),int(r['bb'][3]//2)+1): RG.setdefault((i,j),[]).append(r)
def inside(r,x,y):
    c=False;j=len(r)-1
    for i in range(len(r)):
        a,b=r[i],r[j]
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: c=not c
        j=i
    return c
def room_at(x,y,z,tol=.02):
    for r in RG.get((int(x//2),int(y//2)),()):
        if r['z0']-tol<=z<=r['z1']+tol and inside(r['ring'],x,y): return r
def around(r,pp,k):                             # texture runs round a bow without a seam at every facet: distance along the circle, height
    x,y,R=J['bows'][r['code']];a=[math.atan2(p.y-y,p.x-x) for p in pp];m=a[0];return [(R*(m+(t-m+math.pi)%(2*math.pi)-math.pi)/k,p.z/k) for t,p in zip(a,pp)]
def wood(r,win=False): s=(r or {}).get('spec',{});return paint(win and s.get('win_wood') or s.get('wood') or '#dedad0')
def skip(kind,it):
    load()
    if it.get('wing') not in WINGS: return False
    if kind=='window': return not(it.get('arch') and it.get('ext')) and not it.get('dummy')
    if kind=='door': return True                        # frames and architraves; leaves still come from build.py through leaf()
    if kind=='element' and it.get('kind')=='Joinery':   # generic skirting, cornice, column plinths and beam; the stair hall's stay
        x,y=it['ext'][0];r=room_at(x,y,it['z0']+.01) or next((r for d in((.06,0),(-.06,0),(0,.06),(0,-.06),(.06,.06),(-.06,-.06),(.06,-.06),(-.06,.06)) for r in[room_at(x+d[0],y+d[1],it['z0']+.01)] if r),None)
        return not(r and r['hall'])
    if kind=='cylinder': return it.get('mat')=='white'
    return False
# ---------- sash window
def window(bw,bg,it,wm):
    a,c=V((*it['a'],0)),V((*it['b'],0));u=c-a;W=u.length;u/=W;o=V((*it['out'],0));o=(o-u*o.dot(u)).normalized();h=it['z1']-it['z0'];dep=(V((*it['ai'],0))-a).length;ins=min(.075,dep*.4)
    f=F(a-o*ins+Z*it['z0'],u,o);S=SASH;fr=S['frame'];D=S['depth'];hw=dep-ins if dep<.6 else .14;hw=max(.09,min(hw,.16))
    if it.get('arch'): fan(bw,bg,f,W/2,0,W/2,h,6,.10,wm);bx(bw,f,0,-.05,W,.02,-.03,.03,wm,True,'tb');return      # half-round borrowed light
    bx(bw,f,0,0,fr,h,-hw,.012,wm,True,'lr');bx(bw,f,W-fr,0,W,h,-hw,.012,wm,True,'lr');bx(bw,f,fr,h-fr,W-fr,h,-hw,.012,wm,True,'b');bx(bw,f,fr,0,W-fr,.04,-hw,.03,wm,True,'t')
    nc=2 if W<.8 else 3 if W<1.75 else 4;nr=4 if h>1.5 else 2
    if it['wing']=='WestWing' and it['floor']==1 and h>1.75: nr=5                     # P ext_westwing_court_window.jpg: two rows over three
    up=nr//2;x0,x1=fr,W-fr;mid=.04+(h-fr-.04)*(nr-up)/nr
    for y0,y1,d,rb,rt,rows in((mid-S['meet']/2,h-fr,0,S['meet'],S['top'],up),(.04,mid+S['meet']/2,-D-.004,S['bottom'],S['meet'],nr-up)):
        st=S['stile'];X=lambda *t,e='lrtb':bx(bw,f,*t,d-D,d,wm,True,e)
        X(x0,y0,x0+st,y1,e='r');X(x1-st,y0,x1,y1,e='l');X(x0+st,y0,x1-st,y0+rb,e='tb');X(x0+st,y1-rt,x1-st,y1,e='tb')
        gx0,gx1,gy0,gy1=x0+st,x1-st,y0+rb,y1-rt;t=S['bar']/2
        for i in range(1,nc): s=gx0+(gx1-gx0)*i/nc;bx(bw,f,s-t,gy0,s+t,gy1,d-D*.85,d-D*.1,wm,True,'lr')
        for j in range(1,rows): s=gy0+(gy1-gy0)*j/rows;bx(bw,f,gx0,s-t,gx1,s+t,d-D*.85,d-D*.1,wm,True,'tb')
        rect(bg,f,gx0,gy0,gx1,gy1,d-D*.5,'glass')
def ring_edges(z):
    R=[V((*p,0)) for p in z['ring']];return [(R[i],R[(i+1)%len(R)]) for i in range(len(R))]
def near(p,a,b,t=.05):
    d=b-a;l=d.length;s=max(0,min(1,(p-a).dot(d)/l/l));return (p-(a+d*s)).length<t
def embrasure(z,it,kind,bw,bf,lined=True):
    """linings of the hole through the wall (unless another module draws them), architraves on every room face"""
    top,z0=z['z1'],z['z0'];con=z['con'];C=[(V((*c['a'],0)),V((*c['b'],0)),V((*c['n'],0)),ROOM.get((c['wing'],z['floor'],c['room'])) or next((r for r in J['rooms'] if r['code']==c['room']),None)) for c in con]
    ARC={(c['a'][0],c['a'][1]):c['arc'] for c in con if c.get('arc')};rnd2=lambda p:next((v for k,v in ARC.items() if math.dist(k,(p.x,p.y))<1e-3),None);tol=.14 if ARC else .08
    C=[c for c in C if c[3]];hallz=[c for c in C if c[3]['hall']];r0=next((c[3] for c in C if not c[3]['hall']),C[0][3] if C else None)
    if not r0: return
    plain=r0['spec'].get('plain');is_lib_jib=(it is not None and it.get('name')=='MainHouse-L2-cased-3');m=wood(r0,kind=='window');zf=min(c[3]['z0'] for c in C) if kind=='window' else z0;toF=kind=='window' and z['wing']=='MainHouse' and z['floor']>1
    base=zf if (toF or kind!='window') else z0;cen=sum((V((*p,0)) for p in z['ring']),V((0,0,0)))/len(z['ring'])
    a=b_=None
    if it: a,b_=V((*it['a'],0)),V((*it['b'],0));o=V((*it['out'],0)).normalized();dep=(V((*it['ai'],0))-a).length
    for (p,r),open_ in zip(ring_edges(z),z.get('open') or [False]*99):
        L=(r-p).length
        if not lined or open_ and (kind!='window' or abs((r-p).dot(o))<L*.5) or L<.02 or any(near(p,c[0],c[1],tol) and near(r,c[0],c[1],tol) for c in C): continue
        if kind=='window' and abs((r-p).dot(o))<L*.5 and max(-(p-a).dot(o),-(r-a).dot(o))<.3: continue      # the outer edge, square or skewed as in the bows
        if kind=='window' and (p-a).dot(o)>-dep*.9 and (r-a).dot(o)>-dep*.9 and dep<.5: continue            # box zone, hidden behind the sash frame
        if kind=='window' and any(abs((r-p).dot(c[2]))<L*.5 and min((p-c[0]).dot(c[2]),(r-c[0]).dot(c[2]))>-.03 for c in C): continue      # the open side toward the room, where the splay runs past the room's face
        if kind!='window' and it and abs((r-p).dot(o))<L*.5: continue      # J1 fix: portal edges across a doorway are walk-through openings, never panelled jamb linings
        d=(r-p)/L;n=V((-d.y,d.x,0))
        if kind=='cased' and L>.5 and any(abs(d.dot(c[1]-c[0]))>.9*(c[1]-c[0]).length for c in C): continue      # the back of a recess is plain wall, not a panelled sheet that reads as a dead door
        if n.dot(cen-(p+r)/2)<0: n=-n
        f=F(p+Z*base,d,n)
        hgt=top-base
        if kind=='window':
            sill=z0-base;long_=L>.24 and not plain
            if long_:
                e=.02
                if sill>.25: panels(bw,f,0,0,L,sill,[(.14,.86)],[(.22,.86)],m,.012)
                rect(bw,f,0,sill,L,hgt,.004,dim(m,.5));lo=sill+.004;mid=(lo+hgt)/2
                for s0,s1,rw in((lo,mid-.003,SHUT_ROWS[:3]),(mid+.003,hgt-.015,SHUT_ROWS[3:])):
                    k0,k1=(0,.5) if rw is SHUT_ROWS[:3] or rw[0][0]<.5 else (.5,1);panels(bw,f,.003,s0,L-.003,s1,[(.13,.87)],[((x-k0)/.5,(y-k0)/.5) for x,y in rw],m,.026,edge=.024)
                lathe(bw,f(L*.5,lo+(hgt-lo)*.36,.026),n,[(.007,0),(.007,.014),(.014,.02),(.012,.03),(0,.033)],'j_knob',6)
            else: rect(bw,f,0,0,L,hgt,.008,m)
        else:
            if L>.3 and not plain and hgt>1.7: panels(bw,f,0,0,L,hgt,[(max(.1,.5-.5*(1-.16/L)),min(.9,.5+.5*(1-.16/L)))],DOOR_ROWS,m,.012)
            else: rect(bw,f,0,0,L,hgt,.008,m)
    # soffit
    R=[V((*p,0)) for p in z['ring']]
    if lined and not z.get('arch') and not(z['floor']==3 and hallz):
        q(bw,[p+Z*(top-.006) for p in R],-Z,m) if len(R)<5 else [q(bw,[R[i]+Z*(top-.006) for i in t],-Z,m) for t in tess(R)]
        if C and not plain:
            c=C[0];w=(c[1]-c[0]).length;d=(c[1]-c[0]).normalized();n=-c[2];sg=.09 if rnd2(c[0]) else 0;deep=max(((p-c[0]).dot(n) for p in R))
            wi=w if kind!='window' else min(w,(b_-a).length)
            dd=deep-(.3 if kind=='window' else .1)-sg
            if dd>.25 and wi>.5: panels(bw,F(c[0]+d*(w-wi)/2+n*(.05+sg)+Z*(top-.007),d,-Z,n),.02,.02,wi-.02,dd,[(.07,.47),(.53,.93)] if wi>.7 else [(.1,.9)],[(.12,.88)],m,.008,edge=.008)
    # sill board, breast panel and seat
    if kind=='window' and C:
        ca,cb,n,r=C[0];ai=V((*it['ai'],0));t=(b_-a).normalized();xs=[(p-a).dot(t) for p in R if -(p-a).dot(o)>min(dep,.34)-.03 and -(p-a).dot(o)<min(dep,.34)+.25]
        xs=xs if xs and max(xs)-min(xs)>.5*(b_-a).length else [0,(b_-a).length];x0,x1=min(xs),max(xs);dd=min(dep-.05,.40) if toF else .1
        if toF:                                       # the outer skin of the wall under the sill: ask the wall mesh where its inner face is
            o=(o-t*o.dot(t)).normalized();hs=[(a-h[0]).dot(o) for k in(-.42,-.2,0,.2,.42) for h in[skin(z).ray_cast((a+b_)/2+(b_-a)*k-o*1.0+Z*(zf+.3),o)] if h[0] is not None];hs=[h for h in hs if .1<h<.95];dd=max(hs)+.015 if hs else dd   # clear of its innermost point: the bow walls run askew to the sash
        f=F(a-o*dd,t,-o);W=(b_-a).length
        if toF:
            f=F(f.o+Z*zf,t,-o);sl=z0-zf;x0=max(x0-.17,-.35);x1=min(x1+.17,W+.35)
            panels(bw,f,x0,0,x1,sl-.03,[(.05,.485),(.515,.95)],[(.3,.9)],m,.012)
            bx(bw,f,x0,sl-.03,x1,sl+.004,-.24,.045,m)
            st=r['spec'].get('seats','');side='NSEW'[[n.y<-.7,n.y>.7,n.x<-.7,n.x>.7].index(True)] if max(abs(n.x),abs(n.y))>.7 else '?';ok=side in st or(st=='all') or (side=='W' and 'W1' in st and (ca.y+cb.y)/2>4)
            if ok and side+'1' in st and (ca.y+cb.y)/2<4 and side=='W': ok=False
            if ok:
                dp=(ca-a).dot(-o)-dd;ww=(cb-ca).length;fs=F(ca-n*.03+Z*zf,(cb-ca).normalized(),n);sh=.44
                bx(bf,fs,.0,.41,ww,sh+.01,-dp+.03,.05,m);rect(bf,fs,0,0,ww,.41,0,m)
                for q0,q1 in((.06,.48),(.52,.94)): bx(bf,fs,ww*q0,.09,ww*q1,.35,0,.012,m);rect(bf,fs,ww*q0+.03,.12,ww*q1-.03,.32,.017,'j_grille')
        else: bx(bw,F(ca+Z*z0,(cb-ca).normalized(),n),-.05,-.035,(cb-ca).length+.05,.0,-.02,.05,m)
    # architraves
    for ca,cb,n,r in C:
        if r['hall'] or (kind=='cased' and (cb-ca).length>1.75): continue
        if is_lib_jib and r['code']=='MH-L2010': continue  # J4 fix: hidden bookshelf door has no white architrave on Library side
        if any(c.get('dup') and c['room']==r['code'] and abs(c['a'][0]-ca.x)+abs(c['a'][1]-ca.y)<.02 for c in z['con']): continue
        if it and it.get('jib') and n.dot(V((*it['out'],0)))<0:      # jib door: a flat band round it, in the wall's own paint (owner's photograph, 2027-01-02)
            d=(cb-ca).normalized();ff=F(ca+Z*r['z0'],d,n);w=(cb-ca).length;hh=top-r['z0'];[bx(bw,ff,x0,y0,x1,y1,0,.006,jibm(z,it['out'])) for x0,y0,x1,y1 in((-.09,0,0,hh+.09),(w,0,w+.09,hh+.09),(0,hh,w,hh+.09))];continue
        d=(cb-ca).normalized();w=(cb-ca).length;hh=top-r['z0'];aw=ARCHI[r['floor']];mm=wood(r,kind=='window');z_=r['z0'];pl=0 if (kind=='window' and not toF) else (r['spec'].get('skirting') or {}).get('h',.2)*1.02;b0=z0-.035 if pl==0 else z_+pl
        if top+aw>r['z1']-.05: aw=max(.05,r['z1']-.05-top)
        ff=F(ca+Z*z_,d,n);pr=P_ARCH(aw)
        if r['spec'].get('plain'): pr=[(0,0),(0,.02),(aw,.02),(aw,0)]
        sl,sr=tilt(r,ca,-d,n),tilt(r,cb,d,n);path=[ff(0,b0-z_),ff(0,hh),ff(w,hh),ff(w,b0-z_)];arc=rnd2(ca)
        if arc:                                    # the head follows the curve of the wall
            sag=lambda x:math.sqrt(arc[2]**2-(x-w/2)**2)-math.sqrt(arc[2]**2-w*w/4);k_=max(4,round(w/.12));path[2:2]=[ff(w*i/k_,hh,-sag(w*i/k_)) for i in range(1,k_)]
        sweep(bw,path,lambda t:sl if t.z>.5 else sr if t.z<-.5 else Z.copy(),n,pr,mm,-1)
        if pl:
            for s,sv in((0,sl),(1,sr)): nn=sv.cross(Z);bx(bw,F(ff(0 if s==0 else w,0),sv if s else -sv,nn if nn.dot(n)>0 else -nn),-aw-.008 if s==0 else -.004,0,.004 if s==0 else aw+.008,pl,-.02,.052,mm)
        dc=r['spec'].get('doorcase');dc=dc.get(wall_of(n),dc.get('')) if isinstance(dc,dict) else dc
        if kind=='door' and dc and r['floor']==2 and not(r['code']=='MH-L2009' and abs(z['c'][0]-22.01)<.4 and z['c'][1]>14) and not(r['code']=='MH-L2017' and w<1.35 and abs(z['c'][0]-3.9)<.3): doorcase(bw,F(ff.o+n*.03,d,n) if arc else ff,w,hh,aw,mm,dc,.1 if arc else .02)
        if (kind=='window' or it and it.get('ext')) and r['spec'].get('win_cornice'):
            cd={'MH-L2011':.75}.get(r['code'],.44 if r['spec'].get('cornice',{}).get('style')=='library' else .5);y=r['z1']-r['z0']-cd-.02 if r['spec']['win_cornice'] is True else hh+aw+.12;y=max(y,hh+aw+.05)
            if y<r['z1']-r['z0']-.1: mc=paint(r['spec']['win_cornice']) if isinstance(r['spec']['win_cornice'],str) else mm;bx(bw,ff,-aw-.1,y-.13,w+aw+.1,y,-.02,.16,mc);bx(bw,ff,-aw-.13,y,w+aw+.13,y+.05,-.02,.2,mc)
def wall_of(n): return ('E' if n.x<0 else 'W') if abs(n.x)>abs(n.y) else ('N' if n.y<0 else 'S')
def skin(z,cache={}):
    from mathutils.bvhtree import BVHTree
    k=(z['wing'],z['floor'],'Walls')
    if k not in cache: b=G['bs'][k];cache[k]=BVHTree.FromPolygons([tuple(v) for v in b.v],[tuple(f) for f in b.f])
    return cache[k]
def tilt(r,p,d,n):
    """direction of the wall face running away from an opening's edge p (d along the opening's chord): bends with the bows"""
    R=r['ring'];k=len(R);b=None
    for i in range(k):
        for a,c in((R[i],R[(i+1)%k]),(R[(i+1)%k],R[i])):
            e=V((c[0]-a[0],c[1]-a[1],0));l=e.length
            if l>.03 and (V((*a,0))-p).length<.06 and e.dot(d)/l>.75 and (b is None or l>b[0]): b=(l,e/l)
    return b[1] if b else d.copy()
def tess(R):
    from mathutils.geometry import tessellate_polygon
    return tessellate_polygon([R])
def doorcase(b,f,w,h,aw,m,kind,bk=.02):
    """frieze and broken cornice over an architrave. P dining_room_entrance_detail.jpeg (hall), L2_library_W_wall.jpg (consoles)"""
    y=h+aw;x0,x1=-aw,w+aw;fh=.135 if kind!='console' else max(.135,3.17-y-.1);W=x1-x0      # Drawing Room and Library door: 3.17 to the top, tour ruler
    if kind=='console':
        x0-=.09;x1+=.09;W=x1-x0
        for s in(x0,x1-.09):
            bx(b,f,s,.29,s+.09,y-.36,-.02,.02,m)                                 # fluted strip
            for k in range(3): bx(b,f,s+.017+k*.022,.34,s+.027+k*.022,y-.42,.02,.026,m)
            pf=[(.03,y-.38),(.055,y-.36),(.055,y-.3),(.04,y-.25),(.06,y-.12),(.11,y-.03),(.12,y+fh)];
            for (d0,h0),(d1,h1) in zip(pf,pf[1:]):
                q(b,[f(s,h0,d0),f(s+.09,h0,d0),f(s+.09,h1,d1),f(s,h1,d1)],f.n,m);q(b,[f(s,h0,-.02),f(s,h0,d0),f(s,h1,d1),f(s,h1,-.02)],-f.u,m);q(b,[f(s+.09,h0,-.02),f(s+.09,h0,d0),f(s+.09,h1,d1),f(s+.09,h1,-.02)],f.u,m)
            bx(b,f,s,y-.4,s+.09,y-.38,-.02,.045,m)
    bx(b,f,x0,y,x1,y+.012,-bk,.05,m);bx(b,f,x0,y+.012,x1,y+fh,-bk,.028,m)
    if kind!='plain': t='j_scroll' if kind=='console' else 'j_frieze';e=.09 if kind=='console' else 0;grid(b,f,x0+e,y+.014,x1-e,y+fh-.002,.03,t,.05,uv=True)
    if kind=='frieze':
        for s in(x0,x1-.1): bx(b,f,s,y+.012,s+.1,y+fh,.028,.04,m);rect(b,f,s+.003,y+.016,s+.097,y+fh-.003,.041,t,[(.002,0),(.085,0),(.085,1),(.002,1)])
    def cor(xa,xb,e):                              # cornice with returned ends
        pr=[(0,.0),(.012+e,.0),(.022+e,.018),(.022+e,.03),(.07+e,.036),(.07+e,.06),(.1+e,.085),(.108+e,.1),(0,.1)]
        for (d0,h0),(d1,h1) in zip(pr,pr[1:]):
            r=f.n*(h1-h0)-Z*(d1-d0);p=lambda d,hh,s:f(xa-d if s==0 else xb+d,y+fh+hh,d);q(b,[p(d0,h0,0),p(d0,h0,1),p(d1,h1,1),p(d1,h1,0)],r,m)
            for s,uu in((0,-f.u),(1,f.u)):
                X=lambda d:xa-d if s==0 else xb+d
                q(b,[f(X(d0),y+fh+h0,-bk),f(X(d0),y+fh+h0,d0),f(X(d1),y+fh+h1,d1),f(X(d1),y+fh+h1,-bk)],uu*(h1-h0)-Z*(d1-d0),m)
    cor(x0,x1,0);cor(x0-.012,x0+.17,.028);cor(x1-.17,x1+.012,.028)
# ---------- door leaves (build.py places and hinges them)
LEAF={}
def hall_glazed(d): return d.get('wing')=='EastWing' and d.get('floor')==1 and math.dist(((d['a'][0]+d['b'][0])/2,(d['a'][1]+d['b'][1])/2),(20.19,40.23))<.4      # inner porch doors of the Main Hall: half glazed under a glazed overlight, EWL1001_E.jpg
def ew_bay_door(d): return hall_glazed(d) or d.get('wing')=='EastWing' and d.get('floor')==1 and bool(d.get('ext')) and math.dist(((d['a'][0]+d['b'][0])/2,(d['a'][1]+d['b'][1])/2),(25.91,28.591))<.3   # formerly EastWing-L1-extdoor-25; numbering shifts on rebuild
# P owner photo EW_bay_door_photo.png: 244 px from threshold to head; doors 154 px, transom rail 7 px, overlight 83 px.
def ew_bay_levels(d):
    # top of the hinged leaves, top of the fixed transom rail, above the threshold
    h=d['z1']-d['z0']
    if hall_glazed(d): return 2.68,3.07       # leaves up to the hall's impost, which runs across as the transom: EWL1001_E.jpg
    return h*154/244,h*161/244
def leaf(g,i,k,wd,ht):
    """mesh for leaf k of door i: hinge at x=0, thickness across y, origin on the floor. Cached: equal doors share one mesh. None = not ours"""
    load();d=g['M']['doors'][i]
    if d['wing'] not in WINGS or d.get('plank'): return None
    global MT,G;G=g;MT=g['MT'];fixed();z=next((z for z in J['zones'] if z['kind']=='door' and z['i']==i),None);u=V((d['b'][0]-d['a'][0],d['b'][1]-d['a'][1],0)).normalized();col={};rs=[]
    for c in(z or {}).get('con',[]):
        r=ROOM.get((c['wing'],z['floor'],c['room']))
        if r: col[V((*c['n'],0)).dot(Z.cross(u))>0]=r['spec'].get('wood') or '#dedad0';rs.append(r)
    dv=next(iter(col.values()),'#dedad0');cols=(col.get(True,dv),col.get(False,dv));cols=cols[::-1] if k else cols     # the second leaf is turned end for end
    is_lib_jib=(d.get('name')=='MainHouse-L2-cased-3')
    style='lib_jib' if is_lib_jib else 'jib' if d.get('jib') else 'hall_glazed' if hall_glazed(d) else 'ew_glazed' if ew_bay_door(d) else 'glazed' if d['fan'] else 'ext' if d['ext'] else 'six' if ht>1.9 and any(not r['spec'].get('plain') for r in rs) else 'plain'
    if style in('ew_glazed','hall_glazed'): cols=('#f3f1ea','#f3f1ea')
    key=(round(wd,2),round(ht,2),style,cols)+((k,) if style in('ew_glazed','hall_glazed') else ())
    if key in LEAF: return LEAF[key]
    b=g['B']();t=.021;ma,mb=paint(cols[0],.4),paint(cols[1],.4);y0=.012;h=ht-.018;x0,x1=.002,wd-.0005;w=x1-x0
    if style=='jib': x0+=.006;x1-=.006;w=x1-x0;h-=.006;mb=jibm(z,d['out'])      # a shadow gap all round
    fa=F((x0,t,y0),(1,0,0),(0,1,0));fb=F((x0,-t,y0),(1,0,0),(0,-1,0))
    st=min(.115,w*.16);cc=[(st/w,.5-.045/w*1.0),(.5+.045/w,1-st/w)] if w>.56 else [(st/w,1-st/w)]
    if style=='hall_glazed':                        # P EWL1001_E.jpg: one large pane over one sunk panel
        st=.09;lo0,lo1=h*.385,h*.965
        for f,m in((fa,ma),(fb,mb)):
            panels(b,f,0,0,w,lo0,[(st/w,1-st/w)],[(.31,.74)],m,shade=(dim(m,.55),dim(m,.78),dim(m,.93)))
            rect(b,f,0,lo1,w,h,0,m);rect(b,f,0,lo0,st,lo1,0,m);rect(b,f,w-st,lo0,w,lo1,0,m)
            for (a,c_,nn) in(((st,lo0),(st,lo1),V((1,0,0))),((w-st,lo0),(w-st,lo1),V((-1,0,0))),((st,lo0),(w-st,lo0),Z),((st,lo1),(w-st,lo1),-Z)): q(b,[f(*a,0),f(*c_,0),f(*c_,-t),f(*a,-t)],nn,m)
        rect(b,fa,st,lo0,w-st,lo1,-t,'glass')
    elif style=='ew_glazed':                        # P owner photo and web_int_eastwing_bay_frenchdoor_and_walledgarden_gate_2026.jpg: two by two panes over one raised panel
        st=.068;gx0,gx1=st,w-st
        H=d['z1']-d['z0'];S=SASH
        lo0=H*59/244-y0;lo1=h-H*5/244
        for f,m in((fa,ma),(fb,mb)):
            panels(b,f,0,0,w,lo0,[(st/w,1-st/w)],[(.23,.88)],m,raised=True,shade=(dim(m,.55),dim(m,.78),dim(m,.93)))
            rect(b,f,0,lo1,w,h,0,m)
            rect(b,f,0,lo0,gx0,lo1,0,m);rect(b,f,gx1,lo0,w,lo1,0,m)
            bar=S['bar']/2
            for (a,c_,nn) in(((gx0,lo0),(gx0,lo1),V((1,0,0))),((gx1,lo0),(gx1,lo1),V((-1,0,0))),((gx0,lo0),(gx1,lo0),Z),((gx0,lo1),(gx1,lo1),-Z)):
                q(b,[f(*a,0),f(*c_,0),f(*c_,-t),f(*a,-t)],nn,m)
            sx=(gx0+gx1)/2;sy=(lo0+lo1)/2
            bx(b,f,sx-bar,lo0,sx+bar,lo1,-t,-.004,m,False,'lr')
            bx(b,f,gx0,sy-bar,gx1,sy+bar,-t,-.004,m,False,'tb')
        rect(b,fa,gx0,lo0,gx1,lo1,-t,'glass')
    elif style=='glazed':                             # P L2_drawing_S_wall_front_door.jpg: two panes by three over one panel
        y=.24;gx0,gx1,gy0,gy1=st,w-st,h*.29,h-st
        for f,m in((fa,ma),(fb,mb)):
            panels(b,f,0,0,w,h*.27,[(st/w,1-st/w)],[(.28,.93)],m);rect(b,f,0,h*.27,w,gy0,0,m);rect(b,f,0,gy1,w,h,0,m);rect(b,f,0,gy0,gx0,gy1,0,m);rect(b,f,gx1,gy0,w,gy1,0,m)
            for (a,c_,nn) in(((gx0,gy0),(gx0,gy1),V((1,0,0))),((gx1,gy0),(gx1,gy1),V((-1,0,0))),((gx0,gy0),(gx1,gy0),Z),((gx0,gy1),(gx1,gy1),-Z)): q(b,[f(*a,0),f(*c_,0),f(*c_,-t),f(*a,-t)],nn,m)
            s=(gx0+gx1)/2;bx(b,f,s-.011,gy0,s+.011,gy1,-t,-.004,m,False,'lr')
            for j in(1,2): s=gy0+(gy1-gy0)*j/3;bx(b,f,gx0,s-.011,gx1,s+.011,-t,-.004,m,False,'tb')
        rect(b,fa,gx0,gy0,gx1,gy1,-t,'glass')
    elif style=='lib_jib':                           # J4 fix: flush full-depth mahogany bookcase jib leaf (local +Y = south into Library, hinged on east jamb x=15.880)
        mm='j_mahog';U,Lw=.30,.42;ct=J['lib']['counter'];top=J['lib']['top'];t_s=.035
        sh=[ct+.03+(top-.1-ct-.03)*j/6 for j in range(7)]
        fl=F((0,0,0),(1,0,0),(0,1,0));fd=F((0,-t*2,0),(1,0,0),(0,-1,0))
        panels(b,fd,0,0,wd,ht,cc,DOOR_ROWS,mb,raised=True,shade=(dim(mb,.55),dim(mb,.78),dim(mb,.93)))
        bx(b,fl,0,0,wd,ht,0,.025,mm)
        bx(b,fl,0,0,wd,.09,0,Lw+.01,mm)
        bx(b,fl,0,0,t_s+.02,ct,0,Lw,mm,ends='lr');bx(b,fl,wd-t_s-.02,0,wd,ct,0,Lw,mm,ends='lr')
        bx(b,fl,0,ct-.03,wd,ct+.005,0,Lw+.03,mm)
        bx(b,fl,0,ct,t_s,ht,0,U,mm,ends='lr');bx(b,fl,wd-t_s,ct,wd,ht,0,U,mm,ends='lr')
        for y_a,y_b in((.09,.52),(.545,ct-.04)):
            bx(b,fl,t_s,y_b,wd-t_s,y_b+.022,.02,Lw-.03,mm,ends='tb')
            hh=(y_b-y_a-.05)*.86
            rect(b,fl,t_s+.024,y_a,wd-t_s-.024,y_a+hh,Lw-.09,'j_books',[(0.004,0.17),(0.49,0.17),(0.49,0.33),(0.004,0.33)])
        for idx_s,(y_a,y_b) in enumerate(zip(sh[:4],sh[1:5])):
            bx(b,fl,t_s,y_b-.024,wd-t_s,y_b,.02,U-.015,mm,ends='tb')
            v1=1-(idx_s%6)/6-.004;v0=v1-1/6+.008;hh=(y_b-y_a-.026)*.86
            rect(b,fl,t_s+.004,y_a,wd-t_s-.004,y_a+hh,U-.05,'j_books',[(0.504,v0),(0.99,v0),(0.99,v1),(0.504,v1)])
        rect(b,fl,t_s+.004,sh[4],wd-t_s-.004,ht-.008,U-.05,'j_books',[(0.004,0.50),(0.49,0.50),(0.49,0.66),(0.004,0.66)])
    else:
        rw=[(.07,.46),(.54,.94)] if style in('plain','jib') else DOOR_ROWS if style=='six' else [(.05,.27),(.32,.54),(.59,.78),(.83,.95)]
        if style=='jib': rect(b,fb,0,0,w,h,0,mb)
        for f,m in((fa,ma),(fb,mb))[:1 if style=='jib' else 2]: panels(b,f,0,0,w,h,cc,rw,m,raised=style!='plain',shade=(dim(m,.55),dim(m,.78),dim(m,.93)))   # leaves carry one flat ambient value in the viewer, so the mouldings get their shadow in paint
    if style!='lib_jib':
        for p,r,nn,m in(((x0,y0),(x0,y0+h),(-1,0,0),ma),((x1,y0),(x1,y0+h),(1,0,0),ma),((x0,y0),(x1,y0),(0,0,-1),ma),((x0,y0+h),(x1,y0+h),(0,0,1),ma)): q(b,[(p[0],-t,p[1]),(r[0],-t,r[1]),(r[0],t,r[1]),(p[0],t,p[1])],V(nn),m)
    for s in((1,-1) if style=='ew_glazed' and k==0 else ()):
        f=F((wd-.034,s*t,h-.14),(1,0,0),(0,s,0))
        bx(b,f,-.015,-.12,.015,.12,0,.012,'j_knob',False,'lrtb')   # dark vertical latch at the head of the meeting stiles
        bx(b,f,-.025,.02,.025,.055,.012,.025,'j_knob',False,'lrtb')
    for s in(() if style=='ew_glazed' or style=='hall_glazed' and k==0 else (-1,) if style=='lib_jib' else (1,) if style=='jib' else (1,-1)):  # J4 fix: knob only on Dining Room face (local -Y)
        f=F((wd-.065,s*t,.90 if style=='hall_glazed' else 1.0),(1,0,0),(0,s,0));kc='j_knob';lathe(b,f(0,0,0),f.n,[(.024,0),(.024,.004),(.009,.006),(.009,.03),(.022,.036),(.027,.047),(.022,.058),(0,.062)],kc,8)
        if style=='six': bx(b,f,-.03,.1,.03,.4,0,.003,'j_knob',False,'');bx(b,f,-.008,-.1,.008,-.06,0,.004,'j_knob',False,'')
    for zz in((.25,ht-.25) if ht<2 else (.25,ht/2,ht-.25)): bx(b,F((0,t-.004,zz),(0,1,0),(-1,0,0)),-.004,-.05,.012,.05,-.004,.004,'j_brass')
    palette(b);ob=b.obj('leafmesh',None);me=ob.data;g['bpy'].data.objects.remove(ob);LEAF[key]=me;return me
def fan(b,bg,f,cx,y0,R,ry,nb,hr,m,top=None):
    """semicircular light: nb segments, half-round hub hr, optional solid spandrels up to top"""
    n=16;arc=[(cx-R*math.cos(math.pi*i/n),y0+ry*math.sin(math.pi*i/n)) for i in range(n+1)];o,u=f.n,f.u
    if top:
        for s in(1,-1):
            for (xa,ya),(xb,yb) in zip(arc,arc[1:]): q(b,[f(xa,ya,.02*s),f(xb,yb,.02*s),f(xb,top,.02*s),f(xa,top,.02*s)],o*s,m)
    for (xa,ya),(xb,yb) in zip(arc,arc[1:]): q(b,[f(xa,ya,-.02),f(xb,yb,-.02),f(xb,yb,.02),f(xa,ya,.02)],Z*(y0-ya-.01)+u*(cx-(xa+xb)/2),m)
    q(bg,[f(x,y) for x,y in arc],o,'glass');hub=[(cx-hr*math.cos(math.pi*i/8),y0+hr*math.sin(math.pi*i/8)) for i in range(9)]
    for i in range(8):
        for s in(1,-1): q(b,[f(*hub[i],.012*s),f(*hub[i+1],.012*s),f(hub[i+1][0]*.8+cx*.2,(hub[i+1][1]-y0)*.8+y0,.012*s),f(hub[i][0]*.8+cx*.2,(hub[i][1]-y0)*.8+y0,.012*s)],o*s,m)
    for i in range(1,nb):
        t=math.pi*i/nb;xa,ya=cx-hr*math.cos(t),y0+hr*math.sin(t);xb,yb=cx-R*math.cos(t),y0+ry*math.sin(t);dv=u*(xb-xa)+Z*(yb-ya);l=dv.length;dv/=l;bx(b,F(f(xa,ya),dv.cross(o),o,dv),-.012,0,.012,l,-.014,.014,m,True,'lr')
def frame(z,d,bw,bg):
    """door frame and stop round the leaf, fanlight of the front door"""
    a,c=V((*d['a'],0)),V((*d['b'],0));u=c-a;W=u.length;u/=W;o=V((*d['out'],0));o=(o-u*o.dot(u)).normalized();dep=(V((*d['ai'],0))-a).length;p=a-o*(dep-.04 if d['name']=='MainHouse-L2-cased-3' else dep-.021 if d.get('jib') else min(dep*.5,.25));h=d['z1']-d['z0'];r=next((ROOM.get((x['wing'],z['floor'],x['room'])) for x in z['con']),None) if z else None
    m=paint('#f3f1ea',.4) if ew_bay_door(d) else wood(r);f=F(p+Z*d['z0'],u,o);e=.05;hf=2.55 if d['fan'] else h;jb=d.get('jib');lo=-.021 if jb else -.055
    if jb: m=jibm(z,d['out'])
    for s0,s1 in((0,e),(W-e,W)): bx(bw,f,s0,0,s1,h,lo,.055,m,True,'lr')
    bx(bw,f,e,h-e,W-e,h,lo,.055,m,True,'b')
    if ew_bay_door(d):
        # Fixed transom rail and fixed eight-pane overlight; only the two leaves below it open.
        dh,oh=ew_bay_levels(d);S=SASH;st=.03;cw=.068
        bx(bw,f,e,dh,W-e,oh,-.065,.065,m,True,'lrtb')
        y0,y1=oh,h-e
        bx(bw,f,e,y0,e+st,y1,-.025,.025,m,True,'lr')
        bx(bw,f,W-e-st,y0,W-e,y1,-.025,.025,m,True,'lr')
        hg=hall_glazed(d)                        # hall: one undivided overlight, and the impost moulding across the transom
        if hg:
            for s in(1,-1): sweep(bw,[f(e,oh,.055*s),f(W-e,oh,.055*s)][::1 if left(u).dot(o)*s>0 else -1],left,Z,P_IMP,m)
        else: bx(bw,f,W/2-cw,y0,W/2+cw,y1,-.03,.03,m,True,'lr')
        for gx0,gx1 in ((e+st,W-e-st),) if hg else ((e+st,W/2-cw),(W/2+cw,W-e-st)):
            bx(bw,f,gx0,y1-.02,gx1,y1,-.025,.025,m,True,'b')
            gy1=y1-.02;bar=S['bar']/2
            sx=(gx0+gx1)/2;sy=(y0+gy1)/2
            if not hg: bx(bw,f,sx-bar,y0,sx+bar,gy1,-.018,.018,m,True,'lr');bx(bw,f,gx0,sy-bar,gx1,sy+bar,-.018,.018,m,True,'tb')
            rect(bg,f,gx0,y0,gx1,gy1,0,'glass')
        for s0,s1 in((e,e+.014),(W-e-.014,W-e)): bx(bw,f,s0,0,s1,dh,-.05,-.026,m,False,'lr')
    elif d['fan']:
        bx(bw,f,e,hf,W-e,hf+.09,-.06,.06,m,True,'tb');y0=hf+.09;R=(W-2*e)/2;H=h-e-y0;ry=min(R,H-.02);fan(bw,bg,f,W/2,y0,R,ry,8,.2,m,h-e)
    else:
        t0,t1=(.026,.05) if jb else (-.05,-.026);m='j_shadow' if jb else m
        for s0,s1 in((e,e+.014),(W-e-.014,W-e)): bx(bw,f,s0,0,s1,h-e,t0,t1,m,bool(jb),'lr')
        bx(bw,f,e,h-e-.014,W-e,h-e,t0,t1,m,bool(jb),'b')
# ---------- mouldings round a room
def left(d): return Z.cross(d)
def mouldings(r):
    s=r['spec'];b=G['bld'](r['wing'],r['floor'],'Mouldings_nocollide');z0=r['z0'];col=lambda k,dv=None:paint((k or {}).get('colour') or dv or s.get('wood') or '#dedad0')
    sk=s.get('skirting') or {};h=min(max(float(sk.get('h') or .2),.08),.5);w=paint(sk['colour']) if sk.get('colour') else wood(r)
    P3=lambda l,z:[(x,y,z) for x,y in l]
    for l in r.get('sk',[]): sweep(b,P3(l,z0),left,Z,P_SKIRT(h),w)
    d=s.get('dado')
    if d and not d.get('norail'):
        rm=paint(d.get('rail') or s.get('wood') or '#dedad0')
        for l in r.get('dado',[]):
            sweep(b,P3(l,z0+(d.get('h') or .85)),left,Z,P_DADO,rm)
            if d.get('dentil'): blocks(b,P3(l,z0+(d.get('h') or .85)),False,.018,.018,-.04,-.022,.013,.012,rm)
    d=s.get('picture_rail')
    if d:
        for l in r.get('prail',[]): sweep(b,P3(l,z0+(d.get('h') or 2.6)),left,Z,P_IMP if d.get('impost') else P_PIC,wood(r))
    if s.get('vault')=='barrel': barrel(r,b)
    elif s.get('vault'): vault(r,b)
    if r['code'] in('EW-L1003','EW-L1005','MH-L1004','MH-L1007B'): return       # basement passage under the north stair, closet under the back stair: the outline runs across the open flights
    c=s.get('cornice')
    if not c or s.get('plain'): return
    st=c.get('style_key') or c.get('style') or 'plain'
    if st not in CORN: t=st.lower();dr=float(c.get('drop') or .15);st='cove' if 'cove' in t and dr>.4 else 'grand' if any(k in t for k in('dentil','modillion','frieze','enrich')) or dr>.24 else 'small' if dr<.1 else 'plain'
    if 'cornice' in s and st in('grand','library') and r['floor']==3: st='grand3'
    m=ceilm(c.get('colour') or '#e9e6de');ring=P3(r['ring'],r['z1'])
    mats={'library':{4:('j_libfrieze',2.05)},'band':{2:('j_band',6.911)}}.get(st)
    if r['code']=='MH-L2011': return drawing_ceiling(r,b,m)
    ok=[ring] if not r.get('open') else r['open']
    sweep(b,ring,left,Z,CORN[st],m,closed=True,mats=mats)
    if st in DENT: blocks(b,ring,True,*DENT[st][:2],*DENT[st][2:],m)
    for y in s.get('ribs',[]):                       # ceiling beams, wall to wall, a small moulding on both sides
        xs=sorted(x0+(y-ya)*(xb-x0)/(yb-ya) for (x0,ya),(xb,yb) in zip(r['ring'],r['ring'][1:]+r['ring'][:1]) if (ya>y)!=(yb>y))
        f=F(V((xs[0],y,r['z1'])),V((1,0,0)),-Z,V((0,1,0)));L=xs[-1]-xs[0];w_,h_=.17,.2;grid(b,f,0,-w_,L,w_,h_,m,.17)
        for e in(-1,1): grid(b,F(f.o+V((0,e*w_,0)),V((1,0,0)),V((0,e,0)),-Z),0,0,L,h_,0,m,.1);sweep(b,[f(0,e*w_,0),f(L,e*w_,0)],lambda t,e=e:V((0,e,0)),Z,CORN['small'],m)
    if s.get('rose'):
        from_=r['bb'];cx,cy=((from_[0]+from_[2])/2,(from_[1]+from_[3])/2) if r['code']!='MH-L2009' else (from_[0]+5.4,(from_[1]+from_[3])/2);rose(b,cx,cy,r['z1'],float(s['rose']))
def barrel(r,b):
    """MH-L1010: one segmental barrel vault running E-W, limewashed. P L1010_beer_cellar_E.jpg; springing scaled by eye off that picture"""
    x0,y0,x1,y1=r['bb'];m=ceilm(r['spec']['ceiling']);H=r['z1']-r['z0']-.012;h=.38*H;a=(y1-y0)/2;R=(h*h+a*a)/(2*h);n=20
    Q=[((y0+y1)/2+a*t,r['z0']+H-R+math.sqrt(R*R-(a*t)**2)) for t in(-1+2*i/n for i in range(n+1))];assert abs(Q[0][1]-(r['z0']+H-h))<1e-6
    for (ya,za),(yb,zb) in zip(Q,Q[1:]): q(b,[(x0,ya,za),(x1,ya,za),(x1,yb,zb),(x0,yb,zb)],-Z,m)
def vault(r,b):
    """EW-L1001: groined vault over the hall and over the bay south of the piers, a cross arch between. P EWL1001_E.jpg, web_int_basement_room_fireplace_northhall_2026.jpg (ring), web_int_eastwing_vaulted_hall_steps.jpg"""
    from detail_stairhall import kit
    b=G['bs'].setdefault((r['wing'],r['floor'],'VaultMouldings_nocollide'),kit(G)[2]())      # welds and smooths: flat strips each kept their own light and showed as facets
    m=ceilm(r['spec'].get('ceiling') or '#d6d5cf');zs=r['z0']+3.07;top=r['z1']-.012;xf=x0=max(p[0] for p in r['ring'] if 36<p[1]<39 and p[0]<18);x1=r['bb'][2];pier=[p for p in r['ring'] if 33.7<p[1]<34.6]
    pw=max(p[0] for p in pier if p[0]<20);pe=min(p[0] for p in pier if p[0]>20);ya,yb=33.68,34.89;y0,y1=r['bb'][1],r['bb'][3]
    def seg(t,h,a): R=(h*h+a*a)/(2*h);return math.sqrt(max(0,R*R-(t*a)**2))-(R-h)         # segmental arch: height at t (-1..1) of half span a, rise h
    assert abs(seg(0,1,2.7)-1)<1e-9 and abs(seg(1,1,2.7))<1e-9
    H=top-zs;n=24;T=[-1+2*i/n for i in range(n+1)];hz=lambda t:zs+H*seg(t,1,2.2)
    for (u0,u1),(v0,v1) in(((x0,x1),(yb,y1)),((x0,x1),(y0,ya))):                       # two crossing barrels of one profile meet on the diagonals; every strip is flat, so it takes the light evenly
        P=lambda u,v,z:V(((u0+u1)/2+(u1-u0)/2*u,(v0+v1)/2+(v1-v0)/2*v,z))
        for t0,t1 in zip(T,T[1:]):
            for s in(-1,1):
                for k in range(3):
                    e=lambda t,k:s*(abs(t)+(1-abs(t))*k/3);R_=[(t0,e(t0,k)),(t1,e(t1,k)),(t1,e(t1,k+1)),(t0,e(t0,k+1))]
                    for sw in(0,1):
                        p=[P(*(a[::-1] if sw else a),hz(a[0])) for a in R_];p=[c for m_,c in enumerate(p) if (c-p[m_-1]).length>1e-5]
                        if len(p)>2: q(b,p,-Z,m)
    cx,hw=(pw+pe)/2,(pe-pw)/2;h=H-.22;Q=[(cx+hw*t,zs+seg(t,h,hw)) for t in T]
    for (xa,za),(xb,zb) in zip(Q,Q[1:]):
        q(b,[(xa,ya,za),(xb,ya,zb),(xb,yb,zb),(xa,yb,za)],-Z,m)
        for y,nn in((ya,V((0,-1,0))),(yb,V((0,1,0)))): q(b,[(xa,y,za),(xb,y,zb),(xb,y,top+.01),(xa,y,top+.01)],nn,m)
    wd_=wood(r);low=lambda n_:lambda t:t.cross(n_) if t.cross(n_).z<0 else -t.cross(n_)
    RIB=[(0,-.02),(0,.03),(.045,.03),(.065,.014),(.065,-.02)];GR=[(-.05,-.06),(-.05,.006),(-.025,.022),(.025,.022),(.05,.006),(.05,-.06)]
    for v0,v1,yw in((yb,y1,y1),(y0,ya,y0)):              # ribs on the groins and round the wall arches, a moulded face on the cross arch: EWL1001_E.jpg, web_int_eastwing_vaulted_hall_steps.jpg
        X=lambda t:(x0+x1)/2+(x1-x0)/2*t;Y=lambda t:(v0+v1)/2+(v1-v0)/2*t;ny=V((0,-1 if yw==y1 else 1,0))
        for xw,nx in((x0,V((1,0,0))),(x1,V((-1,0,0)))): sweep(b,[(xw,Y(t),hz(t)) for t in T],low(nx),nx,RIB,wd_,-1)
        sweep(b,[(X(t),yw,hz(t)) for t in T],low(ny),ny,RIB,wd_,-1)
        for sy in(-1,1):
            for sx in(-1,1):                                  # each stops under the ring in the middle of the main vault
                R0=.44 if yw==y1 else 0;t0=R0/math.hypot((x1-x0)/2,(v1-v0)/2);sweep(b,[(X(sx*t),Y(sy*t),hz(t)) for t in(t0,*[t for t in T if t>t0+.02])],lambda t:Z.cross(t).normalized(),-Z,GR,wd_,-1)
    for y,ny in((ya,V((0,-1,0))),(yb,V((0,1,0)))): sweep(b,[(x,y,z) for x,z in Q],lambda t,ny=ny:-low(ny)(t),ny,P_ARCH(.2),wd_,-1)
    d=V((0,-1,0));n_=V((1,0,0));xb=min(p[0] for p in r['ring'] if p[1]>35);f=F(V((xf,37.36,r['z0'])),d,n_);hw=1.115      # on the hall's face of the wall; the reveal behind it is lined up to the stair
    arc=[f(hw*t,3.14+.40*math.sqrt(max(0,1-t*t))) for t in(-math.cos(math.pi*i/28) for i in range(29))]      # surround and keystone of the arch to the stair
    wm_=wallm(r['spec'].get('wall') or '#cfcbc0',r)
    top_=[V((c.x,c.y,hz((c.y-(yb+y1)/2)/((y1-yb)/2))+.02)) for c in arc]
    for i in range(len(arc)-1): q(b,[c+n_*.004 for c in(arc[i],arc[i+1],top_[i+1],top_[i])],n_,wm_);q(b,[arc[i],arc[i+1],arc[i+1]+n_*(xb-xf),arc[i]+n_*(xb-xf)],-Z,wm_)      # one facing over the stepped head, up to the vault
    sweep(b,[f(-hw,3.07),*arc,f(hw,3.07)],lambda t:t.cross(n_),n_,P_ARCH(.2),wood(r),-1);bx(b,f,-.09,3.50,.09,3.78,-.02,.09,wood(r))
    n_=V((0,-1,0));f=F(V((20.195,y1,r['z0'])),V((-1,0,0)),n_);hw=.90;arc=[f(hw*t,3.49+.28*math.sqrt(max(0,1-t*t))) for t in(-math.cos(math.pi*i/28) for i in range(29))]      # the same frame over the north entrance door, standing on the impost: tour view ss=6, heights scaled off it
    sweep(b,[f(-hw,3.12),*arc,f(hw,3.12)],lambda t:t.cross(n_),n_,P_ARCH(.2),wood(r),-1);bx(b,f,-.08,3.75,.08,4.0,-.02,.08,wood(r))
    lathe(b,V(((x0+x1)/2,(yb+y1)/2,top)),-Z,[(.52,-.01),(.52,.02),(.47,.05),(.40,.05),(.36,.02),(.36,-.01)],m,24)
def blocks(b,ring,closed,w,gap,h0,h1,d0,dp,m):       # dentils: boxes at an even pitch, clear of the corners
    P=[V(p) for p in ring];n=len(P)
    for i in range(n if closed else n-1):
        p,r=P[i],P[(i+1)%n];L=(r-p).length
        d=(r-p)/L if L else V((0,0,0))
        if L<.5 and closed and all(d.dot((P[(i+a+1)%n]-P[(i+a)%n]).normalized())>.98 for a in(-1,1)):      # a facet of a bow: the row runs on over it at the same pitch
            k=max(1,round(L/(w+gap)));f=F(p,d,left(d))
            for j in range(k): x=(j+.5)*L/k-w/2;bx(b,f,x,h0,x+w,h1,d0,d0+dp,m,False,'lrb')
            continue
        if L<.3: continue
        k=int((L-d0*2)/(w+gap));o0=(L-k*(w+gap)+gap)/2;f=F(p,d,left(d))
        for j in range(k): x=o0+j*(w+gap);bx(b,f,x,h0,x+w,h1,d0,d0+dp,m,False,'lrb')
def rose(b,cx,cy,z,R):
    n=40
    for (r0,h0),(r1,h1) in zip([(R,.0),(R*.97,.035),(R*.85,.03),(R*.8,.055),(R*.32,.02),(R*.26,.06)],[(R*.97,.035),(R*.85,.03),(R*.8,.055),(R*.32,.02),(R*.26,.06),(0,.075)]):
        for i in range(n):
            a,c=2*math.pi*i/n,2*math.pi*(i+1)/n;pt=[(r0,a,h0),(r0,c,h0)]+([(r1,c,h1),(r1,a,h1)] if r1 else [(0,a,h1)]);p=[V((cx+x*math.cos(t),cy+x*math.sin(t),z-h)) for x,t,h in pt];q(b,p,-Z,'j_rose',[(.5+x/R/2*math.cos(t),.5+x/R/2*math.sin(t)) for x,t,h in pt])
# ---------- Drawing Room: cove in the east bay, flat cornice in the west, column screen between. P L2_drawing_*.jpg, web_int_ballroom_red.jpg
def drawing_ceiling(r,b,m):
    col=G['M']['intcols'];xb=col[0][0];z=r['z1'];x0,y0,x1,y1=r['bb'];zb=z-.62
    e=[p for p in r['ring'] if p[0]>xb+.45];w=[p for p in r['ring'] if p[0]<xb-.45]
    fx=lambda s:[(x0,y0),(xb-.3,y0),(xb-.3,y1),(x0,y1)] if s=='w' else [(xb+.3,y0),(x1,y0),(x1,y1),(xb+.3,y1)]
    zw=r['z0']+4.17;P3=lambda l,z=z:[(x,y,z) for x,y in l]        # west bay: flat embossed ceiling .33 lower (Survey A), roundel and fluted frieze off the scan
    q(b,P3([(x0,y0),(xb-.1,y0),(xb-.1,y1),(x0,y1)],zw),-Z,m)
    sweep(b,P3(fx('w'),zw),left,Z,CORN['drawW'],m,closed=True,mats={3:('j_drawfrieze',2.05)});blocks(b,P3(fx('w'),zw),True,*DENT['grand'],m);sweep(b,P3(fx('e')),left,Z,CORN['cove'],m,closed=True)
    # entablature over the screen: brackets in pairs, a flower between
    bf=G['bld'](r['wing'],2,'Fittings');B0,B1=xb-.27,xb+.27;zt=z-.66;bz0=zt-.42;L=y1-y0;bx(b,F(V((B1-.02,y0,0)),V((0,1,0)),V((1,0,0))),0,zt,L,z,-.5,0,'j_white',False,'tb')      # hangs below the cove of the east bay, as in L2_drawing_looking_W_column_screen.jpg
    for n,x in((V((1,0,0)),B1),(V((-1,0,0)),B0)):
        d=Z.cross(n);o=V((x,y0 if d.y>0 else y1,0));f=F(o,d,n)
        for a_,c_,dd in((bz0,bz0+.08,.0),(bz0+.08,bz0+.1,.03),(bz0+.1,zt-.07,-.02),(zt-.07,zt-.035,.1),(zt-.035,zt,.13)): bx(b,f,0,a_,L,c_,-.1,dd,'j_white',False,'tb')
        k=9
        for i in range(k):
            c=L*(i+.5)/k
            for s in(-.13,.13): 
                x_=c+s+L/k/2
                if x_>L-.05: continue
                pf=[(.0,bz0+.11),(.05,bz0+.13),(.03,bz0+.2),(.05,zt-.13),(.09,zt-.07)]
                for (d0,h0),(d1,h1) in zip(pf,pf[1:]):
                    q(b,[f(x_-.045,h0,d0),f(x_+.045,h0,d0),f(x_+.045,h1,d1),f(x_-.045,h1,d1)],n,'j_white')
                    for e_,uu in((-.045,-d),(.045,d)): q(b,[f(x_+e_,h0,-.02),f(x_+e_,h0,d0),f(x_+e_,h1,d1),f(x_+e_,h1,-.02)],uu,'j_white')
            lathe(b,f(c,bz0+.225,-.02),n,[(.075,0),(.07,.02),(.03,.012),(.02,.03),(0,.034)],'j_white',10)
    grid(b,F(V((B0+.1,y0,bz0)),V((1,0,0)),-Z,V((0,1,0))),0,0,B1-B0-.2,y1-y0,0,'j_white',.18)      # between the undersides of the two faces: laid over them it flickered
    for cx,cy in col: column(bf,cx,cy,r['z0'],bz0,.235)
    for cy,e in((y0,1),(y1,-1)):                    # at either wall a second fluted shaft, half sunk in it: with the free one it makes the pair of L2_drawing_looking_W_column_screen.jpg
        dpt=max([abs(p[1]-cy) for p in r['ring'] if abs(p[0]-xb)<.4 and abs(p[1]-cy)<1]+[0]);column(bf,xb,cy+e*(dpt+.03),r['z0'],bz0,.2,False);yc=min((c[1] for c in col),key=lambda v:abs(v-cy))-e*.341;bx(bf,F(V((xb,0,r['z0'])),V((1,0,0)),V((0,-1,0))),-.341,0,.341,.17,-cy,-yc,'j_white',True)      # one plinth under the pair
def column(b,x,y,z0,z1,r,base=True):
    m='j_white';c=V((x,y,0));f=F(V((x,y,z0)),V((1,0,0)),V((0,-1,0)))
    if base: bx(b,f,-r*1.45,0,r*1.45,.17,-r*1.45,r*1.45,m,True);lathe(b,c,Z,[(r*1.38,z0+.17),(r*1.42,z0+.2),(r*1.38,z0+.235),(r*1.15,z0+.25),(r*1.15,z0+.28),(r*1.24,z0+.3),(r*1.2,z0+.33),(r*1.02,z0+.35),(r*.85,z0+.352)],m,24)      # closed in under the flutes: the red wall pier inside showed through
    n=20;za,zb=z0+(.35 if base else .17),z1-.42;ring=lambda t,k:r*(1-.14*t*t)*(1 if k%4 in(0,1) else .94)          # twenty flutes, arrises kept
    R=[]
    for t in(0,.33,.66,1): R.append([V((x+ring(t,k)*math.cos(2*math.pi*(k+.0)/(n*4)),y+ring(t,k)*math.sin(2*math.pi*k/(n*4)),za+(zb-za)*t)) for k in range(n*4)])
    for A,B_ in zip(R,R[1:]):
        for k in range(n*4): j=(k+1)%(n*4);q(b,[A[k],A[j],B_[j],B_[k]],(A[k]+A[j])/2-V((x,y,A[k].z)),m)
    lathe(b,c,Z,[(r*.78,zb-.001),(r*.87,zb),(r*.98,zb+.02),(r*.98,zb+.05),(r*.88,zb+.06),(r*.9,zb+.16),(r*1.0,zb+.3),(r*1.12,zb+.36)],m,24)
    for a in range(4):                               # corner volutes and leaves
        t=math.pi/4+a*math.pi/2;dr=V((math.cos(t),math.sin(t),0));lathe(b,V((x,y,zb+.27))+dr*r*1.18-Z.cross(dr)*.035,Z.cross(dr),[(0,-.002),(.075,0),(.075,.07),(0,.072)],m,12)
        for s in range(3): t2=t+(s-1)*.52;d2_=V((math.cos(t2),math.sin(t2),0));f=F(V((x,y,zb+.06))+d2_*r*.88,Z.cross(d2_),d2_);q(b,[f(-.045,0,.0),f(.045,0,.0),f(.05,.1,.02),f(-.05,.1,.02)],d2_,m);q(b,[f(-.05,.1,.02),f(.05,.1,.02),f(.02,.16,.055),f(-.02,.16,.055)],d2_,m)
    bx(b,f:=F(V((x,y,z1-.06)),V((1,0,0)),V((0,-1,0))),-r*1.3,0,r*1.3,.06,-r*1.3,r*1.3,m,True)
# ---------- chimneypieces
def chimney(c):
    b=G['bld'](c['wing'],c['floor'],'Fittings');n=V((*c['n'],0));u=Z.cross(n);p=V((*c['p'],c['z0']));w,h=c['w'],c['h'];st=c['style'];f=F(p,u,n);x0,x1=-w/2,w/2
    m='j_marble' if st=='library' else paint(c['colour']) if c.get('colour') else 'j_white'
    if st=='none': m=paint('#cfcac0')
    pw={'library':.29,'adam':.19}.get(st,.15);sh=.05;ow=min(w/2-pw,max(.33,min(.52,c['hole'][0]/2)));oh=min(.98,h-.26) if st!='library' else 1.02
    sl=.16 if w>1.3 else .1;o_=c.get('opt') or {};ix=ow-(.0 if st=='none' else sl*.5);sm=paint(o_['slip']) if o_.get('slip') else m;fm=paint(o_['frame'],.5) if o_.get('frame') else None;ck=paint(o_['cheek'],.25) if o_.get('cheek') else 'j_soot';bk=paint(o_['back'],.9) if o_.get('back') else 'j_soot'
    # slip and chimney breast plate between the wall's hole and the surround
    for a0,a1 in((x0+.02,-ix),(ix,x1-.02)): grid(b,f,a0,0,a1,h-.1,.012,sm)
    grid(b,f,-ix,oh-.06,ix,h-.1,.012,sm)
    if fm:
        for t in((-ix-.045,0,-ix+.02,oh-.02),(ix-.02,0,ix+.045,oh-.02),(-ix-.045,oh-.085,ix+.045,oh-.02)): bx(b,f,*t,.0,.03,fm)
        if 'shaped' in o_.get('detail',''):       # cusped iron arch
            for k in range(12):
                t0,t1=-1+k/6,-1+(k+1)/6;e=lambda t:oh-.085-.05*(1+math.cos(math.pi*2*t))*.5-.10*max(0,abs(t)-.6);q(b,[f(t0*ix,oh-.08,.02),f(t1*ix,oh-.08,.02),f(t1*ix,e(t1),.02),f(t0*ix,e(t0),.02)],n,fm)
    hw=c['hole'][0]/2+.03                           # a recess wider than the surround is walled up either side of it
    if st!='library' and hw>w/2-.02:
        r_=ROOM.get((c['wing'],c['floor'],c['code']));sp=r_['spec'];dd_=sp.get('dado') or {};up=wallm(sp.get('wall') or '#cfcbc0',r_);lo=wallm(dd_['colour'],r_) if dd_.get('colour') else up;ch=dd_.get('h',0);sk_=(sp.get('skirting') or {});sh_=float(sk_.get('h') or .2);sm_=paint(sk_['colour']) if sk_.get('colour') else wood(r_)
        for s in(-1,1):
            a0,a1=sorted((s*(w/2-.03),s*(hw+.02)))
            if ch: rect(b,f,a0,0,a1,ch,.003,lo);rect(b,f,a0,ch,a1,1.08,.003,up);bx(b,f,a0,ch-.045,a1,ch+.02,0,.03,paint(dd_.get('rail') or sp.get('wood') or '#dedad0'))
            else: rect(b,f,a0,0,a1,1.08,.003,up)
            bx(b,f,a0,0,a1,sh_,0,.02,sm_)
    dp=max(.12,min(.34,c['hole'][1]*.4-.02))        # firebox
    B_=lambda s,y,d:f(s,y,-d);iw=ix*.72
    if c['cut']:
        q(b,[f(-ix,0,.012),f(-ix,oh-.06,.012),B_(-iw,oh-.06,dp),B_(-iw,0,dp)],u,ck);q(b,[f(ix,0,.012),f(ix,oh-.06,.012),B_(iw,oh-.06,dp),B_(iw,0,dp)],-u,ck);q(b,[B_(-iw,0,dp),B_(iw,0,dp),B_(iw,oh-.06,dp),B_(-iw,oh-.06,dp)],n,bk);q(b,[f(-ix,oh-.06,.012),f(ix,oh-.06,.012),B_(iw,oh-.06,dp),B_(-iw,oh-.06,dp)],-Z,'j_soot')
        q(b,[f(-ix,.004,.012),f(ix,.004,.012),B_(iw,.004,dp),B_(-iw,.004,dp)],Z,'j_soot')
        if st!='none' and not o_.get('back'):        # basket grate
            gw=min(iw*.8,.24);g=f.at(0,0,-dp*.45)
            for k in range(6): bx(b,g,-gw+k*gw*.4-.006,.14,-gw+k*gw*.4+.006,.33,.0,.012,'j_iron')
            for y in(.14,.32): bx(b,g,-gw,y,gw,y+.014,-.005,.014,'j_iron')
            for s in(-gw,gw): bx(b,g,s-.01,0,s+.01,.37,-.01,.016,'j_iron')
            bx(b,g,-gw,.14,gw,.2,-.14,-.01,'j_iron')
    else: rect(b,f,-ix,0,ix,oh-.06,.013,'j_soot')
    if st=='none':                                   # nobody has seen it: a plain band and shelf only
        for a0,a1 in((x0,x0+.13),(x1-.13,x1)): bx(b,f,a0,0,a1,h-.04,0,.03,m)
        bx(b,f,x0,h-.2,x1,h-.04,0,.03,m);bx(b,f,x0-.03,h-.04,x1+.03,h,0,.1,m);return
    bx(b,f,x0-.12,0,x1+.12,.018,0,.5,'j_slab' if st=='library' else paint(o_['hearth'],.7) if o_.get('hearth') else 'j_white')      # hearth. P L2_library_N_*.jpg slate-grey slab; L2_drawing white kerb
    if st=='adam':
        for a0,a1,d0,d1 in((x0-.12,x1+.12,.44,.52),(x0-.12,x0-.04,.02,.44),(x1+.04,x1+.12,.02,.44)): bx(b,f,a0,.018,a1,.075,d0,d1,m)
    for s in(-1,1):
        a0,a1=(x0,x0+pw) if s<0 else (x1-pw,x1);bx(b,f,a0-.012,0,a1+.012,.13,0,.085 if st!='library' else .15,m)
        d=.07 if st!='library' else .11;yt=h-.05-(.24 if st=='adam' else .05)
        bx(b,f,a0,.13,a1,yt,0,d,m)
        panels(b,f,a0+.0,.13,a1,yt if st!='library' else h-.5,[(.2,.8)],[(.06,.94)],m,d+.004,raised=False)
        if st=='library':                            # scrolled console with an acanthus leaf. P Library_night.jpeg
            c0,c1=a0+.045,a1-.045;pf=[(.02,h-.46),(.06,h-.43),(.075,h-.37),(.06,h-.3),(.075,h-.2),(.12,h-.13),(.13,h-.1)]
            for (d0,h0),(d1,h1) in zip(pf,pf[1:]):
                q(b,[f(c0,h0,.11+d0),f(c1,h0,.11+d0),f(c1,h1,.11+d1),f(c0,h1,.11+d1)],n,m)
                for e,uu in((c0,-u),(c1,u)): q(b,[f(e,h0,.1),f(e,h0,.11+d0),f(e,h1,.11+d1),f(e,h1,.1)],uu,m)
            for k in range(3): cx=c0+(c1-c0)*(k+.5)/3;[lathe(b,f(cx,h-.41+j*.07,.11+.045+j*.008),n,[(.024,0),(.02,.018),(0,.026)],m,7) for j in range(4)]
            bx(b,f,a0-.015,h-.1,a1+.015,h-.05,0,.25,m)
    yl=oh-.02
    if st=='adam':
        bx(b,f,x0+pw,yl,x1-pw,h-.29,0,.055,m);bx(b,f,x0-.0,h-.29,x1+.0,h-.27,0,.09,m);bx(b,f,x0,h-.27,x1,h-.09,0,.075,m);rect(b,f,x0+.005,h-.265,x1-.005,h-.095,.077,'j_scroll',[(0,0),(1,0),(1,1),(0,1)])
        for k,(y,d,o_) in enumerate(((h-.09,.1,.02),(h-.07,.14,.05))): bx(b,f,x0-o_,y,x1+o_,y+.02,0,d,m)
        nd=int((w+.1)/.03);[bx(b,f,x0-.02+k*.03,h-.068,x0-.005+k*.03,h-.052,.1,.125,m,False,'lrb') for k in range(nd)]
        bx(b,f,x0-.12,h-.045,x1+.12,h,0,.24,m)
        for s0,s1 in((-ow-.0,-ow+.03),(ow-.03,ow)): bx(b,f,s0,0,s1,yl,0,.045,m)
    elif st=='library':
        bx(b,f,x0+pw,h-.27,x1-pw,h-.05,0,.09,m);panels(b,f,x0+pw,h-.18,x1-pw,h-.06,[(.03,.97)],[(.15,.85)],m,.094,raised=False)
        N=20;hw=w/2-pw;arch=lambda t:oh-.10+.05*math.cos(2*math.pi*t)*(1 if abs(t)<.5 else 1)+(-.09 if abs(t)>.92 else 0)   # serpentine head, dipping at the shell
        T=[-1+2*i/N for i in range(N+1)];ed=lambda t:(t*(hw-.06),oh-.05-.045*math.cos(math.pi*t*1.6)-(max(0,abs(t)-.82)*.9))
        for t0,t1 in zip(T,T[1:]):
            (xa,ya),(xb,yb)=ed(t0),ed(t1);q(b,[f(xa/(hw-.06)*hw,h-.27,.09),f(xb/(hw-.06)*hw,h-.27,.09),f(xb,yb,.09),f(xa,ya,.09)],n,m);q(b,[f(xa,ya,.09),f(xb,yb,.09),f(xb,yb,.0),f(xa,ya,.0)],-Z,m)
            q(b,[f(xa,ya+.035,.115),f(xb,yb+.035,.115),f(xb,yb,.095),f(xa,ya,.095)],n,m);q(b,[f(xa,ya+.035,.115),f(xb,yb+.035,.115),f(xb,yb+.06,.09),f(xa,ya+.06,.09)],n,m)
            q(b,[f(xa,ya+.003,.07),f(xb,yb+.003,.07),f(xb*.93,yb-.045,.05),f(xa*.93,ya-.045,.05)],n,'j_iron')
        ye=ed(1)[1]
        for s in(-1,1): xa,xb=sorted((s*(hw-.06),s*hw));bx(b,f,xa,.0,xb,ye+.01,0,.09,m);xa,xb=sorted((s*(hw-.06),s*(hw-.1)));bx(b,f,xa,0,xb,ye-.03,0,.07,'j_iron');xa,xb=sorted((s*(hw-.1),s*ix));bx(b,f,xa,0,xb,yl-.03,0,.03,'j_iron') if xb-xa>.02 else None
        lathe(b,f(0,oh+.07,.09),n,[(.085,0),(.08,.03),(.03,.045),(0,.05)],m,14)
        bx(b,f,x0-.03,h-.05,x1+.03,h-.035,0,.27,m);bx(b,f,x0-.07,h-.035,x1+.07,h,0,.31,m)
    else:
        D=c['opt'].get('detail','');fr=.19 if 'brackets' in D else .0;yf=h-.05-fr                       # yf: top of the frieze proper
        bx(b,f,x0+pw,yl,x1-pw,yf,0,.06,m);panels(b,f,x0+pw,yl+.01,x1-pw,yf-.01,[(.03,.97)],[(.15,.85)],m,.064,raised=False)
        for s in(-1,1):
            a0,a1=(x0,x0+pw) if s<0 else (x1-pw,x1);am=(a0+a1)/2;bx(b,f,a0,yf-pw if 'roundels' in D else yf-.05,a1,yf,0,.09,m)
            if 'roundels' in D: lathe(b,f(am,yf-pw/2,.09),n,[(pw*.36,0),(pw*.34,.012),(pw*.24,.006),(pw*.2,.012),(0,.018)],m,14)
            if 'flutes' in D: [bx(b,f,am-.045+k*.03,.18,am-.03+k*.03,yf-pw-.04,.07,.084,m,False,'lr') for k in range(4)]
            if 'consoles' in D:                      # scrolled bracket under the shelf
                pf=[(.07,yf-.46),(.10,yf-.42),(.11,yf-.34),(.09,yf-.26),(.13,yf-.14),(.19,yf-.05),(.2,yf)]
                for (d0,h0),(d1,h1) in zip(pf,pf[1:]):
                    q(b,[f(a0,h0,d0),f(a1,h0,d0),f(a1,h1,d1),f(a0,h1,d1)],n,m)
                    for e,uu in((a0,-u),(a1,u)): q(b,[f(e,h0,.05),f(e,h0,d0),f(e,h1,d1),f(e,h1,.05)],uu,m)
        if 'tablet' in D: bx(b,f,-.22,yl+.03,.22,yf-.03,.06,.085,m);panels(b,f,-.22,yl+.03,.22,yf-.03,[(.08,.92)],[(.15,.85)],m,.088,raised=False)
        if 'brackets' in D:
            bx(b,f,x0-.03,yf,x1+.03,yf+.03,0,.11,m);bx(b,f,x0,yf+.03,x1,h-.05,0,.05,m)
            for k in range(4):
                bxc=x0+.04+(w-.08)*k/3;pf=[(.05,yf+.03),(.07,yf+.05),(.09,yf+.1),(.15,yf+.15),(.18,h-.05)]
                for (d0,h0),(d1,h1) in zip(pf,pf[1:]):
                    q(b,[f(bxc-.02,h0,d0),f(bxc+.02,h0,d0),f(bxc+.02,h1,d1),f(bxc-.02,h1,d1)],n,m)
                    for e,uu in((bxc-.02,-u),(bxc+.02,u)): q(b,[f(e,h0,.05),f(e,h0,d0),f(e,h1,d1),f(e,h1,.05)],uu,m)
        sd=.24 if 'brackets' in D or 'consoles' in D else .19;bx(b,f,x0-.03,h-.05,x1+.03,h-.03,0,sd-.06,m);bx(b,f,x0-.09,h-.03,x1+.09,h,0,sd,m)
# ---------- the Library. P Library_night.jpeg, L2_library_N_bookcases_*.jpg
def library(r):
    L=J['lib']
    b=G['bld']('MainHouse',2,'Fittings');k=G['bld']('MainHouse',2,'Books_nocollide');yw=max(p[1] for p in r['ring']);z0=r['z0'];f=F(V((0,yw,z0)),V((-1,0,0)),V((0,-1,0)));X=lambda x:-x;m='j_mahog';n=f.n
    R=lambda bb,xa,y0,xb,y1,d0,d1,mm=m,back=False,ends='lrtb':bx(bb,f,X(xb),y0,X(xa),y1,d0,d1,mm,back,ends)
    U,Lw=.30,.42;top,ct=L['top'],L['counter'];seed=[0]
    def books(xa,xb,y0,y1,dp):
        i=seed[0];seed[0]+=5;s=i%12;c,rw=s//6,s%6;hh=(y1-y0)*(.80+.12*((i*37)%10)/10);u0=c*.5+.004;u1=u0+.492*min(1,(xb-xa)/1.02);v1=1-rw/6-.004;v0=v1-1/6+.008
        rect(k,f,X(xb),y0,X(xa),y0+hh,dp,'j_books',[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]);q(k,[f(X(xb),y0+hh,dp),f(X(xa),y0+hh,dp),f(X(xa),y0+hh,.03),f(X(xb),y0+hh,.03)],Z,'j_grille')
    def cornice(xa,xb,y,d,e0=True,e1=True):
        for h0,h1,dd in((0,.03,.02),(.03,.06,.045),(.06,.085,.07)): bx(b,f,X(xb)-(dd if e1 else 0),y+h0,X(xa)+(dd if e0 else 0),y+h1,0,d+dd,m)
    sh=[ct+.03+(top-.1-ct-.03)*i/6 for i in range(7)]
    for i,(xa,xb) in enumerate(L['bays']):
        t=.035;R(b,xa,ct,xa+t,top-.085,0,U,ends='lr');R(b,xb-t,ct,xb,top-.085,0,U,ends='lr');R(b,xa,0,xb,.09,0,Lw+.01);R(b,xa,0,xa+t+.02,ct,0,Lw,ends='lr');R(b,xb-t-.02,0,xb,ct,0,Lw,ends='lr');R(b,xa-.0,ct-.03,xb,ct+.005,0,Lw+.03);rect(b,f,X(xb),.09,X(xa),top,.02,m)
        for j,y in enumerate(sh[1:-1]): R(b,xa+t,y-.024,xb-t,y,0.02,U-.015,ends='tb')
        R(b,xa+t,top-.11,xb-t,top-.085,.02,U,ends='b')
        for y0,y1 in zip(sh,sh[1:]): books(xa+t+.004,xb-t-.004,y0,y1-.026,U-.05)
        for y0,y1 in((.09,.52),(.545,ct-.04)): R(b,xa+t,y1,xb-t,y1+.022,.02,Lw-.03,ends='tb');books(xa+t+.024,xb-t-.024,y0,y1-.05,Lw-.09)
        cornice(xa,xb,top-.085,U,i in(0,1,2),i in(0,1,4))
    a0,a1=L['bays'][0][1],L['bays'][1][0]                                              # two shelves over the Dining Room door
    dh=2.25;R(b,a0,dh,a1,dh+.024,0,U,back=False);rect(b,f,X(a1),dh,X(a0),top,.02,m);R(b,a0,sh[5]-.024,a1,sh[5],.02,U-.015,ends='tb');R(b,a0,top-.11,a1,top-.085,.02,U,ends='b');books(a0+.004,a1-.004,dh+.024,sh[5]-.026,U-.05);books(a0+.004,a1-.004,sh[5],top-.112,U-.05);cornice(a0,a1,top-.085,U,False,False)
    # J5 fix: stop niche shelves clear of marble chimneypiece flanks (17.53..19.25) and close dark slots beside mirror
    fp_l,fp_r=17.52,19.26
    niches=[(min(xa,fp_l),min(xb,fp_l)) if xa<18.4 else (max(xa,fp_r),max(xb,fp_r)) for xa,xb in L['niche']]
    rect(b,f,X(fp_r+.02),1.38,X(fp_l-.02),L['eave'],.018,m)  # solid mahogany back behind mirror/niche join
    for xa,xb in niches:                                                              # recessed damask panels with quadrant shelves below
        rect(b,f,X(xb),0,X(xa),2.66,.04,m);R(b,xa,0,xb,.09,0,.3)
        for y0,y1 in((1.5,1.98),(2.02,2.5)):
            e=.05;R(b,xa+e,y0,xb-e,y1,.04,.06);rect(b,f,X(xb-e-.03),y0+.03,X(xa+e+.03),y1-.03,.062,'j_damask',[(0,0),(1,0),(1,1.0),(0,1.0)]);R(b,xa+e,(y0+y1)/2-.008,xb-e,(y0+y1)/2+.008,.06,.07)
        for y in(.42,.72,ct-.01): R(b,xa,y,xb,y+.025,.04,.27)
        panels(b,f,X(xb)+.04,ct+.06,X(xa)-.04,1.44,[(.12,.88)],[(.15,.85)],m,.052);panels(b,f,X(xb)+.04,.76,X(xa)-.04,ct-.03,[(.12,.88)],[(.15,.85)],m,.052)
        for h0,h1,dd in((2.58,2.61,.07),(2.61,2.66,.1)): R(b,xa,h0,xb,h1,0,dd)
    xa,xb=L['mantel'];w=.11;mh=1.40;ev=L['eave'];ap=L['apex'];cx=(xa+xb)/2          # overmantel mirror
    xa+=.12;xb-=.12
    for s0,s1 in((xa,xa+w),(xb-w,xb)): R(b,s0,mh,s1,ev-.22,.02,.075);R(b,s0+.012,ev-.55,s1-.012,ev-.24,.075,.11);R(b,s0-.012,ev-.24,s1+.012,ev-.2,.02,.12)
    R(b,xa,ev-.2,xb,ev-.06,.02,.07);R(b,xa-.03,ev-.06,xb+.03,ev-.035,.02,.12);R(b,xa-.06,ev-.035,xb+.06,ev,.02,.16);R(b,xa+w,mh,xb-w,mh+.03,.02,.06)
    rect(b,f,X(xb-w),mh+.03,X(xa+w),ev-.2,.035,'j_mirror',[(0,0),(1,0),(1,1),(0,1)])
    for s in(-1,1):                                                                   # broken pediment and shell brackets
        e=cx+s*((xb-xa)/2+.06);t=cx+s*.17;sl=ap-ev
        for d0,off,th in((.09,-.05,.05),(.16,0,.05)):
            A,B_=f(X(e),ev+off+.0,.02),f(X(t),ap-.05+off,.02);dv=B_-A;up=Z*th;o=n*d0
            for P_,rf in(([A+o,B_+o,B_+o+up,A+o+up],n),([A+up,B_+up,B_+up+o,A+up+o],Z),([A,B_,B_+o,A+o],-Z),([B_,B_+up,B_+up+o,B_+o],dv.normalized())): q(b,P_,rf,m)
        q(b,[f(X(e),ev,.06),f(X(t),ev,.06),f(X(t)+s*.02,ap-.09,.06)],n,m)
        xo=xa if s<0 else xb;N=6;cv=[(xo+s*.30*(1-math.sin(math.pi/2*i/N)),2.66+.42*(1-math.cos(math.pi/2*i/N))) for i in range(N+1)]
        for (x_a,ya),(x_b,yb) in zip(cv,cv[1:]): q(b,[f(X(xo),2.66,.05),f(X(x_a),ya,.05),f(X(x_b),yb,.05)],n,m)
    R(b,cx-.05,ev,cx+.05,ev+.09,.02,.12);R(b,cx-.09,ev+.09,cx+.09,ev+.115,.02,.16)       # little bracket for the vase (the vase itself is loose)
def billiards(r):
    # P L2_billiards_S_wall.jpg: blind half-round light over the small south door, five segments; low cupboard in the NE corner
    b=G['bld']('MainHouse',2,'Fittings');bg=G['bld']('MainHouse',2,'Glass');m=wood(r);yw=min(p[1] for p in r['ring']);d=next((z for z in J['zones'] if z['kind']=='door' and z['floor']==2 and abs(z['c'][0]-3.9)<.3 and abs(z['c'][1]-14.88)<.3),None)
    if d:
        cn=next(c for c in d['con'] if c['room']==r['code']);n=V((*cn['n'],0));f=F(V(((cn['a'][0]+cn['b'][0])/2,(cn['a'][1]+cn['b'][1])/2,r['z0'])),Z.cross(n),n);y0,R=2.78,.80;g=f.at(0,0,.03);pts=[(-R*math.cos(math.pi*i/16),y0+R*math.sin(math.pi*i/16)) for i in range(17)]
        q(b,[f(x,y,.006) for x,y in pts],n,paint('#4a4c4e',.3));fan(b,bg,g,0,y0,R,R,5,.12,m);bx(b,f,-R-.05,y0-.05,R+.05,y0,0,.06,m)
        for (xa,ya),(xb,yb) in zip(pts,pts[1:]):
            k=1.07;P=lambda x,y,d:f(x,y0+(y-y0),d);A=(xa*k,y0+(ya-y0)*k);B=(xb*k,y0+(yb-y0)*k);q(b,[f(xa,ya,.05),f(xb,yb,.05),f(*B,.05),f(*A,.05)],n,m);q(b,[f(*A,0),f(*B,0),f(*B,.05),f(*A,.05)],Z*(ya-y0+.01)+f.u*(xa+xb),m)
    f=F(V((max(p[0] for p in r['ring']),max(p[1] for p in r['ring']),r['z0'])),V((-1,0,0)),V((0,-1,0)));c=paint('#6f9ab4');bx(b,f,0,0,1.05,.9,0,.45,c);panels(b,f,.03,.05,1.02,.86,[(.03,.48),(.52,.97)],[(.03,.97)],c,.462,raised=False);bx(b,f,0,.9,1.07,.925,0,.48,c)
def kitchen(r):
    # P web_int_kitchen_range_2026.jpg: blackened recess with a shelf beam, iron range under white tiles. West wall, centre y 30.6 from plan_tour_floor1.jpg (+/-.5 m)
    b=G['bld']('WestWing',1,'Fittings');k=paint('#2a2b2c',.85);ir='j_iron';y=30.6;x=min(p[0] for p in r['ring'] if abs(p[1]-y)<8);f=F(V((x,y,r['z0'])),V((0,1,0)),V((1,0,0)))
    for a0,a1 in((-1.75,-1.05),(1.05,3.1)): bx(b,f,a0,0,a1,2.15,0,.16,k)
    bx(b,f,-1.05,1.72,1.05,2.15,0,.16,k);bx(b,f,-1.8,2.15,3.1,2.22,0,.3,k);rect(b,f,-1.05,.85,1.05,1.72,.02,k);rect(b,f,-.75,.95,-.05,1.6,.026,paint('#d9d8cf',.25))
    for j in range(1,6): bx(b,f,-.75,.95+j*.108,-.05,.954+j*.108,.02,.029,k,False,'')
    bx(b,f,-1.0,0,1.0,.80,.02,.62,ir);bx(b,f,-1.04,.80,1.04,.85,.02,.68,paint('#6f6a63',.4))
    for c0,c1 in((-.95,-.4),(-.35,.35),(.4,.95)): panels(b,f,c0,.08,c1,.74,[(.06,.94)],[(.05,.45),(.52,.95)],ir,.626);bx(b,f,(c0+c1)/2-.12,.40,(c0+c1)/2+.12,.415,.63,.66,'j_brass')
    bx(b,f,-1.0,1.98,1.0,2.0,.2,.215,'j_brass',True)
def louvres(b,it):
    # M/P tex/ext_west_elevation.jpg: white louvred outside shutters on the two southern principal windows of the west front, leaves .73 m wide
    a,c=V((*it['a'],0)),V((*it['b'],0));u=(c-a).normalized();o=V((*it['out'],0)).normalized();W=(c-a).length;h=it['z1']-it['z0'];m=paint('#cfd0cb',.6);u_=Z.cross(o)
    for s in(0,1):
        e=(a if s==0 else c)+(-u if s==0 else u)*(.73 if (s==0)==(u_.dot(u)>0) else 0);f=F(e+Z*(it['z0']-.02),u_,o);w=.72
        for x0,x1 in((0,.06),(w-.06,w)): bx(b,f,x0,0,x1,h,.01,.05,m)
        for y0,y1 in((0,.12),(h-.07,h)): bx(b,f,.06,y0,w-.06,y1,.01,.05,m)
        rect(b,f,.06,.12,w-.06,h-.07,.016,paint('#8d8f8c',.7));n=30
        for k in range(n): y=.12+(h-.19)*k/n;q(b,[f(.06,y,.044),f(w-.06,y,.044),f(w-.06,y+(h-.19)/n*.95,.018),f(.06,y+(h-.19)/n*.95,.018)],o+Z,m)
# ---------- finishes: give every wall, floor and ceiling face the colour of the room it looks into
def finish():
    from joinery_rooms import ROOMS
    TX=H+'/../tex/';per={};cnt=0
    def elev(r,side,s):                               # (material, u0, v0, w, h) of a whole-wall picture
        x=(s.get('per_wall') or {}).get(side)
        if not x: return None
        if x.get('tex') and os.path.exists(TX+x['tex'].rsplit('.',1)[0]+'_diff.jpg'):
            t=x['tex'].rsplit('.',1)[0];MT.setdefault('je_'+t,(t,1,(1,1,1),.9));return 'je_'+t,x
        if x.get('colour'): return wallm(x['colour'],r),None
    def swap(b,i,m):
        if m not in b.ms: b.ms.append(m)
        b.m[i]=b.ms.index(m)
    zones=[(z,[V((*p,0)) for p in z['ring']]) for z in J['zones']];fires=[c for c in J['fires'] if c['cut']]
    WZ=[z for z in J['zones'] if z['kind']=='window' and z['wing']=='MainHouse']
    def inside(R,x,y):
        t=False
        for (x0,y0),(x1,y1) in zip(R,R[1:]+R[:1]):
            if (y0>y)!=(y1>y) and x<x0+(y-y0)*(x1-x0)/(y1-y0): t=not t
        return t
    def near_room(x,y,z,d=1.4):
        best=None
        for zz in J['zones']:                             # inside an opening: the room it opens on, not the nearest wall of a neighbour
            if zz['con'] and zz['z0']-.1<=z<=zz['z1']+.1 and inside(zz['ring'],x,y): k=min(zz['con'],key=lambda k:math.dist((x,y),((k['a'][0]+k['b'][0])/2,(k['a'][1]+k['b'][1])/2)));return ROOM.get((k['wing'],zz['floor'],k['room']))
        for zz,_ in zones:
            if abs(zz['c'][0]-x)<1.6 and abs(zz['c'][1]-y)<1.6 and zz['z0']-1.5<=z<=zz['z1']+1:
                for c in zz['con']:
                    e=abs((x-c['a'][0])*c['n'][0]+(y-c['a'][1])*c['n'][1])
                    if best is None or e<best[0]: best=(e,ROOM.get((c['wing'],zz['floor'],c['room'])) or None)
        return best[1] if best else None
    for (w,fl,kind),b in list(G['bs'].items()):
        if w not in WINGS or kind not in('Walls','FloorSlab','CeilingSlab') or not isinstance(fl,int): continue
        off=0;N=len(b.f);offs=[]
        for f in b.f: offs.append(off);off+=len(f)
        for i in range(N):
            P=[V(b.v[j]) for j in b.f[i]];n=nrm(P)
            if n.length<1e-9: continue
            n.normalize();c=sum(P,V((0,0,0)))/len(P);old=b.ms[b.m[i]]
            if abs(n.z)<.5:
                if kind!='Walls': continue
                t=c+n*.06;r=room_at(t.x,t.y,t.z)
                if old in XT:
                    if r: XC.setdefault((r['code'],old),[]).append((c.x,c.y,c.z,n.x,n.y))
                    continue                          # an outside face: stone's
                if not r:
                    if old in('plaster',): rr=near_room(t.x,t.y,t.z);swap(b,i,wallm(rr['spec'].get('wall') or '#cfcbc0',rr)) if rr else None
                    continue
                if fl>1 and w=='MainHouse':            # what is left of the wall inside a window recess, below the sill, is joinery
                    wz=next((zz for zz in WZ if zz['floor']==fl and c.z<zz['z0']+.02 and inside(zz['ring'],c.x+n.x*.01,c.y+n.y*.01)),None)
                    if wz: swap(b,i,wood(r));continue
                s=r['spec'];side=('E' if n.x<0 else 'W') if abs(n.x)>abs(n.y) else ('N' if n.y<0 else 'S');cnt+=1
                e=elev(r,side,s) if max(abs(n.x),abs(n.y))>.7 else None
                if not e and s.get('wall_tex'):
                    x=s['wall_tex'];t_='j_libpaper' if x=='LIB' else x.rsplit('.',1)[0]
                    if os.path.exists(TX+t_+'_diff.jpg'): sz=s.get('wall_tex_m') or [5.2,3.0];MT.setdefault('je_'+t_,(t_,1,(1,1,1),.9));e=('je_'+t_,dict(tile=sz))
                m,x=e or (wallm(s.get('wall') or '#cfcbc0',r),None)
                def uvs(pp):
                    if not x: return None
                    d=Z.cross(n);bb=r['bb']                    # left to right as you face the wall
                    o=min((V((px,py,0)).dot(d) for px,py in r['ring']))
                    dz=(s.get('dado') or {}).get('h') or 0
                    if 'tile' in x: return [((p.dot(d)-o)/x['tile'][0],(p.z-r['z0']-dz)/x['tile'][1]) for p in pp]
                    sz=list(x.get('size_m') or x.get('tex_size_m') or [0,r['z1']-r['z0']]);sz[0]=sz[0] or (bb[2]-bb[0] if side in 'NS' else bb[3]-bb[1]);x0,zz0=x.get('from_left',0),x.get('from_floor',0);return [((p.dot(d)-o-x0)/sz[0],(p.z-r['z0']-zz0)/sz[1]) for p in pp]
                da=s.get('dado');zs=[p.z for p in P];cut=r['z0']+da['h'] if da and da.get('h') else None
                if cut and min(zs)<cut-.005 and da.get('colour'):
                    dm=wallm(da['colour'],r);rd=r['code']=='MH-L2-u01'
                    if max(zs)<=cut+.005:
                        swap(b,i,dm)
                        if rd: b.uv[offs[i]:offs[i]+len(P)]=around(r,P,2.6)
                        continue
                    if len(P)==4 and abs(min(zs)-sorted(zs)[1])<1e-4:              # split at the rail
                        lo=[p if p.z<cut else V((p.x,p.y,cut)) for p in P];hi=[p if p.z>cut else V((p.x,p.y,cut)) for p in P]
                        for j,vi in enumerate(b.f[i]): b.v[vi]=tuple(lo[j])
                        swap(b,i,dm);b._f(hi,m,around(r,hi,2.6) if rd else uvs(hi))
                        if rd: b.uv[offs[i]:offs[i]+len(P)]=around(r,lo,2.6)
                        continue
                swap(b,i,m);uv=around(r,P,2.6) if r['code']=='MH-L2-u01' else uvs(P)
                if uv: b.uv[offs[i]:offs[i]+len(P)]=uv
                elif old!=m: k=MT[m][1];u=Z.cross(n);b.uv[offs[i]:offs[i]+len(P)]=[(p.dot(u)/k,p.z/k) for p in P]
            elif n.z>.5 and kind=='Walls':                 # top of the wall under a deep window: the inner sill, painted, not the outside stone
                wz=next((zz for zz,_ in zones if zz['kind']=='window' and zz['floor']==fl and abs(c.z-zz['z0'])<.03 and inside(zz['ring'],c.x,c.y)),None);r=wz and next((ROOM.get((q_['wing'],fl,q_['room'])) for q_ in wz['con']),None)
                if r: swap(b,i,wood(r,True))
            elif n.z>.5 and kind=='FloorSlab':
                r=room_at(c.x,c.y,c.z+.06,.05) or next((q_ for a_,b_ in((.2,0),(-.2,0),(0,.2),(0,-.2)) for q_ in[room_at(c.x+a_,c.y+b_,c.z+.06,.05)] if q_),None) or near_room(c.x,c.y,c.z) or next((ROOM.get((f['wing'],f['floor'],f['code'])) for f in J['fires'] if abs(f['z0']-c.z)<.1 and math.dist(f['p'],(c.x,c.y))<1.1),None)      # beside a wall: a face half under it; last: the floor of a hearth recess
                if fl==2 and w=='MainHouse' and 4.4<c.x<5.68 and 10.72<c.y<12.51: r=ROOM[('MainHouse',2,'MH-L2-u01')]      # lobby: the Study's boards run through to the hall flags (L2_hall_W_study_door_stair.jpg)
                if not r: continue
                s=r['spec'];ff=str(s.get('floor_finish') or '').lower();h=s.get('floor') or '#8d7b66';D=s.get('board_dir') or 'EW'
                if r['floor']==1 and r['wing']!='WestWing' and not s.get('floor_finish') : continue        # flags stay
                if ff=='hex' or r['hall']: continue                                                                 # hall floor: stairhall
                if any(k in ff for k in('flag','stone','tile')) and not s.get('floor_tex'): swap(b,i,'flags');continue
                if s.get('floor_tex'): m='jb_'+s['floor_tex'];MT.setdefault(m,(s['floor_tex'],2.4,(1,1,1),.45))      # photographed boards, colour included
                elif any(k in ff for k in('carpet','lino','vinyl','concrete')): m=tinted('j_paint',h,2.0,.95,.89,'jcp')
                else: m=tinted('j_boards',h,2.4,.42,.57,'jb')
                k=MT[m][1];swap(b,i,m);b.uv[offs[i]:offs[i]+len(P)]=[(p.x/k,p.y/k) if D=='NS' else (p.y/k,p.x/k) for p in P]
            elif n.z<-.5 and kind in('FloorSlab','CeilingSlab'):
                r=room_at(c.x,c.y,c.z-.05,.02) or room_at(c.x,c.y,c.z-.05,.4)      # the room under it first: with the slack alone the room above could answer, and lent its ceiling colour
                if not r: continue
                s=r['spec'];m=ceilm(s.get('ceiling') or '#e4e1d8',r)
                if s.get('ceil_tex'): m='j_cp';MT.setdefault(m,(s['ceil_tex'],.56,tuple(min(1,x/.86) for x in lin(s['ceiling'])),.9))
                k=MT[m][1];swap(b,i,m);b.uv[offs[i]:offs[i]+len(P)]=[(p.x/k,p.y/k) for p in P]
    print('finish: wall faces',cnt)
    for k,v in XC.items(): print('XC',k,len(v),[round(q,2) for q in v[len(v)//2]])
# ---------- entry
def build(g):
    global G,MT;G=g;MT=g['MT'];load();fixed();M=g['M'];bld=g['bld']
    for i,it in enumerate(M['windows']):
        if not skip('window',it): continue
        b=bld(it['wing'],it['floor'],'Sashes_nocollide');window(b,bld(it['wing'],it['floor'],'Glass'),it,paint('#e6e4dc',.4))
        if it['wing']=='MainHouse' and it['floor']==2 and it['out'][0]<-.9 and abs((it['a'][0]+it['b'][0])/2)<.2 and (it['a'][1]+it['b'][1])/2<7: louvres(b,it)
        if it['ext'] and not G['skip']('surround',it): # stone sill and lintel as build.py draws them (module stone may replace)
            a,c=V((*it['a'],0)),V((*it['b'],0));u=c-a;W=u.length;u/=W;o=V((*it['out'],0));o=(o-u*o.dot(u)).normalized();z0=it['z0'];h=it['z1']-z0;ins=.075;tb=bld(it['wing'],it['floor'],'Trim');tb.box(a-u*.1-o*ins+Z*(z0-.13),u*(W+.2),o*(ins+.09),(0,0,.13),'limestone')
            if it['wing']=='MainHouse' and it['floor']>1 and it['a'][0]>.4:
                lh=.36;L=[a-u*.04+Z*(z0+h),c+u*.04+Z*(z0+h),c+u*.2+Z*(z0+h+lh),a-u*.2+Z*(z0+h+lh)];Fr=[p+o*.035 for p in L];q(tb,Fr,o,'white');ce=sum(L,V((0,0,0)))/4
                for k in range(4): j=(k+1)%4;q(tb,[L[k],L[j],Fr[j],Fr[k]],(L[k]+L[j])/2-ce,'white')
    for z in J['zones']:
        it=M[z['kind']+'s'][z['i']] if z['i']>=0 else None
        if it and it.get('hall') and z['kind']=='door': embrasure(z,it,'door',bld(z['wing'],z['floor'],'JoineryLinings_nocollide'),None,False);continue      # module stairhall draws leaf, lining and the hall side; the room side is trimmed here
        if it and (it.get('hall') or it.get('ew') or z['kind']=='window' and it.get('arch')) or z['kind']=='cased' and any(c['room'] in('MH-ST02','MH-ST03','EW-ST001') for c in z['con']) or z['kind']=='cased' and z['wing']!='WestWing' and z['floor']==2 and 12<z['c'][0]<16.7 and 25.8<z['c'][1]<39.1: continue      # hall, ew: module stairhall draws these
        w,f=z['wing'],z['floor'];b=bld(w,f,'JoineryLinings_nocollide');embrasure(z,it,z['kind'],b,bld(w,f,'Fittings'))
        if z['kind']=='door': frame(z,it,b,bld(w,f,'Glass'))
    done={(z['i']) for z in J['zones'] if z['kind']=='door'}
    for i,d in enumerate(M['doors']):
        if d['wing'] in WINGS and i not in done and not d.get('hall'): frame(None,d,bld(d['wing'],d['floor'],'JoineryLinings_nocollide'),bld(d['wing'],d['floor'],'Glass'))
    for r in J['rooms']:
        if not r['hall']: mouldings(r)
        if r['code']=='MH-L2010': library(r)
        if r['code']=='MH-L2017': billiards(r)
        if r['code']=='WW-L1023': kitchen(r)
    for c in J['fires']: chimney(c)
    finish()
    for k,b in g['bs'].items():
        if any(s in k[2] for s in('_nocollide','Fittings')): palette(b)
    im=g['bpy'].data.images.new('pal',256,256);px=[1.0]*(256*256*4)
    for (c,_),i in PAL.items():
        for y in range(16):
            for x in range(16): o=(((i//16)*16+y)*256+(i%16)*16+x)*4;px[o:o+3]=c
    im.pixels=px;im.filepath_raw=PALF;im.file_format='JPEG';im.save(quality=98);print('palette',len(PAL),'colours')
    for q_ in g['bpy'].data.images:
        if q_.name.startswith('j_palette'): q_.reload()
    t=0
    for k,b in g['bs'].items():
        if any(s in k[2] for s in('_nocollide','Fittings')): n=sum(len(x)-2 for x in b.f);t+=n;print('  tris',k,n)
    print('joinery triangles',t)

#STONE
