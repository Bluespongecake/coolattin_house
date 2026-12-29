"""Flatten a wall/floor/ceiling patch seen in perspective.
rectify.py in.jpg out.jpg W H x0 y0 x1 y1 x2 y2 x3 y3   corners TL TR BR BL in source px; W H output px (keep the true aspect)."""
import sys,numpy as np
from PIL import Image
def rectify(im,q,W,H):
    A=[];b=[]
    for (X,Y),(x,y) in zip([(0,0),(W,0),(W,H),(0,H)],q):
        A+=[[X,Y,1,0,0,0,-x*X,-x*Y],[0,0,0,X,Y,1,-y*X,-y*Y]];b+=[x,y]
    return im.transform((W,H),Image.PERSPECTIVE,np.linalg.solve(np.array(A,float),np.array(b,float)),Image.BICUBIC)
if __name__=='__main__':
    a=sys.argv;v=list(map(float,a[5:13]));im=Image.open(a[1]).convert('RGB')
    rectify(im,list(zip(v[::2],v[1::2])),int(a[3]),int(a[4])).save(a[2],quality=93)
