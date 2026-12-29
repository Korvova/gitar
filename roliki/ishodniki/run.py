# blender -b --factory-startup -P src/run.py -- ФИЛЬМ [кадры через запятую | all] [ширина]
import sys,importlib,bpy; from pathlib import Path
R=Path(__file__).resolve().parent; sys.path.insert(0,str(R)); import lib
a=sys.argv[sys.argv.index('--')+1:]; film=a[0]; w=int(a[2]) if len(a)>2 else 1280
c=lib.setup(w,w*9//16); F=importlib.import_module('f_'+film); shots=F.build(c)
n=round(shots[-1][1]*24); fr=range(n) if a[1]=='all' else [int(x) for x in a[1].split(',')]
out=R.parent/('kadry' if a[1]=='all' else 'proba')/film; out.mkdir(parents=True,exist_ok=True)
(out/'n.txt').write_text(str(n)); import json; (out/'ins.json').write_text(json.dumps([[s[0],s[1],*s[3]] for s in shots if isinstance(s[2],str) and s[2]!='kadry'])); (out/'sub.json').write_text(json.dumps([F.SUB,F.SLOGAN],ensure_ascii=False),encoding='utf-8'); last=None; import os
if os.environ.get('REV'): fr=reversed(fr)   # второй процесс навстречу первому
for f in fr:
    p=out/('%04d.jpg'%f)
    if a[1]=='all' and p.exists() and p.stat().st_size>2000: continue
    t=f/24; s=next(s for s in shots if t<s[1] or s is shots[-1])
    if isinstance(s[2],str): continue
    if s is not last: lib.show(*s[2]); last=s
    s[3](t-s[0],t); bpy.context.view_layer.update(); bpy.context.scene.render.filepath=str(p); bpy.ops.render.render(write_still=True)
print('GOTOVO',film,n)
