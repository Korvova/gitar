from pathlib import Path
p=Path(__file__).resolve().parent
exec((p/'study.py').read_text().split("render('Base')")[0]+(p/'study.py').read_text().split("render('Clearer')")[1].split("render('Thin')")[0])
for ob in modes['COB']:ob.animation_data_clear();ob.hide_render=True
for key in old:
 mesh=s.objects[key].data
 verts=[v.co-Vector(T.col[2][:3])*.09 for v in mesh.vertices]
 faces=[list(reversed(list(f.vertices))) for f in mesh.polygons if f.normal.dot(Vector(T.col[2][:3]))<-.25]
 ob=layer('Guide '+key,(0,0,0),1,1,0,4.5)
 ob.matrix_world=Matrix.Identity(4)
 ob.data.clear_geometry();ob.data.from_pydata(verts,[],faces);ob.data.update()
render('Guide')
