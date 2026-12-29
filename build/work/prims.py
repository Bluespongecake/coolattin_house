"""prims.py [glb]: draw calls (primitives) by object kind and by material family"""
import json,struct,sys,collections,re,os
p=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.abspath(__file__))+'/../out/house_raw.glb'
f=open(p,'rb');f.read(12);n,_=struct.unpack('<II',f.read(8));G=json.loads(f.read(n));K=collections.Counter();F=collections.Counter()
for o in G['nodes']:
    if 'mesh' not in o: continue
    for q in G['meshes'][o['mesh']]['primitives']:
        k='Door' if o['name'].startswith('Door') else re.sub(r'^(MainHouse|EastWing|WestWing|MiddleYard|OuterYard)_(L\d|Roof|Portico)_','',o['name']);m=G['materials'][q['material']]['name'] if 'material' in q else '-';K[k]+=1;F[(k,m.split('_')[0] if m[:2] in('jp','jw','jc','jb','je') else m)]+=1
print('primitives',sum(K.values()),K.most_common(14));print(F.most_common(24))
