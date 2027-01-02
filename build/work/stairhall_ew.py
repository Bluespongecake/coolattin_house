"""East Wing north stair EW-ST001: part of module stairhall, called from detail_stairhall.py."""
import math
# ============================================================ TABLE (metres; F = East Wing L2 floor, G = East Wing L1 floor, both from the model's levels)
# [p1] [p2] plan sheets L1, L2; [scan] tour floor plan; [aw] img/web_int_eastwing_stair_arched_window.jpg, head-on, scale set by the 3.2 m bay spacing; [k2] web_int_eastwing_vaulted_hall_steps.jpg; [ns] owner's Northern Stairs.jpeg, northern_stairs.jpeg
XW,XE,YN_,YS_=12.15,13.85,38.83,36.34      # lower walls of the well and of flight 1 [p1][p2]
PW,PE,PN,PS,PX,P0=12.10,13.90,38.86,36.31,16.60,26.20    # upper wall planes: W, E, N, S wall over flight 1, E end over the hall opening, S end [p2]
BACK=11.84                                 # wall behind the blind arches [p2]
WINY=(27.91,31.20,34.33,37.56);WINX=(13.06,15.50)         # window centres [p2]
SIDE=(27.735,31.045,34.425)                # E side arches to the corridor, 2.11 wide [p2]
RA,RING=1.055,.23;RN=.80;RC=.955           # arch radius (side and window bays), archivolt width; N bays; arch from the corridor over flight 1 [p2][aw]
LEDGE,SPR=.22,2.77                         # capping above F [aw]; springing above F, concentric with the windows [aw]
WIN=dict(r=.53,ri=.625,sill=.70,x=11.36,y=39.68)          # masonry half width outside and inside [p2], sill [aw] .62-.70; the outside record is kept
NF=(9,11,11)                               # risers, SURVEY/stairs_L1_L3.md 5.4: 31 in all; flights 2 and 3 run in one straight line
XF1=17.45;G1=.414;YF2=36.30;G2=.377;YF3=29.88;YE=YF3-(NF[2]-1)*G2             # first risers of the three flights [p1][scan]
FRZ=4.08                                   # frieze bottom above F [aw]
def arch_boxes(rect,c,r,zs,z0,z1,n=24):    # wall strip rect(a,b) cut by an arch of half width r: yields (box, z0, z1)
    xs=sorted({c-r,c+r}|{c+r*math.cos(math.pi*i/n) for i in range(1,n)})
    for a,b in zip(xs,xs[1:]): yield rect(a,b),zs+math.sqrt(max(0,r*r-min(abs(a-c),abs(b-c))**2)),z1      # clear of the true curve
