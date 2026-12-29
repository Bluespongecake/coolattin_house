"""vshots.py view... : the same views.json viewpoints, taken in the real viewer -> ren/v_<view>.jpg"""
import json,sys,subprocess,os
H=os.path.dirname(os.path.abspath(__file__));V=json.load(open(H+'/views.json'));a=[]
for n in sys.argv[1:]:
    v=V[n];p,t=v['pos'],v['to'];a+=[f"app.setMode('fly');app.look({json.dumps(p)},{json.dumps(t)})",'v_'+n]
print(subprocess.run(['node',H+'/shot.mjs',*a],capture_output=True,text=True).stdout[-3000:])
