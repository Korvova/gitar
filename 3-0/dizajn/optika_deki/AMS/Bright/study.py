from pathlib import Path
folder=Path(__file__).resolve().parent
trial=folder.parent/'Compare/trial.py'
exec(trial.read_text(encoding='utf-8-sig').split("render('Stencil')")[0].replace('Path(__file__).resolve().parent','trial.parent'))
p=folder
milk=s.objects['Upper_R'].data.materials[0]
old={k:s.objects[k].data for k in ['Lower_R','Upper_R']}
def optical(t,h):
 for b in milk.node_tree.nodes:
  if b.type in ('BSDF_TRANSLUCENT','BSDF_TRANSPARENT'):b.inputs[0].default_value=(*(math.sqrt(t*v) for v in (.97,1,1)),1)
  if b.type=='MIX_SHADER' and abs(b.inputs[0].default_value-.075)>.001:b.inputs[0].default_value=1-math.sqrt(1-h)
 milk['T_model']=t;milk['H_model']=h
render('Base')
optical(.88,.75);render('Clearer')
for name,(v,f) in json.load(open(p/'thin.json')).items():
 me=bpy.data.meshes.new(name+' 0.84');me.from_pydata(v,[],f);me.update();me.materials.append(milk)
 ob=s.objects[name];ob.data=me;ob.matrix_world=Matrix.Identity(4)
# A sensitivity estimate, not a measured transmission curve.
optical(.7**(.84/1.32),.96);render('Thin')
for ob in modes['COB']:
 for n in ob.data.materials[0].node_tree.nodes:
  if n.type=='EMISSION':n.inputs[1].default_value*=2
render('Double')
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Brightness.blend'),compress=True)
for ob in modes['COB']:ob.animation_data_clear();ob.hide_render=True
s.cycles.samples=12;render('Off')
def raw(f):
 im=bpy.data.images.load(str(f));return np.array(im.pixels[:]).reshape(420,960,4)[:,:,:3]
mask=raw(trial.parent/'Mask.exr');dark=raw(p/'Off.exr');report={}
for k in ['Base','Clearer','Thin','Double']:
 a=np.maximum((raw(p/(k+'.exr'))-dark)@np.array([.2126,.7152,.0722]),0)
 report[k]=[round(float(a[m].mean()),5) for m in [mask[:,:,0]>.8,mask[:,:,1]>.8,(mask[:,:,0]>.8)&(np.arange(960)<210)]]
print(report);(p/'metrics.json').write_text(json.dumps(report,indent=2))
