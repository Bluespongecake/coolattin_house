"""Registered plan geometry. Frame: metres, x along S front (W->E), y towards N front, origin SW corner of main block."""
import pickle,numpy as np
from shapely.ops import transform,unary_union
from shapely.geometry import box,Polygon,LineString
S1=8.965; R2=.9733; R3=1.0262
import os; HERE=os.path.dirname(os.path.abspath(__file__))
def f1(x,y): return (275.5-np.asarray(x))/S1,(np.asarray(y)-106.9)/S1
def f2(x,y): return (np.asarray(x)-853.9)/(S1*R2),(559.9-np.asarray(y))/(S1*R2)
N3=211.8/S1/(594.2-380.1)
def f3(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float)
    mx=(x-873.7)/(S1*R3);my=(594.2-y)*N3
    # West Wing piece fitted to its Floor 2 footprint
    X=lambda v:(v-853.9)/(S1*R2); Y=lambda v:(559.9-v)/(S1*R2)
    wx=X(768.)+(x-787.9)*(X(888.6)-X(768.))/(906.3-787.9)
    wy=Y(198.)+(y-208.3)*(Y(358.3)-Y(198.))/(376.3-208.3)
    ww=(y<377)&(x<921)
    return np.where(ww,wx,mx),np.where(ww,wy,my)
F0={1:f1,2:f2,3:f3}
# ---- wall positions corrected to the Matterport scan (SURVEY/scale.json, wall_faces_B.json). Tables: [plan face, scan face], metres.
# x is remapped by zone in y and y by zone in x; between zones (inside the spine walls) the two maps are blended, so walls stay straight.
XZ={2:[(7.29,[(0,0),(.93,.66),(13.06,13.01),(14.02,13.80),(22.87,22.96),(23.82,23.82)]),
       (8.30,[(0,0),(6.13,6.24),(13.53,13.45),(14.55,14.40),(23.82,23.82)]),(14.70,None),
       (15.73,[(0,0),(.96,.58),(7.45,7.83),(11.93,11.84),(14.16,14.26),(14.56,14.59),(17.34,17.46),(17.72,17.94),(22.78,22.97),(23.82,23.82)]),(22.6,None),(23.64,[(0,0),(23.82,23.82)])]}
YZ={2:[(7.45,[(0,0),(.92,.77),(7.29,7.32),(8.29,8.25),(14.80,14.86),(15.73,15.79),(22.60,22.45),(23.62,23.62)]),
       (8.40,[(0,0),(.92,.77),(7.29,7.32),(8.29,8.25),(14.80,14.86),(15.73,15.80),(22.41,22.48),(23.62,23.62)]),(13.53,None),
       (14.55,[(0,0),(.92,.77),(7.29,7.32),(8.56,8.25),(14.69,14.90),(15.73,15.84),(22.52,22.51),(23.62,23.62)])]}
XZ[3]=[(22.6,[(0, 0), (0.8, 0.68), (4.01, 3.92), (4.2, 4.04), (5.6, 5.5), (6.35, 6.26), (7.94, 7.81), (13.15, 13.03), (13.66, 13.42), (14.01, 13.84), (14.38, 14.25), (17.5, 17.42), (17.8, 17.63), (18.13, 17.97), (19.23, 19.08), (23.02, 22.93), (23.82, 23.82)]),(23.6,[(0,0),(23.82,23.82)])];YZ[3]=[(0,[(0, 0), (0.96, 0.77), (5.88, 5.72), (6.18, 5.93), (7.6, 7.36), (8.54, 8.26), (10.87, 10.59), (11.14, 10.79), (12.58, 12.26), (12.88, 12.48), (15.18, 14.86), (16.19, 15.78), (17.5, 17.12), (17.77, 17.28), (18.8, 18.41), (19.06, 18.54), (22.89, 22.42), (23.62, 23.6)]),(30,None)]
XZ[1]=[(7.4,[(0, 0), (1.03, 0.63), (5.46, 4.76), (6.52, 6.1), (13.79, 13.65), (18.76, 18.88), (19.36, 19.25), (22.76, 22.99), (23.82, 23.82)]),(8.25,[(0, 0), (5.54, 5.52), (6.39, 6.21), (11.25, 11.38), (23.82, 23.82)]),(14.75,None),(15.7,[(0, 0), (0.97, 0.58), (7.88, 7.09), (8.35, 8.42), (11.3, 11.51), (23.82, 23.82)]),(22.6,None),(23.6,[(0,0),(23.82,23.82)])];YZ[1]=[(0,[(0, 0), (1.04, 0.68), (7.36, 7.41), (8.29, 8.22), (10.53, 10.7), (10.93, 10.88), (12.97, 13.11), (13.28, 13.35), (14.74, 14.91), (15.62, 15.75), (22.18, 22.45), (23.62, 23.62)]),(30,None)]
def _m(t,v): a=np.array(t,float);return v+np.interp(v,a[:,0],a[:,1]-a[:,0],left=0,right=0)
def _z(Z,v,w):      # Z: (zone edge, table) in ascending order; table None = same as the one before
    T=[];last=None
    for e,t in Z: last=t or last;T.append((e,last))
    R=np.array([_m(t,v) for _,t in T]);E=np.array([e for e,_ in T]);k=np.clip(np.searchsorted(E,w)-1,0,len(E)-2);f=np.clip((w-E[k])/(E[k+1]-E[k]),0,1);n=np.arange(v.size)
    return R[k,n]*(1-f)+R[k+1,n]*f
def warp(i,x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);sh=x.shape;x=x.ravel();y=y.ravel()
    return ((_z(XZ[i],x,y) if i in XZ else x).reshape(sh),(_z(YZ[i],y,x) if i in YZ else y).reshape(sh))
F=F0      # openings are found on the plan as drawn; plan.py applies warp() to its results
def load(i):
    d=pickle.load(open(f'{HERE}/raw{i}.pkl','rb'))
    w=transform(lambda x,y,z=None:F[i](x,y),d['walls'].simplify(.05)).buffer(0)
    L=[(wd,np.column_stack(F[i](*np.array(p).T))) for wd,p in d['lines'] if len(p)>1]
    T=[(*[float(v) for v in F[i]((t[0]+t[2])/2,(t[1]+t[3])/2)],t[4]) for t in d['texts']]
    return w,L,T
