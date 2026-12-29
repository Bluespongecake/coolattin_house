"""Applies the stairhall hooks to CORE's model.py, build.py, bake.py and detail_joinery.py in this folder. Safe to run twice."""
import os
H=os.path.dirname(os.path.abspath(__file__))
def edit(p,L):
    s=open(f'{H}/{p}').read()
    for a,b in L:
        if b in s: continue
        assert s.count(a)==1,(p,a,s.count(a));s=s.replace(a,b)
    open(f'{H}/{p}','w').write(s)
edit('model.py',[("def cells(g):","import detail_stairhall;detail_stairhall.patch_model(globals())   # stairhall: hall box, openings, records\ndef cells(g):")])
edit('build.py',[
 ("            P=[Vector(p) for p in pts];L=.8;nu=","            if (Q:=SH_.grid(pts)): return [s._f(q,m) for q in Q] and None      # stairhall: one light grid for all upright faces\n            P=[Vector(p) for p in pts];L=.8;nu="),
 ("skip=lambda k,i:any(m.skip(k,i) for m in DM)","skip=lambda k,i:any(m.skip(k,i) for m in DM);import detail_stairhall as SH_"),
 ("for s in M['stairs']:\n","for s in M['stairs']:\n    if SH_.skip('stair',s): continue\n"),
 ("k=32;hole=[Vector((DC[0]+(DR+.1)*math.cos(2*math.pi*q/k),DC[1]+(DR+.1)*math.sin(2*math.pi*q/k),P[0].z)) for q in range(k)]","hole=[Vector((*q,P[0].z)) for q in SH_.roof_hole(1 if i else 0)]"),
 ("for i in range(n):\n    a,c=2*math.pi*i/n","for i in range(0 if SH_.skip('dome',None) else n):\n    a,c=2*math.pi*i/n"),
 ("\nrail(X((494,837)),X((592,837)),","\nif not SH_.skip('rail',None): rail(X((494,837)),X((592,837)),")])
edit('bake.py',[("NR.append(nr);","kn=np.empty(L*3,np.float32);m.corner_normals.foreach_get('vector',kn);NR.append(kn.reshape(-1,3));"),   # weld on corner normals, so light is smooth on curved faces
 ("or 'Glass' in o.name)]","or 'Glass' in o.name or '_col' in o.name)]"),("if 'Glass' in o.name or o.name","if 'Glass' in o.name or '_col' in o.name or o.name")])
edit('detail_joinery.py',[("        if it and z['kind']=='window' and it.get('arch'): continue\n","        if it and (it.get('hall') or it.get('ew') or z['kind']=='window' and it.get('arch')) or z['kind']=='cased' and any(c['room'] in('MH-ST02','MH-ST03','EW-ST001') for c in z['con']) or z['kind']=='cased' and z['wing']!='WestWing' and z['floor']==2 and 12<z['c'][0]<16.7 and 25.8<z['c'][1]<39.1: continue      # hall, ew: module stairhall draws these\n"),
 ("        if d['wing'] in WINGS and i not in done:","        if d['wing'] in WINGS and i not in done and not d.get('hall'):")])
edit('joinery_prep.py',[("    if r['code'] in HALL or any(","    if r['code'] in HALL or r['code']=='MH-L2015' or any(")])      # that hearth is the hall's: it faces south (img/L2_hall_N_wall.jpg)
print('hooks in place')
