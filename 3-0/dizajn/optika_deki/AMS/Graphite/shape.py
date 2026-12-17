from pathlib import Path
import manifold3d as m, json
p=Path(__file__).resolve().parent
def box(d,x,y,z):return m.Manifold.cube(d,True).translate([x,y,z])
cap=box([78,36,2.6],0,68.8,43.3)
for x in [-37.75,37.75]:cap+=box([2.5,36,18.6],x,68.8,33.6)
cap+=box([74,4,15],0,84.2,35)
assert len(cap.decompose())==1
mesh=cap.to_mesh()
(p/'cap.json').write_text(json.dumps([mesh.vert_properties.tolist(),mesh.tri_verts.tolist()]))