def patch_model(G):
    from shapely.geometry import box,Polygon,Point
    from shapely.ops import unary_union
    from detail_stairhall import put
    from align_floors import apply_similarity
    import numpy as np
    EL,WINS,ST,ROOMS,LV,polys,ring,hol=[G[k] for k in('EL','WINS','ST','ROOMS','LV','polys','ring','hol')]
    F,g0=LV['EastWing'][2][0],LV['EastWing'][1][0];zt=LV['EastWing'][2][1]-G['SL'];zb=F-G['SL']+.005;w='EastWing';W=lambda R,a,b:put(EL,w,2,'Walls',R,a,b,name='EW-ST001 wall')
    _xf2=G.get('_XFORMS',{}).get(('EastWing',2),(1.0,np.eye(2),np.zeros(2)))
    _box0=box
    def box(x0,y0,x1,y1): return apply_similarity(_box0(x0,y0,x1,y1), _xf2)
    def _pt(x,y):
        s,R,t=_xf2; q=s*(R@np.array([x,y],float))+t; return float(q[0]),float(q[1])
    open_=box(PW,P0,PE,PN).union(box(PW,PS,PX,PN));yN=39.76
    zone=unary_union([box(11.28,26.3,PE,yN),box(PW,PS,PX,yN),box(14.60,35.66,16.56,PS+.05),box(PW,25.9,PE,26.3)]);floorhole=box(XW-.02,YF3-(NF[2]-1)*G2,XE+.02,YN_+.02).union(box(XE,YS_-.02,PX+.11,YN_+.02))
    near=box(11.2,25.8,17.7,40);out=[]
    for e in EL:
        g=Polygon(e['ext'],e['holes']).buffer(0)
        if e['wing']==w and e['kind']=='Stairs' and (e['name'] or '').startswith('EW-ST001'): continue
        if e['wing']==w and e['floor']==2 and e['kind']=='Joinery' and g.intersection(open_.buffer(.1)).area>.4*g.area: continue
        k=g
        if e['wing']==w and e['floor']==2 and e['kind']=='Walls':
            k=g.difference(zone)
            if e['z0']>F+.5: k=k.difference(unary_union([box(13.8,c-RA-.06,14.6,c+RA+.06) for c in SIDE]+[box(PE-.1,PS,14.75,PN)]))
        elif e['wing']==w and e['floor']==2 and e['kind']=='FloorSlab': k=g.union(G['HOLES'][(w,2)].intersection(near)).difference(floorhole)      # only this stair's own old hole is filled
        if k.equals(g): out.append(e)
        else: out+=[dict(e,ext=ring(p),holes=hol(p)) for p in polys(k)]
    EL[:]=out;G['HOLES'][(w,2)]=G['HOLES'][(w,2)].difference(near).union(floorhole)
    L=F+LEDGE;S=F+SPR;yr=lambda x0,x1:(lambda a,b:box(x0,a,x1,b));xr=lambda y0,y1:(lambda a,b:box(a,y0,b,y1))
    # west wall: solid to the ledge, then back wall with windows and the arcade plane before it
    W(box(11.28,26.3,PW,yN),zb,L);W(box(XW-.05,YE,XW-.025,YN_),zb,L)
    lo=26.3
    for c in WINY:
        for x0,x1,r in((11.28,11.42,WIN['r']),(11.42,BACK,WIN['ri']+.012)):
            W(box(x0,c-r,x1,c+r),L,F+WIN['sill'])
            for R,a,b in arch_boxes(yr(x0,x1),c,r,S,L,zt): W(R,a,b)
        W(box(11.28,lo,11.42,c-WIN['r']),L,zt);W(box(11.42,lo,BACK,c-WIN['ri']-.012),L,zt);W(box(11.28,c+WIN['r'],11.42,c+WIN['ri']+.012),L,zt)
        for R,a,b in arch_boxes(yr(BACK,PW),c,RA+.01,S,L,zt): W(R,a,b)
        lo=c+WIN['ri']+.012
    W(box(11.28,lo,BACK,yN),L,zt);lo=26.3
    for c in WINY: W(box(BACK,lo,PW,c-RA-.01),L,zt);lo=c+RA+.01
    W(box(BACK,lo,PW,yN),L,zt)
    # north wall
    W(box(PW,YN_+.02,PX+.09,yN),zb,L);lo=PW;l2=PW
    for c in WINX:
        for y0,y1,r in((39.61,yN,.47),(39.03,39.61,.565)):
            W(box(c-r,y0,c+r,y1),L,F+WIN['sill'])
            for R,a,b in arch_boxes(xr(y0,y1),c,r,S+(.53-.47),L,zt): W(R,a,b)
        W(box(lo,39.61,c-.47,yN),L,zt);W(box(lo,39.03,c-.565,39.61),L,zt);W(box(c+.47,39.61,c+.565,yN),L,zt);lo=c+.565
        for R,a,b in arch_boxes(xr(PN,39.03),c,RN+.01,S,L,zt): W(R,a,b)
        W(box(l2,PN,c-RN-.01,39.03),L,zt);l2=c+RN+.01
    W(box(lo,39.03,PX,yN),L,zt);W(box(l2,PN,PX,39.03),L,zt)
    # east side: parapet and arches; the arch from the corridor over flight 1; the arch at the south end
    for c in SIDE:
        W(box(PE,c-RA-.06,14.524,c+RA+.06),F,L)
        for s in(-1,1): W(box(PE,min(c+s*RA,c+s*(RA+.06)),14.524,max(c+s*RA,c+s*(RA+.06))),L,zt)
        for R,a,b in arch_boxes(yr(PE,14.524),c,RA,S,L,zt): W(R,a,b)
    W(box(XE+.02,YE,PE,YS_-.02),zb,L);c=15.59;W(box(14.60,35.66,16.60,PS),F,L)
    for a_,b_ in((14.60,c-RC),(c+RC,16.60)): W(box(a_,35.66,b_,PS),L,zt)
    for R,a,b in arch_boxes(xr(35.66,PS),c,RC,S,L,zt): W(R,a,b)
    c=(PW+PE)/2;r=(PE-PW)/2-.10
    for a_,b_ in((PW,c-r),(c+r,PE)): W(box(a_,25.90,b_,P0),F,zt)
    for R,a,b in arch_boxes(xr(25.90,P0),c,r,S,F,zt): W(R,a,b)
    ctr=lambda d:((d['a'][0]+d['b'][0])/2,(d['a'][1]+d['b'][1])/2)
    for d in WINS:
        if d['wing']==w and d['floor']==2 and d['ext'] and any(math.hypot(ctr(d)[0]-x,ctr(d)[1]-y)<.3 for x,y in [_pt(11.28,y) for y in WINY]+[_pt(x,39.76) for x in WINX]): d['ew']=True
    WINS[:]=[d for d in WINS if not(d['wing']==w and d['floor']==2 and not d.get('ew') and not d['ext'] and box(11.2,26.3,14.7,39.8).contains(Point(ctr(d))))]
    box=_box0
    n=sum(NF);r=(F-g0)/n;xl=XF1-(NF[0]-1)*G1;y2=YF2-(NF[1]-1)*G2;y3=YF3-(NF[2]-1)*G2             # lower walls stop under the stair
    cap=[(box(xl+G1*(NF[0]-2-i),YS_-.03,xl+G1*(NF[0]-1-i),YN_+.03),g0) for i in range(NF[0]-1)]+[(box(PW,YF2,xl,YN_+.03),g0+NF[0]*r)]+[(box(PW,YF2-G2*(i+1),PE,YF2-G2*i),g0+r*(NF[0]+i+1)) for i in range(NF[1]-1)]+[(box(PW,YF3,PE,y2),g0+r*(NF[0]+NF[1]))]+[(box(PW,YF3-G2*(i+1),PE,YF3-G2*i),g0+r*(NF[0]+NF[1]+i+1)) for i in range(NF[2]-1)]
    jam=unary_union([box(16.62,30,20,36.25),box(16.62,38.47,20,50)]);cap=[(q.difference(jam),t) for q,t in cap]      # the hall wall beside the first steps stays
    allc=unary_union([q[0] for q in cap]);out=[]
    for e in EL:
        g=Polygon(e['ext'],e['holes']).buffer(0)
        if not(e['wing']==w and e['floor']==1 and e['kind'] in('Walls','Joinery')) or g.intersection(allc).area<1e-4: out.append(e);continue
        put(out,w,1,e['kind'],g.difference(allc),e['z0'],e['z1'],e['mat'],e['name'])
        for p in polys(g.intersection(allc)):
            b=p.bounds;on=[(R,t) for R,t in cap if R.intersection(p).area>1e-5]
            if (b[3]-b[1] if b[1]<YF2 else b[2]-b[0])<.6: on=[(p,min(t for _,t in on))]                # a cross wall gets one flat top
            for R,t in on: put(out,w,1,e['kind'],p.intersection(R),e['z0'],min(e['z1'],t-2*r-.14),e['mat'],e['name'])
    EL[:]=out;ST[:]=[s for s in ST if not s['name'].startswith('EW-ST001')];fl=lambda a,b,wd,i,k,nm:ST.append(dict(wing=w,floor=1,a=a,b=b,width=wd,z0=g0+i*r,z1=g0+(i+k)*r,n=k,name='EW-ST001 '+nm,style='stone'))
    m=(XW+XE)/2;fl([XF1,(YS_+YN_)/2],[XF1-NF[0]*G1,(YS_+YN_)/2],YN_-YS_,0,NF[0],'flight 1');fl([m,YF2],[m,YF2-NF[1]*G2],XE-XW,NF[0],NF[1],'flight 2');fl([m,YF3],[m,YF3-NF[2]*G2],XE-XW,NF[0]+NF[1],NF[2],'flight 3')     # the last step is the landing
    ROOMS[:]=[rm for rm in ROOMS if not(rm['wing']==w and rm['floor']==1 and Polygon(rm['poly']).buffer(0).contains(Point(14.43,37.41)))]     # not a room: the ground under flight 1
    ROOMS[:]=[rm for rm in ROOMS if not(rm['wing']==w and rm['floor']==2 and apply_similarity(_box0(XE,PS,PX,PN), _xf2).buffer(.1).contains(Polygon(rm['poly']).centroid) and Polygon(rm['poly']).area<8)]
    G['landing'](w,1,box(XW,YF2,XF1-(NF[0]-1)*G1,YN_),g0+NF[0]*r,'EW-ST001 landing 1');G['landing'](w,1,box(XW,YF3,XE,YF2-(NF[1]-1)*G2),g0+(NF[0]+NF[1])*r,'EW-ST001 landing 2')
