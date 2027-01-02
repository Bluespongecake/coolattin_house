#!/usr/bin/env python3
"""Faces of two different materials in one plane (within 1 mm), facing the same way, overlapping and open to view: they flicker through one another. survey/check_clipping.py [uncompressed.glb] [--all: also the pairs that the viewer's LAYERS keep apart] ; exit 1 if any over .01 m2.
Open to view: from the middle of the overlap the ray straight out and one aslant start in the open air, not inside a solid."""
import sys,os,re,json,struct,collections,numpy as np
from shapely.geometry import Polygon
from shapely.strtree import STRtree
H=os.path.dirname(os.path.abspath(__file__));_a=[a for a in sys.argv[1:] if a!='--all'];f=_a[0] if _a else H+'/../build/out/house_raw.glb'
b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:];T={5126:'<f4',5123:'<u2',5121:'u1',5120:'i1',5125:'<u4',5122:'<i2'}
def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];k={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']];t=np.dtype(T[a['componentType']]);s=v.get('byteStride',k*t.itemsize)
    return np.ndarray((a['count'],k),t,B,v.get('byteOffset',0)+a.get('byteOffset',0),(s,t.itemsize)).copy()
def rot(q): x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
P=[];O=[]
def walk(i,M):
    nd=J['nodes'][i];L=np.eye(4)
    if 'matrix' in nd: L=np.array(nd['matrix']).reshape(4,4).T
    else: L[:3,:3]=rot(nd.get('rotation',(0,0,0,1)))*np.array(nd.get('scale',(1,1,1)));L[:3,3]=nd.get('translation',(0,0,0))
    M=M@L
    if 'mesh' in nd and '_col' not in nd['name'] and 'Terrain' not in nd['name']:
        for q in J['meshes'][nd['mesh']]['primitives']:
            m=J['materials'][q['material']]['name'];p=acc(q['attributes']['POSITION'])@M[:3,:3].T+M[:3,3];t=p[acc(q['indices'])[:,0].reshape(-1,3)];P.append(t);O.extend([(nd['name'],m)]*len(t))
    for c in nd.get('children',()): walk(c,M)
for i in J['scenes'][J.get('scene',0)]['nodes']: walk(i,np.eye(4))
P=np.concatenate(P)[:,:,[0,2,1]]*(1,-1,1);u=sorted(set(O));ix={k:i for i,k in enumerate(u)};O=np.array([ix[k] for k in O]);mt=np.array([k[1] for k in u]);glass=np.array(['lass' in k[1] for k in u])[O]
N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(N,axis=1)/2;ok=(A>.002)&~glass;big=np.flatnonzero(ok);N=N/(2*A[:,None]+1e-20);lo,hi=P.min(1),P.max(1)
def free(p,d,L=6.):                                          # a ray from p along d starts in the open: nothing within 10 cm, and the first thing it meets shows its front (its back: p is inside a solid)
    q=p+d*L;k=np.flatnonzero((lo<=np.maximum(p,q)+1e-4).all(1)&(hi>=np.minimum(p,q)-1e-4).all(1)&~glass);a=P[k,0];e1=P[k,1]-a;e2=P[k,2]-a;h=np.cross(d,e2);t=(e1*h).sum(1);t=np.where(abs(t)<1e-12,1e-12,t);s=p-a;x=(s*h).sum(1)/t;c=np.cross(s,e1);y=(c@d)/t;z=(e2*c).sum(1)/t
    m=np.flatnonzero((x>=0)&(y>=0)&(x+y<=1)&(z>1e-5)&(z<L))
    if not len(m): return True
    m=m[np.argmin(z[m])];return z[m]>.1 and N[k[m]]@d<0
key=collections.defaultdict(list)
for j,r,o in zip(big,np.round(N[big]*60).astype(int).tolist(),np.einsum('ij,ij->i',N[big],P[big,0])):
    for c in {int(np.floor(o/.002)),int(np.floor(o/.002+.5))+10**7}: key[(*r,c)].append(j)
LY=[re.compile(x) for x in re.findall(r'/(.+?)/',re.search(r'const LAYERS = \[(.*)\];',open(H+'/../build/viewer/src/main.js').read())[1])] if '--all' not in sys.argv else []
lay=np.array([next((i for i,r in enumerate(LY) if r.search(m)),-9 if m else 0) for m in mt])[O]
Z={};done=set()
for js in key.values():
    if len(js)<2 or len(set(mt[O[js]]))<2: continue
    n=N[js[0]];a=np.cross(n,(0,0,1) if abs(n[2])<.9 else (1,0,0));a/=np.linalg.norm(a);b=np.cross(n,a);o=n@P[js[0],0];S=[Polygon(np.stack([P[j]@a,P[j]@b],1)) for j in js];ii,jj=STRtree(S).query(S)
    for i,j in zip(ii,jj):
        p,q=js[i],js[j]
        if i>=j or mt[O[p]]==mt[O[q]] or lay[p]!=lay[q]!=-9!=lay[p] or (p,q) in done or abs(n@(P[p,0]-P[q,0]))>.001: continue
        done.add((p,q));g=S[i].intersection(S[j])
        if g.area<.0005: continue
        c=g.representative_point();x=a*c.x+b*c.y+n*(n@P[p].mean(0))+n*.003
        if not free(x,n) or sum(free(x,d/np.linalg.norm(d)) for d in(n+a,n-a,n+b,n-b))<1: continue
        k=tuple(sorted((':'.join(u[O[p]]),':'.join(u[O[q]]))));z=Z.setdefault(k,[0,0,None,None]);z[0]+=g.area
        if g.area>z[1]: z[1]=g.area;z[2]=x.round(2).tolist();z[3]=n.round(2).tolist()
bad={k:z for k,z in Z.items() if z[0]>.01}
for k,z in sorted(bad.items(),key=lambda t:-t[1][0]): print(round(z[0],2),'m2',' = '.join(k),z[2],z[3])
print(len(bad),'pairs of surfaces flicker,',round(sum(z[0] for z in bad.values()),2),'m2');sys.exit(bool(bad))
