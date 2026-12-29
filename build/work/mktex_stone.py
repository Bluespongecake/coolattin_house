"""Exterior textures from the owner's photographs, and the broad staining of each front.
Tiles: real wall pixels, flattened with work/rect.py, lighting removed, re-laid block by block (ashlar) or in feathered patches (render) so they tile.
stain_ext.npz: low-frequency darkening of each front, windows masked, sampled per vertex by detail_stone.stain() in bake.py.
Patches were chosen on bare wall only: no people, vehicles or belongings."""
import json,numpy as np,cv2
from rect import rect
import ba
T=ba.H+'tex/';N=1536;rng=np.random.default_rng(7)
def G(a,s): return cv2.GaussianBlur(np.tile(a,(3,3,1)[:a.ndim]),(0,0),s)[N:2*N,N:2*N]
def noise(s,seed): n=G(np.random.default_rng(seed).standard_normal((N,N)).astype(np.float32),s);return n/n.std()
def flat(a,s):      # remove lighting: divide by a broad blur
    a=a.astype(np.float32)+1;b=cv2.GaussianBlur(a,(0,0),s);return np.clip(a/b,.35,1.8)
def save(n,a): cv2.imwrite(T+n,np.uint8(np.clip(a,0,255)),[cv2.IMWRITE_JPEG_QUALITY,90])
def normal(h,k,name):
    H=np.pad(h.astype(np.float32),2,mode='wrap');dx=cv2.Sobel(H,cv2.CV_32F,1,0)[2:-2,2:-2]*k;dy=cv2.Sobel(H,cv2.CV_32F,0,1)[2:-2,2:-2]*k;l=np.sqrt(dx*dx+dy*dy+1)
    save(name+'_nor_gl.jpg',np.dstack([1/l,dy/l,-dx/l])*127.5+127.5)
def rough(name,r): save(name+'_rough.jpg',np.dstack([np.clip(r,0,1)*255]*3))
def ashlar(name,src,size,rows,wr,mean,con,sat,jd,seed,fine=.03):
    """src: list of flattened relief images (float ratio, bgr) with px/m; blocks are cut at random from them"""
    r=np.random.default_rng(seed);out=np.ones((N,N,3),np.float32);edge=np.zeros((N,N),np.float32);h=N//rows;hs=[N*(i+1)//rows-N*i//rows for i in range(rows)];px=N/size;y=0;lvl=np.zeros((N,N),np.float32)
    for k in range(rows):
        x0=int(r.uniform(0,N));x=0
        while x<N-1:
            w=int(r.uniform(*wr)*px);w=w if N-x-w>wr[0]*px*.8 else N-x
            s=src[r.integers(len(src))];pm=s[1];ww,hh=int(w/px*pm)+1,int(hs[k]/px*pm)+1;I=s[0]
            if I.shape[1]<=ww or I.shape[0]<=hh: ww,hh=min(ww,I.shape[1]-1),min(hh,I.shape[0]-1)
            bd=s[2];best=None
            for _ in range(24):       # stay inside one real course, away from its upright joints
                a,c=bd[r.integers(len(bd))];hh=min(hh,c-a);v=a+int(r.integers(max(1,c-a-hh+1)));u=int(r.integers(I.shape[1]-ww));q_=I[v:v+hh,u:u+ww].mean(2);sc=q_.mean(0).min()+.5*q_.mean(1).min()
                if best is None or sc>best[0]: best=(sc,u,v)
            _,u,v=best;p=cv2.resize(I[v:v+hh,u:u+ww],(w,hs[k]),interpolation=cv2.INTER_CUBIC)
            if r.random()<.5: p=p[:,::-1]
            ii=(x0+x+np.arange(w))%N;out[y:y+hs[k],ii]=p;lvl[y:y+hs[k],ii]=r.normal()
            for j in range(3): edge[y:y+hs[k],(x0+x+j)%N]=1
            x+=w
        edge[y:y+3]=1;y+=hs[k]
    e=G(edge,1.3);e/=e.max();L=out.mean(2,keepdims=True);out=L+(out-L)*sat;m=out.mean((0,1));out=(out-m)*con+1
    out*=(1+.035*lvl+fine*noise(1.1,seed+1)+.03*noise(40,seed+2))[...,None];out*=(1-jd*e)[...,None]
    out=out/out.mean((0,1))*np.array(mean[::-1],np.float32);save(name+'_diff.jpg',out);g=G(out.mean(2),1.);normal(-e*1.0+(g-g.mean())/g.std()*.14+.05*noise(1.4,seed+3),.5,name);rough(name,.88+.04*noise(8,seed+4))
