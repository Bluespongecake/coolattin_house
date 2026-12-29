import pymupdf,sys,json,pickle,numpy as np
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
P=__import__('os').environ['PLANS']+"/Coollattin Floor %d.pdf"
i=int(sys.argv[1]); pg=pymupdf.open(P%i)[0]
def flat(items):
    paths=[];cur=[]
    for it in items:
        k=it[0]
        if k=='l': pts=[it[1],it[2]]
        elif k=='c':
            a,b,c,d=[np.array(p) for p in it[1:5]]
            pts=[tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d) for t in np.linspace(0,1,9)]
        elif k=='re': r=it[1]; paths.append([(r.x0,r.y0),(r.x1,r.y0),(r.x1,r.y1),(r.x0,r.y1),(r.x0,r.y0)]); continue
        elif k=='qu': q=it[1]; paths.append([tuple(q.ul),tuple(q.ur),tuple(q.lr),tuple(q.ll),tuple(q.ul)]); continue
        pts=[tuple(map(float,p)) for p in pts]
        if cur and abs(cur[-1][0]-pts[0][0])+abs(cur[-1][1]-pts[0][1])<1e-3: cur+=pts[1:]
        else:
            if cur: paths.append(cur)
            cur=pts
    if cur: paths.append(cur)
    return paths
def arrow(g):      # dimension arrowhead: a tiny filled triangle, sometimes with an extra point on its base
    if g.geom_type!='Polygon' or g.area>1.7: return False
    r=np.array(g.simplify(.02).exterior.coords)
    if len(r)!=4: return False
    l=np.sort(np.hypot(*(r[1:]-r[:-1]).T));return l[0]/l[1]>.9 and 1.75<l[2]*l[2]/(2*g.area)<2.4     # equal sides, base twice the height
fills=[];lines=[]
for d in pg.get_drawings():
    ps=flat(d['items'])
    if 'f' in d['type']:
        g=None
        for p in ps:
            if len(p)<3: continue
            q=Polygon(p).buffer(0)
            g=q if g is None else g.symmetric_difference(q) # even-odd
        if g is not None and g.area>1e-6 and not arrow(g): fills.append(g)   # skip dimension arrowheads (small filled triangles)
    else:
        lines+= [(round(d.get('width') or 0,2),p) for p in ps]
walls=unary_union([f.buffer(.02) for f in fills])
texts=[(w[0],w[1],w[2],w[3],w[4]) for w in pg.get_text('words')]
pickle.dump(dict(walls=walls,lines=lines,texts=texts,rect=tuple(pg.rect)),open(f'work/raw{i}.pkl','wb'))
gs=sorted(getattr(walls,'geoms',[walls]),key=lambda g:-g.area)
print(i,len(fills),'wall polys',len(gs),[round(g.area,1) for g in gs[:12]],'bounds',walls.bounds,'lines',len(lines))
