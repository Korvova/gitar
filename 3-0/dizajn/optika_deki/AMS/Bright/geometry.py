from pathlib import Path
import json
# Load the original construction without writing through to any archived files.
p=Path('Bright').resolve()
source=Path('make.py').read_text(encoding='utf-8-sig').split('def plug')[0]
ctx={'__file__':str(Path('make.py').resolve())}
exec(source,ctx);ctx['loc']=ctx['env']['loc']
extr,wall,g,loc=[ctx[x] for x in ['extr','wall','g','loc']]
out={}
for name,a in [('Upper_R',ctx['top']),('Lower_R',ctx['bot'])]:
 # Thin central optical area. Retain the full flange outside the window.
 lip=extr(a.offset(.32,circular_segments=24).simplify(.012))^wall.translate([0,0,-.88])
 skin=(((extr(a)+lip)-wall.translate([0,0,-1.32]))^g)-(extr(a.offset(-.12))^wall.translate([0,0,-.84]))
 print(name,skin.volume(),len(skin.decompose()))
 v=loc(skin).to_mesh();out[name]=[v.vert_properties.tolist(),v.tri_verts.tolist()]
(p/'thin.json').write_text(json.dumps(out))


