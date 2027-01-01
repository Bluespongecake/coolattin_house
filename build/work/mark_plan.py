"""Doors the owner says exist but the floor plans leave out (model.json doors with "added"), drawn in magenta on a copy of the plan. The originals stay as drawn: extract.py reads them.
Run: venv/bin/python work/mark_plan.py"""
import json,os,pymupdf
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PL=os.path.join(os.path.dirname(B),'floorplans');MAG=(.84,0,.55)
D=[d for d in json.load(open(B+'/work/model.json'))['doors'] if d.get('added') and d['floor']==1]      # ponytail: floor 1 only, where f1 in geom.py is exact away from the Main House; floors 2 and 3 need f2, f3
pt=lambda x,y:pymupdf.Point(275.5-x*8.965,y*8.965+106.9)
doc=pymupdf.open(PL+'/Coollattin Floor 1.pdf');pg=doc[0]
for d in D:
    (x,y0),(_,y1)=d['a'],d['b'];xi=x-.75;u=abs(y1-y0)      # the whole wall is .75 thick, the frame stands in its outer part
    pg.draw_rect(pymupdf.Rect(pt(x+.06,y0),pt(xi-.06,y1)).normalize(),color=MAG,fill=(1,1,1),width=.9)
    h,t=pt(xi,y0),pt(xi-u,y0);pg.draw_line(h,t,color=MAG,width=.9);pg.draw_sector(h,pt(xi,y1),90 if (pt(xi,y1)-h).y>0 else -90,color=MAG,width=.5,fullSector=False)
    a,b=pt(x+.3,(y0+y1)/2),pt(x+2.2,(y0+y1)/2+1.4);pg.draw_line(a,b,color=MAG,width=.7)
    for i,s in enumerate(('ADDED DOOR, not on the original plan','Inner yard to Middle Yard by MY-L1003','Owner, 1 January 2027')): pg.insert_text((b.x-92,b.y+7+i*7),s,fontsize=6,color=MAG)
out=PL+'/Coollattin Floor 1 - added doors.pdf';doc.save(out,garbage=3,deflate=True);print(len(D),'door(s) ->',out)
q=pt(*D[0]['a']);pg.get_pixmap(clip=pymupdf.Rect(q.x-140,q.y-60,q.x+70,q.y+60),matrix=pymupdf.Matrix(5,5)).save('/tmp/plan_marked.png')
