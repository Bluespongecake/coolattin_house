"""Textures for module joinery -> ../tex/j_*.jpg. Photo crops: owner's photographs (PROJ/images) and SURVEY/img. The rest is drawn in code."""
import cv2,numpy as np,os,sys
cv2.setNumThreads(1)
H=os.path.dirname(os.path.abspath(__file__));T=H+'/../tex/'
PROJ=os.path.expanduser('~/Library/Mobile Documents/com~apple~CloudDocs/Projects/2023 B House/L&H');IM=PROJ+'/images/';SV=PROJ+'/model/source/survey/'
rs=np.random.RandomState(7)
def noise(n,cells,oct=4,ax=(1,1)):      # tileable value noise 0..1
    o=np.zeros((n,n),np.float32);a=1;t=0
    for k in range(oct):
        cy,cx=max(1,int(cells*ax[1]*2**k)),max(1,int(cells*ax[0]*2**k));g=rs.rand(cy,cx).astype(np.float32);g=np.pad(g,2,mode='wrap')
        X,Y=np.meshgrid((np.arange(n)+.5)/n*cx-.5+2,(np.arange(n)+.5)/n*cy-.5+2);o+=a*cv2.remap(g,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_CUBIC);t+=a;a*=.5
    return np.clip(o/t,0,1)
def save(n,a,q=90): cv2.imwrite(f'{T}{n}.jpg',np.clip(a,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,q])
def normal(n,h,k):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;l=np.sqrt(dx*dx+dy*dy+1);save(n+'_nor_gl',np.dstack([1/l,dy/l,-dx/l])*127.5+127.5)
g3=lambda a,b,c:np.dstack([a,b,c])   # BGR
# paint on old lime plaster
n=1024;m=noise(n,3,5);s=noise(n,40,3);v=242+(m-.5)*26+(s-.5)*7;save('j_paint_diff',g3(v-2,v,v+1));normal('j_paint',m*2+s*.35,1.2)
# wide floorboards, 12 to 2.4 m, running along v
v=np.zeros((n,n),np.float32);h=np.ones((n,n),np.float32);e=np.cumsum([0]+list(rs.uniform(.17,.23,12)));e=(e/e[-1]*n).astype(int)
for i in range(12):
    a,b=e[i],e[i+1];gr=np.roll(noise(n,3,5,(14,1)),rs.randint(n),0)[:,:b-a];fine=np.roll(noise(n,8,3,(22,.5)),rs.randint(n),1)[:,:b-a];v[:,a:b]=205+rs.uniform(-20,14)+(gr-.5)*58+(fine-.5)*34
    for y in rs.randint(0,n,2): cv2.ellipse(v,(int(rs.randint(a+15,b-15)),int(y)),(5,9),0,0,360,130,-1)
    j=rs.randint(n);v[j:j+2,a:b]=95;h[j:j+2,a:b]=0;v[:,a:a+2]=75;h[:,a:a+2]=0;v[:,a+2:a+4]*=.9
v=cv2.GaussianBlur(v,(3,3),0);BV=v.copy();save('j_boards_diff',g3(v*.97,v*.99,v));normal('j_boards',cv2.GaussianBlur(h,(5,5),0)*2+v/255*.8,1.5)
# mahogany
a=noise(n,2,5,(10,.6));b=noise(n,12,3,(12,.4));v=.66+(a-.5)*.45+(b-.5)*.22;save('j_mahog_diff',g3(26*v,34*v,118*v)+4)
# cream marble with ochre and brown veins (Library chimneypiece, daylight capture)
a=noise(n,2,6);b=noise(n,3,6);vn=np.exp(-((a-b)*17)**2);c=noise(n,4,5);base=g3(150+c*46,190+c*30,214+c*20);ve=g3(70+0*c,112+0*c,158+0*c);w=(vn*(.35+.6*noise(n,5,3)))[...,None];save('j_marble_diff',base*(1-w)+ve*w)
# soot and firebrick
br=np.full((512,512),88,np.float32)
for r in range(8):
    for k in range(-1,5): x=int(k*128+(r%2)*64);cv2.rectangle(br,(x+4,r*64+4),(x+122,r*64+59),float(rs.uniform(38,74)),-1)
