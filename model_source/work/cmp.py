"""side-by-side: photograph | model from the solved camera"""
from PIL import Image,ImageDraw,ImageFont
S=(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/');import json,os
C=json.load(open(S+'work/cams.json'));os.makedirs(S+'out/comparisons',exist_ok=True);F=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',22)
for k in C:
    m=Image.open(S+f'ren/c_{k}.jpg');w,h=C[k]['res'];s=min(1400/w,860/h);W,H=round(w*s),round(h*s);l,t=(1400-W)//2,(860-H)//2;m=m.crop((l,t,l+W,t+H));p=Image.open(S+f'viewer/compare/{k}.jpg').resize((W,H))
    o=Image.new('RGB',(W*2+8,H+34),(18,20,17));o.paste(p,(0,34));o.paste(m,(W+8,34));d=ImageDraw.Draw(o);d.text((8,6),'Photograph',font=F,fill='white');d.text((W+16,6),f"Model, same camera (median error {C[k]['err']:.2f} m)",font=F,fill='white');o.save(S+f'out/comparisons/{k}.jpg',quality=90)
