from pathlib import Path
p=Path(__file__).resolve().parent
study=p.parent/'Bright/study.py'
code=study.read_text(encoding='utf-8-sig')
exec(code.split("render('Base')")[0].replace("folder=Path(__file__).resolve().parent","folder=study.parent")+code.split("render('Clearer')")[1].split("render('Thin')")[0])
p=Path(__file__).resolve().parent
data=json.load(open(p/'model.json'))
for name in ['Rim','COB','White bed']:
 ob=s.objects[name];ob.animation_data_clear();ob.hide_render=ob.hide_viewport=True
white=s.objects['White bed'].data.materials[0]
for name,m in [('Rim',cover),('Bridge',white)]:
 v,f=data[name];me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();me.materials.append(m)
 ob=bpy.data.objects.new(name,me);s.collection.objects.link(ob)
for x,y,l,angle in data['spec']:
 ob=layer('HST',(x,y,-10.95),l,2.1,0,1950/(37.5*2.1))
 ob.matrix_world=T@Matrix.Translation((x,y,-10.95))@Matrix.Rotation(math.radians(angle),4,'Z')
render('Fit')
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Fit.blend'),compress=True)
