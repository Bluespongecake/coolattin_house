"""sides.py: viewer shot (left) against the photograph (right) -> SURVEY/img/detail_joinery_<name>.jpg"""
import os
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__));S="/Users/maxmccormack/Library/Mobile Documents/com~apple~CloudDocs/Projects/2023 B House/L&H/model/source/survey/img/"
T={'library':[('libN','L2_library_N_bookcases_W_half'),('libW','L2_library_W_wall'),('libE','L2_library_E_from_west_end')],
 'drawing':[('drawW','L2_drawing_looking_W_column_screen'),('drawE','L2_drawing_E_wall_door_to_library')],
 'dining':[('dinN','L2_dining_N_wall'),('dinW','L2_dining_W_wall')],
 'study_dressing':[('studyS','L2_study_S_chimneypiece'),('dressN','L2_dressing_N')],
 'billiards':[('bilS','L2_billiards_S_wall'),('bilN','L2_billiards_N_wall')],
 'bedrooms':[('r14E','L3014_E'),('r10N','L3010_N'),('bow3','L3015_W_window'),('r15E','L3015_E'),('r9','L3009_N'),('r7','L3007_N')],
 'kitchen_westfront':[('kit','web_int_kitchen_range_2026'),('west','../tex/ext_west_elevation')]}
A=os.listdir(S)
for n,rows in T.items():
    R=[]
    for v,p in rows:
        f=next((S+p+e for e in('.jpg','.png') if os.path.exists(S+p+e)),None) or next((S+a for a in sorted(A) if a.startswith(p.split('_')[0]+'_') and p[0]=='L'),None)
        if not f: print('no photo',p);continue
        a,b=Image.open(H+f'/../ren/v_{v}.jpg').convert('RGB'),Image.open(f).convert('RGB');a,b=(i.resize((round(i.width*520/i.height),520)) for i in(a,b))
        if b.width>1500: b=b.crop((0,0,1500,520))
        R.append((a,b,os.path.basename(f)))
    W=max(a.width+b.width+8 for a,b,_ in R);im=Image.new('RGB',(W,len(R)*546),'white');d=ImageDraw.Draw(im)
    for k,(a,b,f) in enumerate(R): im.paste(a,(0,k*546+22));im.paste(b,(a.width+8,k*546+22));d.text((4,k*546+6),'MODEL (viewer)',fill='black');d.text((a.width+12,k*546+6),'PHOTO '+f,fill='black')
    im.save(S+f'detail_joinery_{n}.jpg',quality=85);print(n,im.size)