br*=.55+.6*noise(512,3,4);save('j_soot_diff',g3(br*.72,br*.8,br*1.0))
# embossed ceiling paper in the Library (interlaced vesicas, drawn from the mirror in Library_night.jpeg)
c=np.zeros((512,512),np.float32)
for i in range(-1,3):
    for j in range(-1,3):
        for ox,oy in((0,0),(.5,.5)): p=(int((i+ox)*256),int((j+oy)*256));cv2.ellipse(c,p,(128,64),0,0,360,1,4,cv2.LINE_AA);cv2.ellipse(c,p,(60,22),0,0,360,.7,3,cv2.LINE_AA);cv2.ellipse(c,p,(30,9),0,0,360,.6,-1,cv2.LINE_AA)
c=cv2.GaussianBlur(c,(3,3),0);v=246-c*30+(noise(512,3,4)-.5)*12;save('j_ceilpaper_diff',g3(v-3,v-1,v));normal('j_ceilpaper',c,2)
# ceiling rose, plan view: fluted patera with petals and rings
Y,X=np.mgrid[0:512,0:512].astype(np.float32);X=(X-255.5)/255.5;Y=(Y-255.5)/255.5;r=np.hypot(X,Y);t=np.arctan2(Y,X);z=np.zeros_like(r);ptl=np.abs(np.sin(t*16))
z+=np.where((r>.3)&(r<.8),ptl*.9*np.clip((.8-r)*9,0,1)*np.clip((r-.3)*7,0,1),0)+np.where(r<.27,.55+.45*np.abs(np.sin(t*6))*np.clip(r*6,0,1),0)
for q in(.29,.83,.97): z+=np.exp(-((r-q)*40)**2)
z+=np.where((r>.86)&(r<.95),.5*(np.sin(t*48)>0),0);v=np.where(r<1,150+z*85,236);save('j_rose_diff',g3(v-6,v-2,v));normal('j_rose',cv2.GaussianBlur(z,(5,5),0),3)
# ---- photo crops
def rect(p,q,W,Hh): return cv2.warpPerspective(p,cv2.getPerspectiveTransform(np.float32(q),np.float32([(0,0),(W,0),(W,Hh),(0,Hh)])),(W,Hh),flags=cv2.INTER_AREA)
def flat(a,sig,mean):                  # take out the lighting gradient, keep the relief
    g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32);b=cv2.GaussianBlur(g,(0,0),sig);return np.clip(g/np.maximum(b,8)*mean,0,255)
