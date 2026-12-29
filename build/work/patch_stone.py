"""Adds the 'stone' hooks to build.py, bake.py and model.py. Each rule must match exactly once, so a changed core fails loudly. Usage: python patch_stone.py"""
import os
H=os.path.dirname(os.path.abspath(__file__))+'/'
def do(f,R):
    s=open(H+f).read()
    if '#STONE' in s: print(f,'already patched');return
    for a,b in R: assert s.count(a)==1,(f,s.count(a),a[:70]);s=s.replace(a,b)
    open(H+f,'w').write(s+'\n#STONE\n');print(f,'patched',len(R))
do('build.py',[
 ("skip=lambda k,i:any(m.skip(k,i) for m in DM)","import detail_stone;MT.update(detail_stone.MT);skip=lambda k,i:any(m.skip(k,i) for m in DM)"),
 ("            ex={'OuterYard':'rubble','MainHouse':'cement' if (c[0]<.6 or c[1]>22.9) else 'render'}.get(w,'ashlar')\n","            ex=detail_stone.extmat(w,f,c,n)\n"),
 ("for r in M['roofs']:\n","for r in [r for r in M['roofs'] if not skip('roof',r)]:\n"),
 ("for c in M['chimneys']:\n","for c in [c for c in M['chimneys'] if not skip('chimney',c)]:\n"),
 ("for f in M['foot']['MainHouse3']:\n    r=f['ext'];ar","for f in [] if skip('dentils',{}) else M['foot']['MainHouse3']:\n    r=f['ext'];ar"),
 ("for x,ys in ((-.09,(19.9,16.2,7.9,4.35)),(23.9,(15.9,7.6))):","for x,ys in () if skip('downpipes',{}) else ((-.09,(19.9,16.2,7.9,4.35)),(23.9,(15.9,7.6))):"),
 ("    if w['ext']:\n        tb=bld(w['wing'],w['floor'],'Trim')","    if w['ext'] and not skip('surround',w):\n        tb=bld(w['wing'],w['floor'],'Trim')")])
do('bake.py',[("o['amb']=float(jc[d,1].mean()) if d.any() else .1","o['amb']=float(np.percentile(jc[d,1],90) if o.name.endswith('|ext') else jc[d,1].mean()) if d.any() else .1"),   # outside doors: the dark inner half of the frame must not dim the face seen from outdoors
 ("off=0;jp=[];jc=[]\n","off=0;jp=[];jc=[]\nimport sys;sys.path.insert(0,S+'work');import detail_stone;detail_stone.lift(v,T);v[:,:3]*=detail_stone.stain(CO,NR)        # broad weathering of the real walls, from the owner's photographs\n")])
