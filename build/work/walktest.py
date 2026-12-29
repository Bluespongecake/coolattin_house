"""walktest.py [build dir]: walk through every Main House L2/L3 door in the real viewer; lists the ones that stop the walker."""
import json,sys,subprocess,os,math
W=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M=json.load(open(W+'/work/model.json'));D=[]
for d in M['doors']:
    if d['wing']!='MainHouse' or d['floor'] not in(2,3) or d['ext']: continue
    a,b,ai,bi=d['a'],d['b'],d['ai'],d['bi'];c=[(a[k]+b[k]+ai[k]+bi[k])/4 for k in(0,1)];t=[b[0]-a[0],b[1]-a[1]];l=math.hypot(*t);n=[-t[1]/l,t[0]/l];dp=abs((ai[0]-a[0])*n[0]+(ai[1]-a[1])*n[1])/2
    D.append(dict(c=c,n=n,s=dp+.75,z=d['z0'],w=round(l,2)))
js='''const out=[];for(const d of %s){let ok=[];for(const s of [1,-1]){const st=[d.c[0]+d.n[0]*d.s*s,d.c[1]+d.n[1]*d.s*s,d.z+1.6],to=[d.c[0]-d.n[0]*d.s*s,d.c[1]-d.n[1]*d.s*s,d.z+1.6];app.setMode('walk');app.look(st,to);for(let i=0;i<40;i++)app.step(.05);app.look(st,to);app.keys.KeyW=true;for(let i=0;i<60;i++)app.step(.033);app.keys.KeyW=false;const p=app.cam.position;const q=((p.x-d.c[0])*d.n[0]+(-p.z-d.c[1])*d.n[1])*s;ok.push(+q.toFixed(2));}out.push(ok);}r=out'''%json.dumps(D)
r=subprocess.run(['node',W+'/work/shot.mjs',js,'-'],capture_output=True,text=True);L=[l for l in r.stdout.splitlines() if l.startswith('- [')]
if not L: sys.exit(r.stdout[-1500:]+r.stderr[-1500:])
R=json.loads(L[0][2:])[0];bad=[(d,q) for d,q in zip(D,R) if max(q)>-.05 or min(q)>-.3]
print(len(D),'doors,',len(D)-len(bad),'passable both ways')
for d,q in bad: print('  stopped at',[round(v,2) for v in d['c']],'z',d['z'],'width',d['w'],'end offsets',q)