def patches(name,src,size,mean,con,sat,seed,k=90,q=(.9,1.6),fine=.03):
    r=np.random.default_rng(seed);px=N/size;acc=np.zeros((N,N,3),np.float32);wt=np.zeros((N,N,1),np.float32)+1e-4
    for i in range(k):
        I,pm=src[r.integers(len(src))];s=r.uniform(*q);a=min(int(s*pm),I.shape[0]-1,I.shape[1]-1);u,v=r.integers(I.shape[1]-a),r.integers(I.shape[0]-a);d=int(a/pm*px);p=cv2.resize(I[v:v+a,u:u+a],(d,d),interpolation=cv2.INTER_CUBIC)
        t=np.linspace(-1,1,d);w=(np.clip(1-np.abs(t),0,.35)/.35);w=(w[:,None]*w[None])[...,None]**2*r.uniform(.5,1.5);yy=(r.integers(N)+np.arange(d))%N;xx=(r.integers(N)+np.arange(d))%N
        ix=np.ix_(yy,xx);acc[ix]+=p*w;wt[ix]+=w
    o=acc/wt;cov=np.clip(wt/.05,0,1);o=o*cov+(1-cov);L=o.mean(2,keepdims=True);o=(L+(o-L)*sat-1)*con*1.5+1;o*=(1+fine*noise(1.1,seed+1)+.02*noise(3,seed+5))[...,None]
    o=o/o.mean((0,1))*np.array(mean[::-1],np.float32);save(name+'_diff.jpg',o);g=G(o.mean(2),1.);normal((g-g.mean())/g.std()*.12+.1*noise(2.2,seed+3)+.05*noise(.9,seed+4),.45,name);rough(name,.92+.03*noise(8,seed+4))
