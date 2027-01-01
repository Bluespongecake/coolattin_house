import json,csv,numpy as np,cv2;from shapely.geometry import Polygon,Point,LineString;from shapely.ops import unary_union
S=(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/');M=json.load(open(S+'work/model.json'))
I=json.load(open(S+'out/land.json'))['inner'];x0,y0=I['x0'],I['y0'];w=I['n'][0]-1;K=2048/w
im=np.zeros((2048,2048),np.uint8);P=lambda r:np.int32([[(x-x0)*K*16,(y0+w-y)*K*16] for x,y in r])
F={}
for k,v in M['foot'].items():
    for p in v:
        F.setdefault(int(k[-1]),[]).append(Polygon(p['ext'],p['holes']).buffer(0))
        if k[-1]=='1': cv2.fillPoly(im,[P(p['ext'])]+[P(h) for h in p['holes']],255,shift=4)
cv2.imwrite(S+'viewer/assets/foot.png',cv2.erode(im,np.ones((3,3))))
F={k:unary_union(v).buffer(.02) for k,v in F.items()};R=[]
WR={};RP=[(r,Polygon(r['poly'],r['holes']).buffer(0)) for r in M['rooms']]   # window -> room behind it: march inward through the reveal
for q in M['windows']:
    if not q['ext'] or q.get('dummy'): continue
    c=(np.array(q['a'])+q['b'])/2;o=np.array(q['out'])/np.hypot(*q['out'])
    for d in np.arange(.1,2.2,.05):
        h=[r['code'] for r,p in RP if r['floor']==q['floor'] and p.contains(Point(c-o*d))]
        if h: WR[q['name']]=h[0];break
miss=[q['name'] for q in M['windows'] if q['ext'] and not q.get('dummy') and q['name'] not in WR];print('windows matched',len(WR),'unmatched',miss)
for r in M['rooms']:
    p=Polygon(r['poly'],r['holes']).buffer(0);f=F[r['floor']];L=np.array(p.exterior.coords);ext=0
    for a,b in zip(L,L[1:]):
        l=np.hypot(*(b-a));n=max(1,int(l/.25));t=(b-a)/max(l,1e-9);nn=np.array([t[1],-t[0]])*(1 if p.exterior.is_ccw else -1)
        for i in range(n): c=a+(b-a)*(i+.5)/n+nn*1.25; ext+=0 if f.contains(Point(c)) else l/n
    wa=0;nw=0
    for q in M['windows']:
        if WR.get(q['name'])==r['code']: wa+=np.hypot(*(np.array(q['b'])-q['a']))*(q['z1']-q['z0']);nw+=1
    h=r['z1']-r['z0'];R.append(dict(code=r['code'],wing=r['wing'],floor=r['floor'],area=r['area'],height=round(h,2),volume=round(r['area']*h,1),perimeter=round(p.exterior.length,1),ext_wall_len=round(ext,1),ext_wall_area=round(max(0,ext*h-wa),1),windows=nw,window_area=round(wa,1),printed=r['printed'],poly=r['poly'],z0=r['z0'],z1=r['z1'],c=[round(v,2) for v in r['c']]))
json.dump(dict(added=[dict(floor=d['floor'],a=d['a'],b=d['b'],out=d['out'],note=d['added']) for d in M['doors'] if d.get('added')],rooms=R,cams=json.load(open(S+'work/cams.json'))),open(S+'viewer/assets/rooms.json','w'),separators=(',',':'))
with open(S+'out/room_schedule.csv','w',newline='') as f:
    k=['code','wing','floor','area','height','volume','perimeter','ext_wall_len','ext_wall_area','windows','window_area','printed'];c=csv.writer(f);c.writerow(['Room code','Wing','Floor','Area m2','Ceiling height m (est.)','Volume m3','Perimeter m','External wall m','External wall net area m2','Windows','Window area m2','Dimension printed on plan (oversized - see README)']);[c.writerow([r[q] for q in k]) for r in sorted(R,key=lambda r:(r['wing'],r['floor'],r['code']))]
print(len(R),'rooms',round(sum(r['area'] for r in R)),'m2')