do('model.py',[
 ("    r={'MainHouse':REG['MainHouse']}\n","    r={'MainHouse':REG['MainHouse'].difference(box(-9.62,22.7,-.02,23.64))}      # West Wing garden front: this strip and its top corner window are the wing's, not the house's (4K 001, SW View)\n"),
 ("box(-9.62,22.9,0,48)","box(-9.62,22.7,0,48)"),
 ("json.dump(dict(elements=EL,","DOORS.append(dict(wing='EastWing',floor=1,name='EastWing-L1-north-door',a=[20.86,42.65],b=[19.24,42.65],ai=[20.86,42.25],bi=[19.24,42.25],out=[0.,1.],z0=-.93,z1=1.70,ext=True,dbl=True,arcs=2,wide=False,fan=False))      # north doorway: leaves and frame by joinery, doorcase and overlight by detail_stone\njson.dump(dict(elements=EL,"),
 ("add('SiteWalls',1,'Coping',br,3.05,3.28,'limestone');flight('SiteWalls',1,","None and flight('SiteWalls',1,"),
 ("            if k=='gap': k='window'","            if k=='blind': add(w,i,'Walls',q,z0,zt);continue\n            if k=='gap': k='window'"),
 ("    'MiddleYard':{1:(0,3.3)","    'MiddleYard':{1:(-1.1,3.3)"),
 ("('MiddleYard',1):(.95,2.4),('MiddleYard',2):(.75,2.2)","('MiddleYard',1):(1.35,3.40),('MiddleYard',2):(.6,2.0)"),
 ("{'MiddleYard':2.7,","{'MiddleYard':3.47,"),
 ("fan=(w=='MainHouse' and i==2 and k=='extdoor')","fan=(w=='MainHouse' and i==2 and k=='extdoor')"),
 ("    else: z0,z1,m=-1.2,2.6,'rubble'\n","    elif 63<y<64 and -39<c.x<-17: continue                 # yard gate wall by detail_stone\n    else: z0,z1,m=-1.2,2.6,'rubble'\n"),
 ("FOOT={i:mk(i,PL[i]['foot']) for i in PL}","FOOT={i:mk(i,PL[i]['foot']) for i in PL}\n# exterior corrections from the photographs (detail_stone): stair-hall and West Wing north walls brought flush with the floors above; portico and north court are open air; stub at the yard junction removed\n_ns=unary_union([box(11.27,39.40,16.35,39.78),box(-9.53,40.6,-2.40,41.49)]);_op=unary_union([box(17,42.66,23.4,46),box(-9.53,41.49,-2.40,46.4),box(8.4,39.79,12.7,41.6),box(-9.50,42.92,-8.6,48.2)])\nfor _d in(FOOT,WALL): _d[1]=_d[1].union(_ns).difference(_op);_d[2]=_d[2].difference(box(-9.50,42.92,-8.6,48.2)).difference(box(-29,30.2,-26.7,30.992));_d[3]=_d[3].difference(box(-9.7,22.0,-.03,22.99))"),
 ("            if k=='window' and w=='EastWing' and i==1 and o['w']>1.9: add(w,i,'Walls',q,z0+2.7,zt);continue\n","            if k=='window' and w=='EastWing' and i==1 and o['w']>1.9: continue      # north doorway, built by detail_stone\n"),
 ("WIN={('MainHouse',1):(1.25,2.35),","WIN={('MainHouse',1):(.85,2.48),"),("('EastWing',1):(1.0,2.9),('EastWing',2):(.7,3.3),","('EastWing',1):(.57,3.35),('EastWing',2):(.78,3.54),"),
 ("('WestWing',2):(.9,3.1),('WestWing',3):(.65,2.55)","('WestWing',2):(.65,3.03),('WestWing',3):(.67,2.60)"),
 ("DOOR={","NEWOPS=[dict(kind='window',quad=[[a,39.78],[b,39.78],[b,38.66],[a,38.66]],w=b-a,u=[1.,0.],out=[0.,1.],c=[(a+b)/2,39.5],arc=0,z=(-.59,.88)) for a,b in ((12.64,13.58),(15.16,16.06))]   # East Wing stair hall, North Entrance photo\nWWOPS=[dict(kind='window',quad=[[a,41.49],[b,41.49],[b,40.34],[a,40.34]],w=b-a,u=[1.,0.],out=[0.,1.],c=[(a+b)/2,41.0],arc=0,z=(.05,1.92)) for a,b in ((-3.50,-2.47),(-7.2,-5.95))]      # West Wing barred windows to the north court\ndef _sh(i,x,y,dx,dy):      # copies of drawn openings, moved to where the photographs show one that the plan leaves out\n    q=[o for o in PL[i]['ops'] if o['kind'] in('window','extdoor') and abs(o['c'][0]-x)<.6 and abs(o['c'][1]-y)<.6];return [dict(o,quad=[[a+dx,b+dy] for a,b in o['quad']],c=[o['c'][0]+dx,o['c'][1]+dy]) for o in q]\nMYOPS=lambda i:_sh(1,-35.18,37.89,-2.36,0) if i==1 else _sh(2,-16.66,55.04,0,6.96)+_sh(2,-46.1,47.45,0,12.15)+_sh(2,-32.84,31.2,4.84,0)\nDOOR={"),
 ("        ops=[]\n        for o in PL[i]['ops']:","        ops=[]\n        for o in PL[i]['ops']+(MYOPS(i) if w=='MiddleYard' else NEWOPS if w=='EastWing' and i==1 else WWOPS if w=='WestWing' and i==1 else []):\n            if i==1 and ((17<o['c'][0]<23.4 and o['c'][1]>42.8) or (w=='WestWing' and -9.6<o['c'][0]<-2.3 and 40.3<o['c'][1]<46.4 and 'z' not in o)): continue\n            if w=='WestWing' and i==3 and o['c'][1]<22.95: continue      # drawn projecting frame; the splay behind it is the opening\n            if w=='MiddleYard' and i==1 and o['kind']=='extdoor' and o['c'][1]<32: continue          # garden door stands at lawn level: detail_stone\n            if w=='MiddleYard' and i==2 and o['kind']=='door' and abs(o['c'][0]+27.85)<.3 and o['c'][1]<32: continue      # a window, not a door (SW View)"),
 ("            ops.append(o)\n","            ops.append(dict(o,kind='blind') if w=='MiddleYard' and i==2 and 37<o['c'][1]<39 and min(abs(o['c'][0]+23.1),abs(o['c'][0]+32.8))<.5 else o)\n"),
 ("arch=w=='EastWing' and i==2 and (o['c'][0]<13.2 or","arch=w=='EastWing' and i==2 and ((o['c'][0]<13.2 and o['c'][1]>27) or"),
 ("s,h=1.0,2.8\n","s,h=.02,2.3\n                if arch: s,h=.33,3.09\n                if 'z' in o: s,h=o['z'][0]-z0,o['z'][1]-z0\n"),
 ("'MainHouse':3.55 if i==2","'MainHouse':3.27 if i==2"),
 ("add(w,'Roof','FlatRoof',p,z1-SL,z1,'lead','Flat roof');add(w,'Roof','Parapet',p.difference(p.buffer(-.35,join_style=2)).difference(up.buffer(.5)),z1,z1+.45,'ashlar')","_zr=3.28 if w=='WestWing' else z1;add(w,'Roof','FlatRoof',p,_zr-.08,_zr,'lead','Flat roof');add(w,'Roof','Parapet',p.difference(p.buffer(-.35,join_style=2)).difference(up.buffer(.5)),_zr,_zr+(.17 if w=='WestWing' else .45),'ashlar')"),
 ("z0,z1,m=0,3.2,'rubble'            # terrace","z0,z1,m=-1.2,1.5,'rubble'            # lawn level 1.6 (Survey C): terrace"),
 ("    elif y<1.2: z0,z1,m=1.5,4.0,'rubble'\n","    elif y<1.2: continue                                   # ashlar walls by detail_stone\n"),
 ("    elif c.x>-9.7 and y>36 : z0,z1,m=-2.2,2.6,'mossy'\n","    elif c.x>-9.7 and y>36 : continue                      # curved screen wall by detail_stone\n")])
