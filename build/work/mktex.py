import numpy as np;from PIL import Image,ImageFilter;from scipy.ndimage import gaussian_filter as G,sobel
import os;T=(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/'+'tex/')
rng=np.random.default_rng(4);N=1536
def noise(s,seed): r=np.random.default_rng(seed).standard_normal((N,N));n=G(r,s,mode='wrap');return n/n.std()
def save(n,rgb): Image.fromarray(np.uint8(np.clip(rgb,0,1)*255)).save(T+n,quality=88)
def nor(h,k): 
    dx=sobel(h,1,mode='wrap')*k;dy=sobel(h,0,mode='wrap')*k;z=np.ones_like(h);l=np.sqrt(dx*dx+dy*dy+1);return np.dstack([-dx/l,dy/l,z/l])*.5+.5
def blocks(name,rows,wmin,wmax,base,var,joint,jw,stain,rough=.85,size=4.2):
    id_=np.zeros((N,N));edge=np.zeros((N,N));h=N/rows;b=np.zeros((N,N));px=N/size
    for r in range(rows):
        y0,y1=int(r*h),int((r+1)*h);x=rng.uniform(0,wmax*px);st=x;xs=[x]
        while x<st+N-wmin*px: x+=rng.uniform(wmin,wmax)*px;xs.append(min(x,st+N))
        xs[-1]=st+N
        for a,c in zip(xs,xs[1:]):
            ii=np.arange(int(a),int(c))%N;b[y0:y1,ii]=rng.normal()
            for j in range(jw): edge[y0:y1,(int(a)+j)%N]=1
        edge[y0:y0+jw,:]=1
    e=G(edge,1.2,mode='wrap');e/=e.max();big=noise(60,1);mid=noise(9,2);fine=noise(1.1,3);streak=G(rng.standard_normal((N,N)),(130,5),mode='wrap');streak/=streak.std()
    L=1+var*b+.05*mid+.055*fine-stain*np.clip(big*.5+streak*.6,0,2.5);C=np.array(base)[None,None]*L[...,None]
    li=np.clip(noise(5,7)-1.5,0,1)[...,None]*.45;C=C*(1-li)+np.array([.74,.74,.68])*li
    C+=np.dstack([b*.008,b*0,-b*.008]);C=C*(1-e[...,None]*.6)+np.array(joint)*e[...,None]*.6
    save(name+'_diff.jpg',C);save(name+'_nor_gl.jpg',nor(-e*1.1+.09*mid+.05*fine,.55));r_=np.clip(rough+.05*mid,0,1);save(name+'_rough.jpg',np.dstack([r_]*3))
blocks('ashlar',14,.45,1.0,(.60,.585,.545),.075,(.33,.32,.29),3,.13)
blocks('flags',6,.6,1.1,(.52,.50,.45),.07,(.25,.24,.22),4,.06,.7)
# weathered ochre lined render of the Carr block
big,mid,fine=noise(70,11),noise(14,12),noise(1.2,13);st=G(np.random.default_rng(5).standard_normal((N,N)),(170,7),mode='wrap');st/=st.std()
t=np.clip(.5+.28*big+.16*mid,0,1)[...,None];C=np.array([.515,.455,.385])*(1-t)+np.array([.60,.52,.415])*t;g=np.clip(st*.5+big*.25-.1,0,1)[...,None]*.45;C=C*(1-g)+np.array([.36,.34,.30])*g;C*=(1+.045*fine[...,None]+.03*mid[...,None])
w=np.clip(noise(4,17)-1.9,0,1)[...,None]*.5;C=C*(1-w)+np.array([.75,.72,.65])*w
save('render_diff.jpg',C);save('render_nor_gl.jpg',nor(.35*mid+.12*fine,.22));save('render_rough.jpg',np.dstack([np.clip(.9+.03*mid,0,1)]*3))
L=1+.03*noise(30,21)+.02*noise(1.3,22);save('limestone_diff.jpg',np.array([.72,.70,.64])[None,None]*(L-.09*np.clip(noise(8,23),0,2)*.5)[...,None]);save('limestone_nor_gl.jpg',nor(.1*noise(1.5,24),.25))
save('lead_diff.jpg',np.array([.43,.45,.47])[None,None]*(1+.06*noise(25,31)+.02*noise(1.5,32))[...,None])

C=np.array([.49,.48,.45])[None,None]*(1+.09*big+.05*mid+.04*fine-.1*np.clip(st,0,2))[...,None];save('cement_diff.jpg',C);save('cement_nor_gl.jpg',nor(.35*mid+.12*fine,.22))
# ---- match photographed colour: pull texture mean to the measured value and calm the mottling
import numpy as _n
from PIL import Image as _I
for t,mean,con,sat in (('ashlar',(200,199,194),.62,.35),('cement',(152,152,147),.42,.5),('render',(154,133,107),.6,.8)):
    p=(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/'+'tex/%s_diff.jpg')%t;a=_n.asarray(_I.open(p).convert('RGB')).astype(float);m=a.mean((0,1));d=a-m;g=d.mean(2,keepdims=True);d=(g+(d-g)*sat)*con;_I.fromarray(_n.uint8(_n.clip(_n.array(mean)+d,0,255))).save(p,quality=92)
