"""Main House L1/L3 room faces against SURVEY/wall_faces_B.json: lists those still more than 0.1 m out"""
import json,os,sys
from shapely.geometry import Polygon
H=os.path.dirname(os.path.abspath(__file__));m=json.load(open(H+'/model.json'));d=json.load(open(sys.argv[1]))['rooms'];n=b=0
for lv in('MainHouse L3','MainHouse L1'):
    for c,f in d[lv].items():
        r=[x for x in m['rooms'] if x['code']==c]
        if not r: continue
        g=Polygon(r[0]['poly']).buffer(-.25,join_style=2).buffer(.25,join_style=2);x0,y0,x1,y1=g.bounds
        for k,v in(('W',x0),('E',x1),('S',y0),('N',y1)):
            if f[k]: n+=1;e=v-f[k][0]; b+=abs(e)>.1; abs(e)>.1 and print(lv,c,k,'model %.2f scan %.2f (was %.2f)'%(v,f[k][0],f[k][1]))
print(n-b,'of',n,'faces within 0.1 m')