# two faults of the joinery module that show outside (both present in CORE without this patch)
do('detail_joinery.py',[
 ("                t=c+n*.06;r=room_at(t.x,t.y,t.z)\n","                t=c+n*.06;r=room_at(t.x,t.y,t.z)\n                if old in XT:\n                    if r: XC.setdefault((r['code'],old),[]).append((c.x,c.y,c.z,n.x,n.y))\n                    continue                          # an outside face: stone's\n"),
 ("    print('finish: wall faces',cnt)\n","    print('finish: wall faces',cnt)\n    for k,v in XC.items(): print('XC',k,len(v),[round(q,2) for q in v[len(v)//2]])\n"),
 ("        if it['ext']:                                  # stone sill","        if it['ext'] and not G['skip']('surround',it): # stone sill"),
 ("        d=(r-p)/L;n=V((-d.y,d.x,0))\n","        if kind!='window' and it and it.get('ext') and abs((r-p).dot(o))<L*.5 and -(p-a).dot(o)<.1: continue      # outer edge of an outside door: a lining here hides the front door\n        d=(r-p)/L;n=V((-d.y,d.x,0))\n")])
_f=H+'detail_joinery.py';_s=open(_f).read()
if 'XC={}' not in _s: open(_f,'w').write(_s.replace('import json,math,os,subprocess\n','import json,math,os,subprocess\nfrom detail_stone import MT as XT\nXC={}\n',1))
do('joinery_prep.py',[
 ("free=box(x0-.6,y0-.6,x1+.6,y1+.6).difference(W);","free=box(x0-.6,y0-.6,x1+.6,y1+.6).difference(W).buffer(-.005,join_style=2).buffer(.005,join_style=2);")])   # 3 mm crack let WW-L3-u01 flow outside and paint the north wall
