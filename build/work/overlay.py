"""overlay.py floor x0 y0 x1 y1 out.jpg : original PDF linework (grey) + parsed openings/rooms, for checking the plan reading by eye"""
import sys,json;from geom import *
from PIL import Image,ImageDraw,ImageFont
i=int(sys.argv[1]);x0,y0,x1,y1=map(float,sys.argv[2:6]);k=1500/max(x1-x0,y1-y0);w,L,T=load(i);P=json.load(open(f'{HERE}/plan{i}.json'))
im=Image.new('RGB',(int((x1-x0)*k),int((y1-y0)*k)),'white');d=ImageDraw.Draw(im);f=lambda p:[((x-x0)*k,(y1-y)*k) for x,y in p];ft=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',15)
for r in P['rooms']: d.polygon(f(r['poly']),fill=(238,243,252) if r['code'] else (255,236,215))
for g in P['walls']:
    d.polygon(f(g['ext']),fill=(150,150,150))
    for h in g['holes']:
        if not any(Polygon(h).buffer(.1).contains(Point_) for Point_ in []): d.polygon(f(h),fill='white')
for r in P['rooms']: d.polygon(f(r['poly']),fill=(238,243,252) if r['code'] else (255,236,215))
for wd,p in L: d.line(f(p),fill=(120,120,120),width=1)
C=dict(window='red',extdoor='orange',door='blue',cased='green',intwindow='magenta',fire='brown',gap='cyan')
for o in P['ops']:
    d.polygon(f(o['quad']),outline=C[o['kind']],width=4);c=f([o['c']])[0]
    if x0<o['c'][0]<x1 and y0<o['c'][1]<y1: d.text((c[0]+4,c[1]+4),f"{o['c'][0]:.1f},{o['c'][1]:.1f} a{o['arc']}",fill=C[o['kind']],font=ft)
for t in T:
    if x0<t[0]<x1 and y0<t[1]<y1: d.text((f([t[:2]])[0][0]-20,f([t[:2]])[0][1]),t[2],fill='black',font=ft)
im.save(sys.argv[6],quality=90)