def build(g,K,nb):
    from detail_stairhall import NOSE,ORN,WH,MTS,handrail
    V,Z,SB=K;LV=g['M']['levels']['EastWing'];F,g0=LV['2'][0],LV['1'][0];L=F+LEDGE;S=F+SPR;ct=LV['2'][1]-.30;OC='sh_ochre';E='EastWing'
    # recolour the generic wall faces that look into the stair
    ins=lambda x,y:(PW-.27<x<PE+.02 and 25.88<y<39.04) or (PE<x<PX+.02 and PS-.02<y<39.04)
    b=g['bs'].get((E,2,'Walls'));off=0
    for i,q in enumerate(b.f):
        o0=off;off+=len(q);p=[V(b.v[j]) for j in q];c=sum(p,V((0,0,0)))/len(p);n=(p[1]-p[0]).cross(p[2]-p[0])
        if n.length<1e-9: continue
        n.normalize();d=c+n*.03
        if not(ins(d.x,d.y) or (PE<d.x<14.56 and 26.6<d.y<35.5)) or b.ms[b.m[i]] in('glass',): continue
        if OC not in b.ms: b.ms.append(OC)
        b.m[i]=b.ms.index(OC);k=MTS[OC][1];b.uv[o0:off]=[(e.x/k,e.y/k) for e in p] if abs(n.z)>.7 else [((e.x*-n.y+e.y*n.x)/k,e.z/k) for e in p]
    from detail_stairhall import fans
    zt=ct;zn=lambda O,n,lo,hi,ro,m=OC:(V((*O,S)),V((*n,0)),max(lo,-ro-.03),min(hi,ro+.03),min(ro+.25,zt-S),ro,m)
    fans(b,V,[zn((PW,c),(1,0),26.2-c,PN-c,RA+RING) for c in WINY]+[zn((PE,c),(-1,0),c-PS,c-P0,RA+RING) for c in SIDE]+[zn((14.524,c),(1,0),-9,9,RA+RING,'plaster') for c in SIDE]
     +[zn((c,PN),(0,-1),PW-c,PX-c,RN+RING) for c in WINX]+[zn((BACK,c),(1,0),-9,9,WIN['ri']+.075) for c in WINY]+[zn((c,39.03),(0,-1),-9,9,.565+.075) for c in WINX]+[zn((15.59,PS),(0,1),15.59-PX,15.59-PE,RC+RING),zn((13.0,P0),(0,1),13.0-PE,13.0-PW,.80+RING)],None,
     [(V((x,0,F)),V((n,0,0)),[n*q for c in cs for q in(c-RA-.22,c+RA+.22,c-RA-RING-.03,c+RA+RING+.03)]+[n*(q+e*.22) for q in ms for e in(-1,1)],[LEDGE+.2,SPR,min(SPR+RA+RING+.25,zt-F),FRZ-.004]) for x,n,cs,ms in((PW,1,WINY,[(a+c)/2 for a,c in zip(WINY,WINY[1:])]+[26.45]),(PE,-1,SIDE,[(a+c)/2 for a,c in zip(SIDE,SIDE[1:])]+[35.94,26.45]))]
     +[(V((0,PN,F)),V((0,-1,0)),[q for c in WINX for q in(c-RN-.22,c+RN+.22)]+[14.06,14.50],[LEDGE+.2,SPR,FRZ-.004]),(V((BACK,0,F)),V((1,0,0)),[q for c in WINY for q in(c-RA+.01,c+RA-.01)],[LEDGE+.02,SPR]),(V((0,39.03,F)),V((0,-1,0)),[q for c in WINX for q in(c-RN+.01,c+RN-.01)],[LEDGE+.02,SPR])])
    jm=g['bs'].get((E,2,'Mouldings_nocollide'))                # joinery's corridor skirting hides both its ends behind the responds and bakes black: drawn again below, in short lengths
    if jm: fans(jm,V,[],lambda c,n:14.45<c.x<14.66 and 26.2<c.y<PS and c.z<F+.4)
    st=nb(1,'NorthStair',E);tr=nb(2,'StairTrim_nocollide',E);cl=nb(2,'Ceiling_nocollide',E);wf=nb(2,'StairWindows_nocollide',E);wg=nb(2,'StairGlass_nocollide',E);bc=nb(2,'StairBalustrade_col',E);SM='sh_step'
    n=sum(NF);r=(F-g0)/n;X=V((1,0,0));Y=V((0,1,0));xl=XF1-(NF[0]-1)*G1;y2=YF2-(NF[1]-1)*G2;y3=YF3-(NF[2]-1)*G2
    def tread(o,G_,W,wd,t,go,z0=None):                          # walls on both sides, plastered raking soffit
        c=lambda a,b,z:o+G_*a+W*b+Z*z;s=G_.cross(W).z<0;f=lambda *p:st._f(p if s else p[::-1],SM);k=3
        a,b_=c(0,0,0),c(0,wd,0);st.run([a.xy,b_.xy] if s else [b_.xy,a.xy],NOSE,t,SM)
        for i in range(k): b0,b1=wd*i/k,wd*(i+1)/k;f(c(0,b1,t),c(go,b1,t),c(go,b0,t),c(0,b0,t));f(c(0,b1,t-r),c(0,b1,t-.05),c(0,b0,t-.05),c(0,b0,t-r))
        if z0 is None: p=[c(0,-.03,t-r-.14),c(go,-.03,t-.14),c(go,wd+.27,t-.14),c(0,wd+.27,t-r-.14)];st._f(p if s else p[::-1],'sh_white')
    for i in range(NF[0]-1):                                     # flight 1 starts in the thickness of the hall wall, which is narrower
        x=XF1-G1*i;a,b_=(36.25,38.47) if x-G1>16.60 else (YS_,YN_);tread(V((x,a,0)),-X,Y,b_-a,g0+r*(i+1),G1,0)
    for i in range(NF[1]-1): tread(V((XW,YF2-G2*i,0)),-Y,X,XE-XW,g0+r*(NF[0]+i+1),G2)
    for i in range(NF[2]-1): tread(V((XW,YF3-G2*i,0)),-Y,X,XE-XW,g0+r*(NF[0]+NF[1]+i+1),G2)
    def landing(x0,y0,x1,y1,t,edge,ext=.0):
        for i in range(3):
            for j in range(3): st._f([V((x0+(x1-x0)*(i+a)/3,y0+(y1-y0)*(j+b)/3,t)) for a,b in((0,0),(1,0),(1,1),(0,1))],SM)
        st.run(edge,NOSE,t,SM);st.run(edge,[(0,-r-.14),(0,-.05)],t,SM);st._f([V((x1+ext,y0,t-.14)),V((x0-.03,y0,t-.14)),V((x0-.03,y1,t-.14)),V((x1+ext,y1,t-.14))],WH)
    zA,zB=g0+NF[0]*r,g0+(NF[0]+NF[1])*r;landing(XW,YF2,xl,YN_,zA,[(xl,YF2),(xl,YN_)]);landing(XW,YF3,XE,y2,zB,[(XE,y2),(XW,y2)],.24);st.run([(XE,y3),(XW,y3)],NOSE,F,SM);st.run([(XE,y3),(XW,y3)],[(0,-r),(0,-.05)],F,SM);st._f([V((XW,25.87,F+.003)),V((XE,25.87,F+.003)),V((XE,y3,F+.003)),V((XW,y3,F+.003))],SM)
    # plaster below the ledge: sheets that stand on the steps
    nz2=lambda y:zA+r*(1+(YF2-y)/G2);nz3=lambda y:zB+r*(1+(YF3-y)/G2);nz1=lambda x:g0+r*(1+(XF1-x)/G1)
    pf=[(YN_,zA),(YF2,zA),(YF2-.001,nz2(YF2)),(y2,zB),(YF3,zB),(YF3-.001,nz3(YF3)),(y3,F)]
    def height(q,P):                                             # floor or nosing height along a wall
        for (a,za),(b,zb) in zip(P,P[1:]):
            if min(a,b)-1e-6<=q<=max(a,b)+1e-6: return za+(zb-za)*((q-a)/(b-a) if a!=b else 1)
        return P[-1][1]
    def sheet(p,q,h,top,skirt=True):                             # wall face on the right of p -> q
        p,q=V((*p,0)),V((*q,0));Lw=(q-p).length;k=max(1,math.ceil(Lw/.5));nn=(q-p).normalized().cross(Z)
        for i in range(k):
            a,b=p.lerp(q,i/k),p.lerp(q,(i+1)/k);ha,hb=h(a),h(b);m=4
            for j in range(m):
                z=lambda e,he:he-.35+(top-he+.35)*e;f=[a+Z*z(j/m,ha),b+Z*z(j/m,hb),b+Z*z((j+1)/m,hb),a+Z*z((j+1)/m,ha)];u=(q-p).normalized();st._f(f,OC,[(e.dot(u)/2.6,e.z/2.6) for e in f])
        if skirt:
            rows=[];m=max(2,math.ceil(Lw/.25))
            for i in range(m+1): a=p.lerp(q,i/m);rows.append([a+nn*d+Z*(h(a)+e) for d,e in((.024,-.20),(.024,.13),(.036,.137),(.034,.155),(.018,.175),(0,.18))])
            tr.loft(rows,WH)
    hy=lambda v:height(v.y,pf);h1=lambda v:zA if v.x<=xl else nz1(v.x)-.0;top=L-.02
    for a,b in zip([YE,YF3,y2,YF2],[YF3,y2,YF2,YN_]): sheet((XW,a+.0005),(XW,b-.0005),hy,top)
    for a,b in zip([YF2,y2,YF3],[y2,YF3,YE]): sheet((XE,a-.0005),(XE,b+.0005),hy,top)
    sheet((XE,YS_),(XE,YF2),lambda v:zA,top);sheet((XW,YN_),(xl,YN_),lambda v:zA,top);sheet((xl,YN_),(16.63,YN_),h1,top);sheet((16.63,YS_),(xl,YS_),h1,top);sheet((xl,YS_),(XE,YS_),lambda v:zA,top)
    for a,b in((YN_,38.48),(36.24,YS_)): sheet((16.63,a),(16.63,b),lambda v:g0+3*r,1.8+(g0+.7)+.02,False)
    sheet((16.63,YN_),(16.63,YS_),lambda v:g0+2.5+.35,top,False)
    # ---------- capping, ledges
    cap=[(0,-.17),(.012,-.165),(.012,-.12),(.022,-.112),(.030,-.075),(.044,-.066),(.050,-.03),(.050,-.006),(.044,0),(-.06,0)]
    pathL=[(XW,YE),(XW,YN_),(16.63,YN_)];tr.run(pathL,cap,L,WH);tr.run([(16.63,YN_),(16.63,YS_),(XE,YS_),(XE,YE)],cap,L,WH)
    def flat(x0,y0,x1,y1,z,m=WH):
        kx,ky=max(1,math.ceil((x1-x0)/.8)),max(1,math.ceil((y1-y0)/.8))
        for i in range(kx):
            for j in range(ky): tr._f([V((x0+(x1-x0)*(i+a)/kx,y0+(y1-y0)*(j+b)/ky,z)) for a,b in((0,0),(1,0),(1,1),(0,1))],m)
    flat(BACK,26.3,XW-.05,YN_,L+.004);flat(XE+.05,26.68,14.56,PS,L+.004);flat(XW-.05,YN_+.05,16.60,39.05,L+.004);flat(14.60,35.64,16.6,YS_-.05,L+.004)
    # ---------- arcades: archivolt with keystone, pilasters with caps and plinths, tall pilasters to the frieze
    def arch(c,n_,ra,face,tall=(),key=True,base=L,depth=None):   # c along the wall, n_ into the stair, face = wall plane point function
        S_=Z.cross(n_);P=lambda s,z,d:face(0)+S_*s+Z*z+n_*d;rg=RING;q=30;zs=S
        pr=[(ra-.004,-(depth or .2)),(ra-.004,.018),(ra+.055,.018),(ra+.062,.028),(ra+.135,.030),(ra+.142,.046),(ra+rg-.03,.052),(ra+rg-.012,.068),(ra+rg,.066),(ra+rg,-.002)]
        tr.loft([[P(e*math.cos(t),zs+e*math.sin(t),d) for e,d in pr] for t in[math.pi*(1-i/q) for i in range(q+1)]],WH)
        if key:
            w0,w1=.055,.085;z0,z1=zs+ra-.05,zs+ra+rg+.02;f=[P(-w0,z0,.10),P(w0,z0,.10),P(w1,z1,.125),P(-w1,z1,.125)];bk=[P(-w0,z0,-.1),P(w0,z0,-.1),P(w1,z1,-.0),P(-w1,z1,-.0)];tr._f(f,WH)
            for i in range(4): j=(i+1)%4;tr._f([bk[i],bk[j],f[j],f[i]],WH)
        pl=lambda s,d:tuple(P(s,0,d).xy)
        for e in(-1,1):                                          # respond pilaster under each springing
            a,b=sorted((e*(ra-.004),e*(ra+.215)));U=lambda d,x=0:[pl(a-x,-.15),pl(a-x,d),pl(b+x,d),pl(b+x,-.15)]
            tr.run(U(.030),[(0,.20),(0,zs-base-.20)],base,OC);tr.run(U(.030),[(.028,0),(.028,.13),(.018,.15),(.012,.17),(.0,.20)],base,WH)
            tr.run(U(.030),[(0,-.24),(.012,-.232),(.012,-.215),(0,-.208),(0,-.13),(.014,-.122),(.034,-.075),(.050,-.055),(.050,-.004),(.046,0),(-.12,0)],zs,WH)
        for s,hw in tall:                                        # tall pilaster between the bays
            U=[pl(s-hw,-.03),pl(s-hw,.062),pl(s+hw,.062),pl(s+hw,-.03)];zt=F+FRZ;tr.run(U,[(0,.22),(0,zt-base-.24)],base,OC);tr.run(U,[(.034,0),(.034,.15),(.02,.17),(.014,.19),(0,.22)],base,WH);tr.run(U,[(0,-.24),(.010,-.232),(.010,-.215),(0,-.208),(0,-.12),(.014,-.11),(.036,-.06),(.050,-.04),(.050,0),(-.1,0)],zt,WH)
    mid=lambda A:[(a+b)/2 for a,b in zip(A,A[1:])]
    for i,c in enumerate(WINY): arch(c,X,RA,lambda _,c=c:V((PW,c,0)),depth=PW-BACK)
    for c in SIDE: arch(c,-X,RA,lambda _,c=c:V((PE,c,0)),depth=.64);arch(c,X,RA,lambda _,c=c:V((14.524,c,0)),depth=.02,base=F)
    for c in WINX: arch(c,-Y,RN,lambda _,c=c:V((c,PN,0)),depth=.17)
    arch(15.59,Y,RC-.0,lambda _:V((15.59,PS,0)),depth=.66);arch(13.0,Y,.80,lambda _:V((13.0,P0,0)),depth=.31,base=F)
    arch(15.59,-Y,RC,lambda _:V((15.59,35.66,0)),depth=.02,base=F);arch(13.0,-Y,.80,lambda _:V((13.0,25.90,0)),depth=.02,base=F)      # the same two arches from the corridors: a bare stepped edge showed
    def tall(x,y,n_,base=L,hw=.215):
        S_=Z.cross(n_);P=lambda s,d:tuple((V((x,y,0))+S_*s+n_*d).xy);U=[P(-hw,-.03),P(-hw,.062),P(hw,.062),P(hw,-.03)];zt=F+FRZ
        tr.run(U,[(0,.22),(0,(zt-base-.24)/2),(0,zt-base-.24)],base,OC);tr.run(U,[(.034,0),(.034,.15),(.02,.17),(.014,.19),(0,.22)],base,WH);tr.run(U,[(0,-.24),(.010,-.232),(.010,-.215),(0,-.208),(0,-.12),(.014,-.11),(.036,-.06),(.050,-.04),(.050,0),(-.1,0)],zt,WH)
    for y in mid(SIDE): q=(SIDE[1]-SIDE[0])/2-RA-.215;tr.run([(14.524,y+q-.004),(14.524,y+q*.5),(14.524,y),(14.524,y-q*.5),(14.524,y-q+.004)],[(.020,0),(.020,.155),(.028,.160),(.024,.180),(.010,.205),(0,.21)],F,WH)
    for y in mid(WINY): tall(PW,y,X)
    for y in mid(SIDE): tall(PE,y,-X)
    tall(PE,35.94,-X);tall(PE,26.45,-X);tall(PW,26.45,X);tall(14.28,PN,-Y)
    # ---------- entablature and compartmented ceiling, L-shaped, one space [ns]
    ptsC=[(PW,P0),(PW,PN),(PX,PN),(PX,PS),(PE,PS),(PE,P0)];h=ct-F-FRZ;A=[(0,0),(.018,0),(.018,.11),(.034,.118),(.034,.135),(.014,.14),(.014,h-.235),(.034,h-.225),(.034,h-.185),(.060,h-.18),(.095,h-.135),(.150,h-.13),(.150,h-.095),(.185,h-.06),(.185,h-.045),(0,h-.04)]
    tr.run(ptsC,A,F+FRZ,[WH]*7+['sh_dent']+[WH]*7,closed=True)
    for i in range(6):
        a,b_=V((*ptsC[i],0)),V((*ptsC[(i+1)%6],0));d=(b_-a);Lw=d.length;d/=Lw;q=d.cross(Z);k=max(2,round(Lw/.62));z=F+FRZ
        for j in range(k):
            p=a+d*(Lw*(j+.5)/k)
            for s in(-.075,-.02,.035): tr.box(p+d*s+q*.012+Z*(z+.14),d*.04,q*.022,Z*(h-.375),WH)
            tr.box(p-d*.085+q*.016+Z*(z+.095),d*.17,q*.022,Z*.020,WH)
    zc=ct-.04;y_=[P0+.02]+mid(WINY)+[PN]
    pan=lambda x0,y0,x1,y1,m:cl.pan(lambda a,b,c:V((x0+x1-a,b,zc-c)),x0,y0,x1,y1,[(x0+m[0],x1-m[1])],[(y0+m[2],y1-m[3])],'sh_cove',.036,.07)
    for i in range(4): pan(PW,y_[i],PE,y_[i+1],(.30,.30,.32 if i==0 else .20,.34 if i==3 else .20))
    pan(PE,PS,PX,PN,(.24,.34,.32,.34))
    # ---------- vase balusters [web_int_eastwing_stair2.jpg]
    vb=[(.055,0),(.055,.05),(.036,.055),(.036,.075),(.052,.10),(.066,.16),(.060,.23),(.036,.33),(.028,.40),(.034,.42),(.034,.435),(.030,.445),(.055,.46),(.055,.51)]
    ob=nb(2,'StairBalustrade_nocollide',E)
    def rail(p,q):
        p,q=V((*p,0)),V((*q,0));d=(q-p);Lw=d.length;d/=Lw;sd=d.cross(Z);z=L+.10;k=round(Lw/.205)
        ob.box(p-sd*.085+Z*L,d*Lw,sd*.17,Z*.10,WH);bc.box(p-sd*.02+Z*L,d*Lw,sd*.04,Z*.85,WH)
        for i in range(k):
            c=p+d*(Lw*(i+.5)/k)+Z*z;m=12;ob.loft([[c+V((e*math.cos(2*math.pi*j/m),e*math.sin(2*math.pi*j/m),zz)) for e,zz in vb] for j in range(m+1)],WH)
        for s in(1,-1): a,b=(p,q) if s>0 else (q,p);ob.run([a.xy,b.xy],[(0,.51),(.075,.51),(.075,.545),(.095,.56),(.095,.60),(.080,.615),(0,.62)],z,WH)
    for c in SIDE: rail((14.18,c-RA),(14.18,c+RA))
    rail((15.59-RC,36.0),(15.59+RC,36.0))
    # ---------- arched sashes: three lights wide, inner half round with radiating bars [aw]
    def window(c,n_,plane,r0,ri,back,spr):                       # n_ = into the room
        S_=Z.cross(n_);P=lambda s,z,d:V(plane)+S_*s+Z*z+n_*d;zs=spr;z0=F+WIN['sill'];q=20;arc=[math.pi*(1-i/q) for i in range(q+1)]
        def hoop(pr,m=WH): wf.loft([[P(-e,z0,d) for e,d in pr]]+[[P(e*math.cos(t),zs+e*math.sin(t),d) for e,d in pr] for t in arc]+[[P(e,z0,d) for e,d in pr]],m)
        hoop([(r0-.065,-.03),(r0-.065,.05),(r0+.002,.05)]);hoop([(r0+.004,-.03),(r0-.065,-.03)]);hoop([(ri-.004,back+.004),(ri+.075,back+.004)],OC)          # the last band covers the stepped edge of the wall
        wf.loft([[P(-e,z0,d) for e,d in((r0-.004,.04),(ri,back))]]+[[P(e*math.cos(t),zs+e*math.sin(t),d) for e,d in((r0-.004,.04),(ri,back))] for t in arc]+[[P(e,z0,d) for e,d in((r0-.004,.04),(ri,back))]],WH)     # splayed white reveal
        for f_ in([P(-r0,z0+.006,-.08),P(r0,z0+.006,-.08),P(ri,z0+.006,back),P(-ri,z0+.006,back)],): wf._f(f_[::-1],WH)
        wf.box(P(-r0-.10,z0-.13,-.17),S_*(2*r0+.2),n_*.14,Z*.13,'limestone')
        R=r0-.065;bar=lambda s0,z_0,s1,z_1,w_=.022,d0=-.012,d1=.03:(lambda a,b_:(lambda d:wf.box(a-d.cross(n_).normalized()*w_/2+n_*d0,d,d.cross(n_).normalized()*w_,n_*(d1-d0),WH))(b_-a))(P(s0,z_0,0),P(s1,z_1,0))
        bar(-R,z0+.04,R,z0+.04,.08);zm=z0+(zs-z0)*.505;bar(-R,zm,R,zm,.045,-.02,.045)
        for t in(.25,.75): zz=z0+(zs-z0)*t;bar(-R,zz,R,zz)
        bar(-R,zs,R,zs);s=R/3
        for e in(-1,1): bar(e*s,z0,e*s,zs)
        hr=[(s-.011,-.012),(s-.011,.03),(s+.011,.03),(s+.011,-.012)];wf.loft([[P(e*math.cos(t),zs+e*math.sin(t),d) for e,d in hr] for t in arc],WH)
        for a in(45,90,135): a=math.radians(a);bar(s*math.cos(a),zs+s*math.sin(a),R*math.cos(a),zs+R*math.sin(a))
        bar(0,zs,0,zs+s,.018);wg._f([P(-R,z0,0),P(R,z0,0)]+[P(R*math.cos(t),zs+R*math.sin(t),0) for t in arc[::-1]],'glass')
    for y in WINY: window(y,X,(WIN['x'],y,0),WIN['r'],WIN['ri'],BACK-WIN['x']+.002,S)
    for x in WINX: window(x,-Y,(x,WIN['y'],0),.47,.555,WIN['y']-39.03+.002,S+.06)
    # ---------- reeded wall rail on the east side [ns_wide]
    pr=[(.030*math.cos(2*math.pi*i/16)*(1 if i%2 else .88),.032*math.sin(2*math.pi*i/16)*(1 if i%2 else .88)-.03) for i in range(16)];xr=XE-.075;H=.90
    P=[(xr,YF2+.25,zA+H+r*.6),(xr,YF2-.1,nz2(YF2-.1)+H)]+[(xr,y,nz2(y)+H) for y in(35.0,34.0,33.2)]+[(xr,y2+.1,nz2(y2+.1)+H),(xr,y2-.3,zB+H+r*.8),(xr,YF3+.25,zB+H+r*.8),(xr,YF3-.1,nz3(YF3-.1)+H)]+[(xr,y,nz3(y)+H) for y in(28.6,27.6,26.8)]+[(xr,y3+.05,F+H),(xr,26.16,F+H)]
    wr=nb(2,'StairHandrail_nocollide',E);handrail(wr,P,V,Z,pr,'sh_mahog')
    for i in range(1,len(P)-1,2): p=V(P[i]);wr.box(p+V((-.008,-.012,-.12)),V((.083,0,0)),V((0,.024,0)),V((0,0,.016)),'sh_black');wr.box(p+V((-.010,-.010,-.12)),V((.02,0,0)),V((0,.02,0)),V((0,0,.07)),'sh_black')