def slate(name,size,rows,mean,seed):
    r=np.random.default_rng(seed);b=np.zeros((N,N),np.float32);b2=b.copy();sh=b.copy();ej=b.copy();px=N/size;ys=[N*i//rows for i in range(rows+1)]
    for k in range(rows):
        a,c=ys[k],ys[k+1];x0=int((k%2)*.15*px+r.uniform(-9,9));x=0
        while x<N-1:
            w=int(r.uniform(.25,.36)*px);w=w if N-x-w>.2*px else N-x;ii=(x0+x+np.arange(w))%N;b[a:c,ii]=r.normal();b2[a:c,ii]=r.normal();ej[a:c,(x0+x)%N]=1;ej[a:c,(x0+x+1)%N]=1
            lo=c-a+0;sh[a:c,ii]=np.linspace(0,1,lo)[:,None]+r.uniform(-.06,.06);x+=w
    tail=np.zeros_like(b)
    for y in ys[:-1]: tail[y:y+4]=1        # shadow just under each course's lower edge
    t=G(tail,1.5);t/=t.max();j=G(ej,1.);j/=j.max();st=cv2.resize(G(np.random.default_rng(seed+9).standard_normal((N,N)).astype(np.float32),7),(N,N));m=noise(45,seed+2);L=1+.085*b+.05*noise(12,seed+3)+.045*noise(1.2,seed+4)-.05*np.clip(m,0,2);C=np.array(mean[::-1],np.float32)[None,None]*L[...,None]
    li=np.clip(noise(4,seed+6)+.6*m-1.7,0,1)[...,None]*.5;C=C*(1-li)+np.array([150,160,160])*li;C+=np.dstack([b2*2.5,b2*0,-b2*1.2]);C*=(1-.5*t-.35*j*(1-t))[...,None]
    save(name+'_diff.jpg',C);normal(sh*2.2-j*.5+.05*noise(1.4,seed+7),.5,name);rough(name,.72+.06*b+.04*noise(9,seed+8))
def crest():        # carved arms, 4K still 167: roundel centre (1907,1424) px, radius 243 px = .67 m; frame is square-on within a degree or two
    a=cv2.imread('/Users/maxmccormack/Library/Caches/coollattin-video/mansion4k/167.jpg').astype(np.float32);k=243/.67;x0,x1,y0,y1=1907-.8*k,1907+.8*k,1424-1.0*k,1424+.72*k
    a=cv2.resize(a[int(y0):int(y1),int(x0):int(x1)],(960,1032),interpolation=cv2.INTER_CUBIC);b=cv2.GaussianBlur(a,(0,0),160).mean(2,keepdims=True);o=a/b;L=o.mean(2,keepdims=True);o=(L+(o-L)*.6)*150;save('st_crest_diff.jpg',o)
    h=cv2.GaussianBlur(o.mean(2),(0,0),1.6);h=(h-cv2.GaussianBlur(h,(0,0),30))/h.std();dx=cv2.Sobel(h,cv2.CV_32F,1,0)*.35;dy=cv2.Sobel(h,cv2.CV_32F,0,1)*.35;l=np.sqrt(dx*dx+dy*dy+1);save('st_crest_nor_gl.jpg',np.dstack([1/l,dy/l,-dx/l])*127.5+127.5);save('st_crest_rough.jpg',np.full((1032,960,3),230.))
def granite():      # plain dressed granite for columns and mouldings: grain, pale lichen and warm staining made in code, tone read off the portico columns
    g=noise(.9,41)*.055+noise(2.2,42)*.035;w=noise(60,43);li=np.clip(noise(6,44)+.7*noise(22,45)-1.5,0,1)*.5;d=np.clip(noise(14,46)+.8*w-1.3,0,1.5)*.10
    o=(1+g+.03*w)[...,None]*np.array([190,199,204.]);o=o*(1-li[...,None])+np.array([214,220,222.])*li[...,None];o*=(1-d)[...,None];o*=1+np.clip(noise(70,47),-1,1)[...,None]*np.array([-.03,0,.022]);save('st_granite_diff.jpg',o);normal(noise(1.2,41)*.12+noise(4,48)*.12,.45,'st_granite');rough('st_granite',.85+.04*noise(5,49))
def bend(name,seed,k):     # displace a tile by periodic noise, so that joints wander and course heights vary
    y,x=np.mgrid[0:N,0:N].astype(np.float32);dy=(noise(95,seed)*13+noise(26,seed+10)*7+noise(9,seed+20)*2)*k;dx=(noise(30,seed+30)*9+noise(9,seed+40)*2)*k
    for s in('diff','nor_gl','rough'): a=cv2.imread(T+f'{name}_{s}.jpg');save(f'{name}_{s}.jpg',cv2.remap(a,((x+dx)%N).astype(np.float32),((y+dy)%N).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype(np.float32))
def yardtex():     # Survey C's flattened Middle Yard samples, re-laid block by block
    S='/Users/maxmccormack/Library/Mobile Documents/com~apple~CloudDocs/Projects/2023 B House/L&H/model/source/survey/tex/';I=cv2.imread(S+'ext_yard_ashlar_tile.jpg');pm=I.shape[1]/2.55;I=flat(I,.6*pm);ashlar('st_yard',[(I,pm,courses(I,pm,.29))],4.2,14,(.42,.95),(172,166,155),.85,.8,.38,21)
    R_=cv2.imread(S+'ext_yard_rubble_tile.jpg');k=R_.shape[1]/5.95;F=flat(R_,.6*k);ashlar('st_rubble',[(I,pm,courses(I,pm,.29))],4.2,24,(.12,.60),(158,149,133),1.1,.9,.45,22,.05);bend('st_rubble',61,1.)
    setts=cv2.imread(S+'ext_yard_cobbles_tile.jpg');ashlar('st_setts',[(I,pm,courses(I,pm,.29))],3.0,18,(.19,.32),(168,158,142),.8,.5,.60,23,.05);bend('st_setts',62,.35);d=cv2.imread(T+'st_setts_diff.jpg').astype(np.float32);L=d.mean(2);t=np.clip((118-L)/50+.25*np.clip(noise(28,51),-1,2),0,1)[...,None]*.75;d=d*(1-t)+np.array([52,88,92.])*t;save('st_setts_diff.jpg',d)
def courses(I,pm,nom=.32):
    g=cv2.GaussianBlur(I.mean(2).mean(1,keepdims=True),(0,0),.012*pm).ravel();j=[];o=np.argsort(g)
    for y in o:
        if all(abs(y-k)>.62*nom*pm for k in j): j.append(int(y))
        if len(j)>=int(len(g)/pm/nom)+1: break
    j=sorted(j);m=int(.035*pm);b=[(a+m,c-m) for a,c in zip(j,j[1:]) if (c-a)>.6*nom*pm];return b or [(0,len(g))]
def cutc(*a): I,pm=cut(*a);b=courses(I,pm);print('courses',a[0],len(b),[round((c-d)/pm,2) for d,c in b]);return I,pm,b
def cut(im,ax,c,u0,u1,z0,z1,pm,fl,s): return flat(rect(im,ax,c,u0,u1,z0,z1,pm,flip=fl),s*pm),pm
# front -> (photo, axis, plane, u0,u1,z0,z1, flip, [(u0,u1,z0,z1) hidden by planting or by nearer buildings])
FR=dict(mhS=('S156','y',0,0,23.8,3.6,12.4,[(9.6,14.2,3,8.9)]),mhE=('EF','x',23.82,0,23.6,4.4,12.4,[]),mhW=('SW','x',0,0,23.6,3.4,12.4,[]),
 ewN=('NE1','y',39.78,11.35,16.3,-1.6,8.2,[]),ewE=('NE2','x',23.84,33.6,41.1,-1.2,8.1,[(36.6,41.1,-1.2,5.2)]),wwW=('SW','x',-9.52,23.2,41.4,2.6,10.4,[(30.2,41.4,0,8)]))
def stains():
    M=json.load(open(ba.H+'work/model.json'));O={}
    for n,(im,ax,c,u0,u1,z0,z1,hid) in FR.items():
        q=20;a=rect(im,ax,c,u0,u1,z0,z1,q).astype(np.float32);h,w=a.shape[:2];m=np.ones((h,w),np.float32)
        def out(a0,a1,b0,b1): m[max(0,int((z1-b1)*q)):max(0,int((z1-b0)*q)),max(0,int((a0-u0)*q)):max(0,int((a1-u0)*q))]=0
        for k in M['windows']:
            i=1 if ax=='x' else 0;s=[k['a'][i],k['b'][i]];d=(k['a'][1-i]+k['b'][1-i])/2
            if abs(d-c)<3.2: out(min(s)-.3,max(s)+.3,k['z0']-.35,k['z1']+.6)
        for r in hid: out(*r)
        gr=a.mean(2);md=cv2.medianBlur(np.uint8(gr),5);m[md>np.percentile(md[m>0],97)]=0     # white joinery and pipes
        B=lambda v,s:cv2.GaussianBlur(v,(0,0),s*q,borderType=cv2.BORDER_REPLICATE)
        nc=lambda k:(np.dstack([B(a[...,i]*m,k)/(B(m,k)+1e-3) for i in range(3)]),np.clip(B(m,k)/.3,0,1)[...,None]);lo,cf=nc(.3)
        for k in(.9,2.2): l2,c2=nc(k);lo=lo*cf+l2*(1-cf);cf=np.maximum(cf,c2);br=B(lo*cf,5)/(B(np.repeat(cf,3,2),5)+1e-3)
        r=lo/np.maximum(br,1);g=r.mean(2,keepdims=True);r=g+(r-g)*(.8 if n=='mhS' else .3);r/=np.percentile(r[cf[...,0]>.9],88);r=1+(np.clip(r,.42,1.0)-1)*cf
        t=cv2.resize(r,(max(2,int((u1-u0)*5)),max(2,int((z1-z0)*5))),interpolation=cv2.INTER_AREA)[::-1,:,::-1]  # row 0 = z0, rgb
        O[n]=t.astype(np.float32);O[n+'_box']=np.array([0 if ax=='x' else 1,c,u0,u1,z0,z1],np.float32);print(n,t.shape,'stain mean %.2f min %.2f'%(t.mean(),t.min()))
    np.savez(ba.H+'work/stain_ext.npz',**O);return O
if __name__=='__main__':
    ew=[cutc('NE1','y',39.78,13.68,14.98,5.2,8.05,300,True,.7),cutc('NE1','y',39.78,11.5,12.45,5.3,8.05,300,True,.7),cutc('NE1','y',39.78,12.6,16.2,6.85,8.05,300,True,.7)]
    ashlar('st_ashlar',ew,4.2,13,(.45,1.05),(190,189,182),.5,.45,.38,1)
    ashlar('st_ashlark',[cutc('NE1','y',39.78,13.72,14.95,2.45,3.95,300,True,.7),cutc('NE1','y',39.78,13.7,15.0,4.1,5.2,300,True,.7),cutc('NE1','y',39.78,11.45,12.5,2.0,3.6,300,True,.7)],4.2,13,(.35,.7),(112,110,106),.8,.45,.35,2)
    ww=[cutc('SW','x',-9.52,23.5,24.9,7.2,9.6,130,True,.5),cutc('SW','x',-9.52,23.95,24.9,4.4,6.6,130,True,.5),cutc('SW','x',-9.52,27.2,28.8,7.8,9.2,130,True,.5)]
    ashlar('st_ashlarw',ww,4.2,13,(.5,1.15),(172,171,163),.5,.35,.38,3,.045)
    patches('st_render',[cut('S156','y',0,.25,1.55,6.2,11.2,110,False,.9),cut('S156','y',0,13.5,14.7,8.7,11.6,110,False,.9)],4.6,(150,130,108),.8,.75,4)
    patches('st_renderE',[cut('S156','y',0,.25,1.55,6.2,11.2,110,False,.9),cut('S156','y',0,18.75,19.4,8.2,12.1,110,False,.9)],4.6,(154,140,122),1.,.55,5)
    patches('st_cement',[cut('SW','x',0,4.42,5.0,7.6,11.8,60,True,.5),cut('SW','x',0,3.5,3.95,7.6,11.8,60,True,.5)],4.6,(170,168,162),.75,.4,6,900)
    crest();granite();yardtex();slate('st_slate',3.6,15,(104,106,113),8);stains()
    ims=[cv2.resize(cv2.imread(T+f'st_{n}_diff.jpg'),(500,500),interpolation=cv2.INTER_AREA) for n in('ashlar','ashlark','ashlarw','render','renderE','cement','slate')]+[np.full((500,500,3),255,np.uint8)]
    s=np.load(ba.H+'work/stain_ext.npz');y=0
    for n in FR:
        t=cv2.resize(np.uint8(s[n][::-1,:,::-1]*255),None,fx=3.2,fy=3.2);t=t[:80,:480];ims[7][y:y+t.shape[0],:t.shape[1]]=t;y+=82
    cv2.imwrite(ba.H+'ph/texnew.jpg',np.vstack([np.hstack(ims[:4]),np.hstack(ims[4:])]))
