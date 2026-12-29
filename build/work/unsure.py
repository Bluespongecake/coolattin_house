"""SURVEY/unsure_*.json -> viewer/assets/unsure.json. Drops doubts settled later (FIXED), and joinery's blanket entries for rooms that another survey saw."""
import json,glob,os,collections
H=os.path.dirname(os.path.abspath(__file__));S=os.environ.get('SURVEY',os.path.expanduser('~/Library/Mobile Documents/com~apple~CloudDocs/Projects/2023 B House/L&H/model/source/survey'))
R={r['code']:r for r in json.load(open(H+'/model.json'))['rooms']};EV={r['code']:r['spec'].get('evidence') for r in json.load(open(H+'/joinery.json'))['rooms']};out=[];seen=set()
OK=json.load(open(S+'/owner_confirmed.json'));FIXED=('north-west arch over the stair',*OK['remove'])            # settled by Survey B: open balcony; the rest by the owner
for f in ('A','B','C','stone','stairhall','D','joinery'):
    d=json.load(open(f'{S}/unsure_{f}.json'));d=d if isinstance(d,list) else next(v for v in d.values() if isinstance(v,list))
    for e in d:
        if any(k in e['code'] for k in FIXED): continue
        w=e.get('where');k=(e['code'],e['what'].lower()[:40])
        if k in seen: continue
        seen.add(k);fl=str(e.get('floor','')).lstrip('L')
        if e['code'] in R: fl=R[e['code']]['floor']
        if e['code'] in OK['names'] and e['code'] in R: e=dict(e,status='partial',why=f"The owner confirms this room: {OK['names'][e['code']].lower()}. Its fittings were not seen. "+e.get('why',''))
        st=e.get('status','none');why=e.get('why','')
        if EV.get(e['code']) in('seen','partial') and st!='partial' and 'whole' not in e['what']: why={'plan_only':'On the plan only. ','none':'No evidence. '}.get(st,'')+why;st='partial'     # a doubt about one item must not turn a photographed room red
        out.append(dict(code=e['code'],floor=fl,what=e['what'],where=w if isinstance(w,list) and len(w)==3 else None,status=st,why=why,src=f))
json.dump(out,open(H+'/../viewer/assets/unsure.json','w'),ensure_ascii=False)
print(len(out),collections.Counter(e['status'] for e in out),'rooms with nothing seen:',sorted({e['code'] for e in out if e['status']!='partial' and e['code'] in R}))
