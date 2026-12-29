"""colours.py: average colour of wall, door and dado, tour photograph against viewer (CIE Lab). The photo boxes are fractions of the picture."""
import json,os,subprocess,sys,cv2,numpy as np
H=os.path.dirname(os.path.abspath(__file__));S=os.path.expanduser('~/Library/Mobile Documents/com~apple~CloudDocs/Projects/2023 B House/L&H/model/source/survey/img/');V=json.load(open(H+'/views.json'))
P={('L3014','L3014_E','r14E'):dict(wall=(.645,.29,.9,.58),dado=(.645,.675,.925,.785),door=(.015,.29,.09,.53)),
 ('L3010','L3010_N','r10N'):dict(wall=(.45,.21,.80,.54),dado=(.44,.62,.80,.675),door=(.86,.41,.93,.67)),
 ('L3015','L3015_E','r15E'):dict(wall=(.34,.285,.57,.57),dado=(.34,.64,.56,.70)),
 ('L3009','L3009_N','r9'):dict(wall=(.63,.25,.93,.51),dado=(.313,.635,.40,.70)),
 ('L3007','L3007_N','r7'):dict(wall=(.385,.26,.62,.46),door=(.275,.425,.345,.61)),
 ('Dining','L2_dining_N_wall','dinN'):dict(wall=(.285,.07,.51,.34),door=(.11,.285,.21,.53),dado=(.01,.63,.08,.73)),
 ('Drawing','L2_drawing_looking_W_column_screen','drawW'):dict(wall=(.80,.21,.96,.515)),
 ('Billiards','L2_billiards_S_wall','bilS'):dict(wall=(.05,.30,.36,.59),dado=(.05,.68,.21,.82),door=(.82,.34,.99,.73)),
 ('Study','L2_study_S_chimneypiece','studyS'):dict(wall=(.40,.07,.67,.46),dado=(.52,.765,.68,.92)),
 ('Library','L2_library_W_wall','libW'):dict(dado=(.34,.58,.41,.65))}
lab=lambda c:cv2.cvtColor(np.float32([[c]])/255,cv2.COLOR_BGR2LAB)[0,0]
# viewer side: rays on a grid; what they hit tells wall, dado, door
js='''const v=%s,out={};app.setMode('fly');for(const n in v){app.look(v[n].pos,v[n].to);for(let i=0;i<40;i++)app.step(.05);app.render();const c=app.renderer.domElement,g=document.createElement('canvas');g.width=c.width;g.height=c.height;const x=g.getContext('2d');x.drawImage(c,0,0);const D=x.getImageData(0,0,g.width,g.height).data,R={wall:[0,0,0,0],dado:[0,0,0,0],door:[0,0,0,0]};
for(let i=0;i<48;i++)for(let j=0;j<27;j++){const u=(i+.5)/48,w=(j+.5)/27,h=app.pick(u*2-1,1-w*2);if(!h)continue;const o=h.object,nm=o.name+(o.parent?.name||''),m=o.material.name;let k=/^Door/.test(nm)||/Door\\|/.test(nm)||/^Door/.test(o.parent?.name||'')?'door':/^j[we]_/.test(m)?(h.point.y<h.zf+.8?'dado':h.point.y>h.zf+1.1&&h.point.y<h.zf+3.2?'wall':null):null;if(!k)continue;const q=4*((w*g.height|0)*g.width+(u*g.width|0));for(let z=0;z<3;z++)R[k][z]+=D[q+z];R[k][3]++;}out[n]=R;}r=out'''%json.dumps({k[2]:V[k[2]] for k in P})
o=subprocess.run(['node',H+'/shot.mjs',js,'-'],capture_output=True,text=True).stdout;L=[l for l in o.splitlines() if l.startswith('- [')]
if not L: sys.exit(o[-2000:])
R=json.loads(L[0][2:])[0];T=[]
for (n,p,v),bx in P.items():
    im=cv2.imread(S+p+'.jpg');h,w=im.shape[:2]
    for k,(a,b,c,d) in bx.items():
        r=R[v][k]
        if not r[3]: print(n,k,'not hit');continue
        ph=lab(np.median(im[int(b*h):int(d*h),int(a*w):int(c*w)].reshape(-1,3),0));rn=lab(np.array(r[:3])[::-1]/r[3]);T.append((k,ph,rn));print(f'{n:10}{k:5} photo L{ph[0]:4.0f} a{ph[1]:4.0f} b{ph[2]:4.0f} | viewer L{rn[0]:4.0f} a{rn[1]:4.0f} b{rn[2]:4.0f}  n{r[3]}')
for k in('wall','dado','door'):
    q=[(a,b) for z,a,b in T if z==k];d=np.array([b-a for a,b in q]);C=[np.hypot(b[1],b[2])-np.hypot(a[1],a[2]) for a,b in q];print(k,'mean dL %.1f  dChroma %.1f  mean dE %.1f'%(d[:,0].mean(),np.mean(C),np.linalg.norm(d,axis=1).mean()))
