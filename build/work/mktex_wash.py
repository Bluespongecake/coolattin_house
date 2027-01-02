"""j_wash: old distemper on lime plaster, drawn in code: soft clouds, faint brush strokes, a few small scuffs. Neutral, so that a room's colour tints it. Study and stair hall."""
import cv2,numpy as np,os
T=os.path.dirname(os.path.abspath(__file__))+'/../tex/';rs=np.random.RandomState(11);n=1024
def noise(cx,cy,oct=4):                                      # tileable, 0..1
    o=np.zeros((n,n),np.float32);a=1;t=0
    for k in range(oct):
        g=np.pad(rs.rand(cy*2**k,cx*2**k).astype(np.float32),2,mode='wrap');X,Y=np.meshgrid((np.arange(n)+.5)/n*cx*2**k+1.5,(np.arange(n)+.5)/n*cy*2**k+1.5)
        o+=a*cv2.remap(g,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_CUBIC);t+=a;a*=.55
    return o/t-.5
cl=noise(3,3,5);br=noise(26,5,3)*.6+noise(6,30,3)*.4;gr=noise(180,180,2)
v=240+cl*36+br*16+gr*13
m=np.zeros((n,n),np.float32)
for _ in range(26):
    x,y=rs.randint(60,n-60,2);cv2.line(m,(int(x),int(y)),(int(x+rs.randint(-14,14)),int(y+rs.randint(-10,10))),float(rs.uniform(-20,16)),int(rs.randint(1,3)),cv2.LINE_AA)
v+=cv2.GaussianBlur(m,(0,0),1.1);w=(240-v)                  # the darker places are also a little warmer
cv2.imwrite(T+'j_wash_diff.jpg',np.clip(np.dstack([v-w*.35,v,v+w*.12]),0,255).astype(np.uint8),[1,92])
h=cl*2.2+br*1.1+gr*.35;dx=(np.roll(h,-1,1)-np.roll(h,1,1))*2.2;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*2.2;l=np.sqrt(dx*dx+dy*dy+1)
cv2.imwrite(T+'j_wash_nor_gl.jpg',(np.dstack([1/l,dy/l,-dx/l])*127.5+127.5).astype(np.uint8),[1,92]);print('j_wash linear mean',round(float((((v/255+.055)/1.055)**2.4).mean()),3))

# j_band: the Study's scroll band, the clean middle of j_scroll and its mirror image, so that it runs round without a join
if os.path.exists(T+'j_scroll_diff.jpg'):
    for e in('diff','nor_gl'):
        if not os.path.exists(f'{T}j_scroll_{e}.jpg'): continue
        a=cv2.imread(f'{T}j_scroll_{e}.jpg');w=a.shape[1];a=a[4:-4,int(w*.04):int(w*.93)];f=a[:,::-1].copy()
        if e=='nor_gl': f[:,:,2]=255-f[:,:,2]
        cv2.imwrite(f'{T}j_band_{e}.jpg',cv2.resize(np.hstack([a,f]),(2048,96),interpolation=cv2.INTER_AREA),[1,92])
