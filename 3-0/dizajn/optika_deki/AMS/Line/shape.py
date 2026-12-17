from pathlib import Path
p=Path('Line').resolve()
exec(open('Bright/geometry.py').read().split('out={}')[0].replace("Path('Bright')","Path('Line')"))
outline=ctx['outline']
line=ctx['smooth'](ctx['poly']([[-34,6.7],[-14,5.0],[21,6.9],[40,14.6],[21,12.4],[-15,9.3]])^outline.offset(-1.15),.4)
out={}
for name,window in [('Line',line),('Full',outline.offset(-1.35))]:
 light,frame=g.split(extr(window)-wall.translate([0,0,-.84]))
 for label,part in [('Light',light),('Frame',frame)]:
  for side in ['R','L']:
   a=loc(part)
   if side=='L':a=a.mirror([1,0,0])
   b=a.to_mesh();out[name+label+side]=[b.vert_properties.tolist(),b.tri_verts.tolist()]
json.dump(out,open(p/'shapes.json','w'))
