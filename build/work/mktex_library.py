"""Library wallpaper -> ../tex/j_lib_{W,E,S,N}_diff.jpg, one picture per wall, .85-4.16 m above the floor, left edge = left corner as you face the wall.
Source: Survey A's four flattened elevations (SURVEY/tex/L2_library_*). Furniture, openings and the round tour markers are masked and filled with paper of the same
height from the clean left part of the west wall (listed in unsure_joinery.json). Boxes are in pixels of the elevation scaled to 1000 wide, read by eye."""
import os,cv2,numpy as np
cv2.setNumThreads(1)
H=os.path.dirname(os.path.abspath(__file__));T=os.path.expanduser('~/Library/Mobile Documents/com~apple~CloudDocs/Projects/2023 B House/L&H/model/source/survey/tex/L2_library_')
V0,V1=.85,4.16;PX=200;LIFT=.68           # LIFT = TONE of detail_joinery.py: made up against the viewer's film curve
# wall: file, wall length, pixels per metre along and up, picture row of the floor, u of the left edge, holes (x0,y0,x1,y1)
W=dict(W=('W_elevation',6.55,150.6,150.6,617,0,[(328,132,655,620),(918,136,1000,620),(822,425,855,490),(0,0,5,620)]),
 E=('E_elevation',6.55,151.5,151.4,598,0,[(0,180,40,600),(0,318,98,600),(90,420,142,600),(138,300,364,600),(345,12,684,600),(656,430,850,600),(846,452,1000,600),(0,0,1000,8),(990,0,1000,600)]),
 S=('S_elevation',9.16,109.3,109.3,448,0,[(128,0,392,448),(606,0,888,448),(480,196,511,228),(0,0,8,448),(0,340,1000,448)]),
 N=('N_elevation_bookcases',9.16,106.4,106.4,432,-.17,[(0,122,1000,440),(5,108,56,132),(380,90,625,140),(396,48,612,130),(460,18,550,130),(0,0,1000,6),(990,0,1000,440)]))
def lab(a): return cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32)
def bgr(a): return cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR).astype(np.float32)
def load(k):
    f,L,pu,pv,y0,u0,holes=W[k];im=cv2.imread(T+f+'.jpg').astype(np.float32);s=im.shape[1]/1000;ok=np.ones(im.shape[:2],np.float32)
    for a,b,c,d in holes: ok[max(0,int(b*s)):int(d*s),max(0,int(a*s)):int(c*s)]=0
    w,h=int(L*PX),int((V1-V0)*PX);M=np.float32([[pu*s/PX,0,(-u0)*pu*s],[0,pv*s/PX,(y0-V1*pv)*s]])
    wp=lambda i,b:cv2.warpAffine(i,M,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=b)
    return wp(im,cv2.BORDER_REPLICATE),(wp(ok,cv2.BORDER_CONSTANT)>.98).astype(np.float32)
def level(a,m,ref=None):                 # even out the light, then bring every wall to the west wall's tone
    L=lab(a);w=np.maximum(cv2.GaussianBlur(m,(0,0),.8*PX),1e-3)[...,None];v=m>.5;mean=L[v].mean(0)
    L=L-(cv2.GaussianBlur(L*m[...,None],(0,0),.8*PX)/w-mean)*np.float32([.7,.5,.5]);r=ref or (mean,L[v].std(0))
    return bgr((L-L[v].mean(0))*np.clip(r[1]/L[v].std(0),.7,1.4)+r[0]),r
if __name__=='__main__':
    a,m=load('W');a,ref=level(a,m);d=a[:,int(.08*PX):int(2.12*PX)];pos=[0]
    for k in 'WESN':
        if k!='W': a,m=load(k);a,_=level(a,m,ref)
        h,w=m.shape;D=np.concatenate([d]*(w//d.shape[1]+1),1)[:h,:w];r=int(.5*PX)
        D=np.roll(D,dict(W=300,E=60,S=120,N=0)[k],1)
        soft=cv2.GaussianBlur(cv2.erode(m,np.ones((9,9)),borderValue=1),(0,0),6)*(m>.5);out=a*soft[...,None]+D*(1-soft[...,None])
        n=f'j_lib_{k}_diff.jpg';cv2.imwrite(f'{H}/../tex/{n}',cv2.resize((255*np.clip(out/255,0,1)**LIFT).astype(np.uint8),(1024,int(1024*h/w)),interpolation=cv2.INTER_AREA),[1,90]);print(k,'paper seen %.0f%%'%(100*m.mean()))
