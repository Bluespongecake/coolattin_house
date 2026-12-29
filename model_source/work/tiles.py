import math,requests,io,sys
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
def xy(lat,lon,z):
    n=2**z;return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def get(url,z,lat0,lon0,lat1,lon1,out):
    x0,y0=map(int,xy(lat1,lon0,z));x1,y1=map(int,xy(lat0,lon1,z))
    im=Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256));bad=0
    def f(t):
        try:
            r=requests.get(url.format(z=z,x=t[0],y=t[1]),timeout=20,headers={'User-Agent':'geo-model/1.0'});return t,(r.content if r.ok else None)
        except Exception: return t,None
    with ThreadPoolExecutor(8) as p:
        for t,c in p.map(f,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]):
            if c: im.paste(Image.open(io.BytesIO(c)).convert('RGB'),((t[0]-x0)*256,(t[1]-y0)*256))
            else: bad+=1
    im.save(out);print(out,im.size,'origin tile',x0,y0,'z',z,'missing',bad)
E='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'
T='https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'
m=sys.argv[1]
if m=='dem': get(T,14,52.735,-6.535,52.775,-6.463,'geo/dem14.png')
if m=='site': get(E,17,52.7475,-6.5120,52.7610,-6.4880,'geo/sat17.png')
if m=='house': get(E,19,52.7540,-6.5025,52.7565,-6.4975,'geo/sat19.png')