bx=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
im=cv2.imread(IM+'Interiors/dining_room_entrance_detail.jpeg');k=im.shape[1]/1200
g=flat(rect(im,[(421*k,431.5*k),(803*k,431.5*k),(803*k,467.5*k),(421*k,467.5*k)],1024,96),25,212);save('j_frieze_diff',g3(g*.97,g*.99,g))
im=cv2.imread(SV+'img/L2_drawing_chimneypiece_W.jpg');k=im.shape[1]/910
g=flat(rect(im,[(281*k,250*k),(607*k,250*k),(605*k,277*k),(283*k,277*k)],1024,88),25,212);g[:,512:]=g[:,:512][:,::-1] if g[:,:512].std()<=g[:,512:].std() else g[:,512:];g[:,:512]=g[:,512:][:,::-1];save('j_scroll_diff',g3(g*.97,g*.99,g))
L=cv2.imread(IM+'Library_night.jpeg');k=2.016
g=flat(rect(L,bx(1100+420*4/3,100+609*4/3,1100+829*4/3,100+655*4/3),1024,112)[:,::-1],20,208);save('j_libfrieze_diff',g3(g*.95,g*.98,g))
def wb(a,gain,gm): return 255*np.clip(a.astype(np.float32)/255*np.float32(gain),0,1)**gm
d=rect(L,bx(1268*k,454*k,1350*k,508*k),512,340);dg=cv2.cvtColor(np.clip(d,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32);dg=(dg-dg.mean())/max(dg.std(),1)*16;d=g3(140+dg,184+dg,200+dg);save('j_damask_diff',np.hstack([d,d[:,::-1]]))
at=[]
for x0,x1,ys in((1417,1745,(385,461,543,624,714,812,910)),(172,524,(374,449,524,618,726,828,926))):   # two bays, six shelves each, night photograph
    for a,b in zip(ys,ys[1:]): at.append(cv2.resize(wb(rect(L,bx(x0*k,(a+(3 if a<450 else 9))*k,x1*k,(b-9)*k),1024,170),(1.85,1.25,.95),.5),(1024,170)))
a=np.vstack([np.hstack([at[i],at[i+6]]) for i in range(6)])
# the night photograph is sharp but lamp-lit; its colours are set to the spread measured on the shelves of the daylight elevation
E_=cv2.imread(SV+'tex/L2_library_N_elevation_bookcases.jpg');k_=E_.shape[1]/1000;D=np.concatenate([E_[int(y0*k_):int(y1*k_),int(x0*k_):int(x1*k_)].reshape(-1,3) for x0,y0,x1,y1 in((18,143,124,320),(252,143,345,320),(640,143,752,320),(766,143,872,320))])[None]
lab_=lambda i:cv2.cvtColor(np.clip(i,0,255).astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32);q,p=lab_(D).reshape(-1,3),lab_(a);m0,s0=p.reshape(-1,3).mean(0),p.reshape(-1,3).std(0)
a=cv2.cvtColor(np.clip((p-m0)*np.clip(q.std(0)/s0,.6,2.2)+q.mean(0),0,255).astype(np.uint8),cv2.COLOR_LAB2BGR).astype(np.float32);print('books Lab day',q.mean(0).round(),q.std(0).round(),'night',m0.round(),s0.round());save('j_books_diff',255*(a/255)**.68,92)
# ---- Survey A samples. Boards: real grain laid into the twelve boards of j_boards, whose normal map they share; tile 2.4 m
import shutil
def boards(src,wm,lm,across,name):                 # wm: metres across the boards, lm: along them; across: boards run up the sample
    i=cv2.imread(SV+'tex/'+src).astype(np.float32);i=i if across else cv2.rotate(i,cv2.ROTATE_90_CLOCKWISE);px=n/2.4;i=cv2.resize(i,(int(wm*px),max(64,int(lm*px))),interpolation=cv2.INTER_CUBIC)
    mean=i.reshape(-1,3).mean(0);i=i-cv2.GaussianBlur(i,(0,0),60)+mean;r=max(1,round(n/(2*i.shape[0])));i=cv2.resize(i,(i.shape[1],round(n/(2*r))));i=np.concatenate([i,i[::-1]]*(r+1))[:n];o=np.zeros((n,n,3),np.float32)
    while i.shape[1]<int(np.diff(e).max())*2: i=np.concatenate([i,i[:,::-1]],1)
    for a_,b_ in zip(e,e[1:]): x=rs.randint(0,i.shape[1]-(b_-a_)+1);o[:,a_:b_]=np.roll(i[:,x:x+b_-a_],rs.randint(n),0)*rs.uniform(.9,1.1)
    save(name+'_diff',255*np.clip(o*(np.clip(v,40,255)/205)[...,None]**.6/255,0,1)**.68);shutil.copy(T+'j_boards_nor_gl.jpg',T+name+'_nor_gl.jpg')
v=BV
boards('L2_floor_library_pine_boards_tile.jpg',.68,.55,True,'j_bd_library');boards('L2_floor_dining_red_boards_tile.jpg',.55,1.15,True,'j_bd_dining');boards('L2_floor_drawing_dark_boards_tile.jpg',.5,2.3,False,'j_bd_drawing');boards('L2_floor_billiards_orange_boards_tile.jpg',.95,1.05,False,'j_bd_billiards')
# bare plaster of the corridor, 1.8 m tile: patches of the .45 x 1.23 m sample, feathered together; the nail hole is painted out and the patches turned, or the wall reads as knotty pine
i=cv2.imread(SV+'tex/L2_wall_corridor_bare_plaster_tile.jpg').astype(np.float32);i=cv2.resize(i,(256,700));h_=np.zeros(i.shape[:2],np.uint8);cv2.ellipse(h_,(69,196),(14,32),0,0,360,255,-1);i=cv2.inpaint(i.astype(np.uint8),h_,9,cv2.INPAINT_TELEA).astype(np.float32);i=i-cv2.GaussianBlur(i,(0,0),70)+i.reshape(-1,3).mean(0);A_=np.zeros((n,n,3),np.float32);W_=np.full((n,n,1),1e-3,np.float32);P=224;f=np.minimum(np.arange(P)+1,np.arange(P)[::-1]+1)/(P/2);f=(np.outer(f,f)**1.5)[...,None].astype(np.float32)
for y in range(0,n,96):
    for x in range(0,n,96): a_,b_=rs.randint(0,700-P),rs.randint(0,256-P);p=np.rot90(i[a_:a_+P,b_:b_+P][:,::rs.choice([1,-1])],rs.randint(4));Y=(np.arange(P)+y)%n;X=(np.arange(P)+x)%n;A_[np.ix_(Y,X)]+=p*f;W_[np.ix_(Y,X)]+=f
save('j_bareplaster_diff',255*np.clip(A_/W_/255,0,1)**.68)
# limewashed rubble of the Beer Cellar (L1010_beer_cellar_E.jpg): the rubble's own relief under limewash, worn through at the dark joints
if os.path.exists(T+'st_rubble_diff.jpg'):      # one of the stone tiles, which are made apart: without it the cellar walls stay plain
    i=cv2.resize(cv2.imread(T+'st_rubble_diff.jpg'),(1024,1024)).astype(np.float32).mean(2);i=i/(cv2.GaussianBlur(i,(0,0),90)+1);i=np.clip((i-np.percentile(i,3))/(np.percentile(i,45)-np.percentile(i,3)),0,1)[...,None];save('j_limerubble_diff',np.float32([72,84,92])*(1-i)+np.float32([178,196,204])*i)
# cornice friezes off the scans, light taken out
for s_,o_,m_ in(('L2_cornice_library','j_libfrieze',208),('L2_cornice_drawing_W_bay','j_drawfrieze',208)): i=cv2.imread(SV+'tex/'+s_+'.jpg');h_=i.shape[0];i=i[int(h_*.05):int(h_*.8)];g=cv2.resize(flat(i,14,m_),(1024,112),interpolation=cv2.INTER_CUBIC);save(o_+'_diff',g3(g*.95,g*.98,g))
print('ok')

# Dressing Room: narrow-striped paper with a floral border under the cornice (border flattened from L2_dressing_N.jpg)
D=cv2.imread(SV+'img/L2_dressing_N.jpg').astype(np.float32);W_,H_=1457,812
b=cv2.warpPerspective(D,cv2.getPerspectiveTransform(np.float32([[600,117],[782,117],[782,142],[600,142]]),np.float32([[0,0],[512,0],[512,80],[0,80]])),(512,80),flags=cv2.INTER_CUBIC);b=np.clip(b*1.65,0,240);b=cv2.resize(b,(256,80),interpolation=cv2.INTER_AREA);b=np.hstack([b,b[:,::-1]])
p=np.full((1024,512,3),232,np.float32);p[:,:,0]-=2;st=(np.arange(512)//8%4==0)*-9+(np.arange(512)//8%4==2)*-4;p+=st[None,:,None];y=int(1024*(1-4.28/4.6));k=np.ones((80,1,1),np.float32);k[-24:,0,0]=np.linspace(1,0,24);p[:y+2]=p[y+2];p[y:y+80]=p[y:y+80]*(1-k)+b*k;save('j_dresspaper_diff',p)

# overmantel glass: the viewer has no reflections, so the mirror carries what it shows in the tour (window wall opposite)
M=cv2.imread(SV+'img/L2_library_N_bookcases_W_half.jpg').astype(np.float32);m=cv2.warpPerspective(M,cv2.getPerspectiveTransform(np.float32([[908,149],[1099,149],[1099,402],[908,402]]),np.float32([[0,0],[384,0],[384,512],[0,512]])),(384,512),flags=cv2.INTER_CUBIC);save('j_mirror_diff',m*.9)
