import bpy,os,json,mathutils as mu
s=bpy.context.scene
s.cycles.samples=8
s.render.resolution_x=1120
data=json.load(open('Flow/front.json'));data.update({k:v for k,v in json.load(open('Edge/edge.json')).items() if k in ['Housing','Upper','PCB','RGB']})
col=bpy.data.collections.new('A3   Top');s.collection.children.link(col)
for c in bpy.data.collections:
 if c.name.startswith('LIGHT') and c.name[-1] in 'BCD':c.hide_render=c.hide_viewport=True
for obj in s.objects:
 if obj.name.startswith(('Mask','Pattern','Bush','Cover','Strip','Spacer','Pixels')):obj.location.z-=3.2
for k,(verts,f) in data.items():
 for side,suf in [(1,'_R'),(-1,'_L')]:
  name={'A':'A','Shell':'LENS FrontLight','Panel':'Front0','Housing':'Rear1'}.get(k)
  me=bpy.data.meshes.new(k+suf)
  me.from_pydata([(side*x,y,z) for x,y,z in verts],[],f if side==1 else [p[::-1] for p in f]);me.update()
  if name:
   o=s.objects[name+suf];mat=o.data.materials[0];o.data=me
  else:
   o=bpy.data.objects.new(k+suf,me);col.objects.link(o)
   if k=='Upper':mat=s.objects['Pattern3_R'].data.materials[0].copy();mat.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=4.5
   elif k=='Bar':mat=s.objects['Pattern3_R'].data.materials[0].copy()
   else:mat=s.objects['Mask3_R'].data.materials[0].copy()
  me.materials.append(mat)
  cent=mu.Vector([(max(p[i] for p in verts)+min(p[i] for p in verts))/2 for i in range(3)]);cent.x*=side
  me.transform(mu.Matrix.Translation(-cent));o.location=cent
def view(label,pos,d,w,h,up='Y'):
 cam=bpy.data.cameras.new(label);cam.type='ORTHO';cam.ortho_scale=w;cam.clip_end=5000
 o=bpy.data.objects.new(label,cam);col.objects.link(o);o.location=mu.Vector(pos)+mu.Vector(d)*600;o.rotation_euler=(-mu.Vector(d)).to_track_quat('-Z',up).to_euler();s.camera=o
 if label=='Top':o.rotation_euler=(0,0,-1.57079632679)
 s.render.resolution_y=h;s.render.filepath=os.path.abspath('Edge/'+label+'.png');bpy.ops.render.render(write_still=True)
view('Top',(0,667,0),(0,0,1),482,740,'X')
view('Detail',(88,849,3),(.9,1,.75),141,660)
view('Tail',(0,827,0),(.25,1,.87),336,490)
view('Rear',(0,846,0),(0,1,.16),309,390)
view('Oblique',(0,660,0),(1,.5,1.65),520,820)
s.camera=s.objects['Top'];s.render.resolution_y=740;s.render.filepath='//view.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Edge/Guitar_A3_Edge.blend'),copy=True,compress=True)
