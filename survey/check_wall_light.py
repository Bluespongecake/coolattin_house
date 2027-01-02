#!/usr/bin/env python3
"""Does the baked light jump where two pieces of one plane meet? survey/check_wall_light.py [uncompressed.glb, default build/out/house_raw.glb] [-v] [x y z r: list the corners there]
A joint: two corners of the same kind of surface (wall, floor, ceiling; the same paint) under 3 cm apart, in one plane within 1 cm, whose light differs by more than 12 % (a corner with no light at all is buried in another wall). Counted per surface and place (1 m)."""
import sys,os,json,struct,collections,numpy as np
from scipy.spatial import cKDTree
H=os.path.dirname(os.path.abspath(__file__));A=[a for a in sys.argv[1:] if a!='-v'];f=A.pop(0) if A and A[0].endswith('.glb') else H+'/../build/out/house_raw.glb'
b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:];T={5126:'<f4',5123:'<u2',5121:'u1',5120:'i1'}
def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];k={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']];t=np.dtype(T[a['componentType']]);s=v.get('byteStride',k*t.itemsize);o=v.get('byteOffset',0)+a.get('byteOffset',0)
    r=np.ndarray((a['count'],k),t,B,o,(s,t.itemsize)).astype(float);return r/np.iinfo(t).max if a.get('normalized') else r
P=[];N=[];C=[];M=[]
for nd in J['nodes']:
    if 'mesh' not in nd or 'matrix' in nd or 'rotation' in nd or 'scale' in nd: continue
    if not any(k in nd['name'] for k in('_Walls','_FloorSlab','_CeilingSlab')): continue
    for q in J['meshes'][nd['mesh']]['primitives']:
        m=J['materials'][q['material']]['name'];a=q['attributes']
        if 'COLOR_0' not in a or not m.startswith(('jw_','je_','jc','jb_','plaster','ceiling','boards','flags')): continue
        p=acc(a['POSITION'])+np.array(nd.get('translation',(0,0,0)));P.append(p);N.append(acc(a['NORMAL']));C.append(acc(a['COLOR_0'])[:,:3].mean(1));M+=[m]*len(p)
P=np.concatenate(P)[:,[0,2,1]]*(1,-1,1);N=np.concatenate(N)[:,[0,2,1]]*(1,-1,1);C=np.concatenate(C);M=np.array(M)
if len(A)==4:
    x=np.array(A[:3],float);i=np.flatnonzero(np.linalg.norm(P-x,axis=1)<float(A[3]))
    for l in sorted({(*P[j].round(3).tolist(),*N[j].round(2).tolist(),round(float(C[j]),3),str(M[j])) for j in i}): print(l)
    sys.exit()
import shapely                                               # only what stands open in a room, and both corners in the same one: a joint at a door sill or inside a wall is no fault
Q=P+N*.05;RM=np.full(len(P),-1)
for n_,r in enumerate(json.load(open(H+'/../build/work/model.json'))['rooms']):
    k=(P[:,2]>r['z0']-.05)&(P[:,2]<r['z1']+.05)&(RM<0);k=np.flatnonzero(k);RM[k[shapely.contains_xy(shapely.Polygon(r['poly'],r['holes']).buffer(-.03),Q[k,0],Q[k,1])]]=n_
i,j=cKDTree(P).query_pairs(.03,output_type='ndarray').T;k=((N[i]*N[j]).sum(1)>.98)&(np.abs(((P[i]-P[j])*N[i]).sum(1))<.01)&(M[i]==M[j])&(np.minimum(C[i],C[j])>.003)&(RM[i]==RM[j])&(RM[i]>=0);i,j=i[k],j[k];d=np.abs(C[i]-C[j])/(np.maximum(C[i],C[j])+.02);k=d>.12
S=collections.Counter();W={}
for a,e in zip(i[k],d[k]):
    up='floor' if N[a,2]>.9 else 'ceiling' if N[a,2]<-.9 else 'wall';q=(up,*np.floor(P[a]).astype(int).tolist())
    if q not in W or W[q][0]<e: W[q]=(round(float(e),2),P[a].round(2).tolist(),str(M[a]))
for q,v in sorted(W.items(),key=lambda t:-t[1][0]) if '-v' in sys.argv else []: print(q[0],*v)
print(len(i),'joints,',len(W),'places with a jump of light',dict(collections.Counter(q[0] for q in W)),'| largest',max((v[0] for v in W.values()),default=0));sys.exit(bool(W))
