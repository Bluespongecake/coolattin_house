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
F={1:f1,2:f2,3:f3}
def load(i):
    d=pickle.load(open(f'{HERE}/raw{i}.pkl','rb'))
    w=transform(lambda x,y,z=None:F[i](x,y),d['walls'].simplify(.05)).buffer(0)
    L=[(wd,np.column_stack(F[i](*np.array(p).T))) for wd,p in d['lines'] if len(p)>1]
    T=[(*[float(v) for v in F[i]((t[0]+t[2])/2,(t[1]+t[3])/2)],t[4]) for t in d['texts']]
    return w,L,T
