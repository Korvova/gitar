import bpy,os,json,mathutils as mu
s=bpy.context.scene
data=json.load(open('Look/look.json'))
styles={}
s.cycles.samples=6
s.render.resolution_x=1000;s.render.resolution_y=332
for o in s.objects:
 if o.name.startswith(('Blade','Signature')):o.hide_render=True;o.hide_set(True)
 if o.type=='LIGHT':o.data.energy*=.32
for key in ['A','B','C','D']:
 c=bpy.data.collections.new('LIGHT   '+key);s.collection.children.link(c);styles[key]=c
for k,(v,f) in data.items():
 for side,suf in [(1,'_R'),(-1,'_L')]:
  me=bpy.data.meshes.new(k+suf)
  me.from_pydata([(side*x,y,z) for x,y,z in v],[],f if side==1 else [p[::-1] for p in f]);me.update()
  if k in styles:
   o=bpy.data.objects.new(k+suf,me);styles[k].objects.link(o)
   mat=bpy.data.materials.new(k+suf);mat.use_nodes=True
   b=mat.node_tree.nodes.get('Principled BSDF')
   b.inputs['Emission Color'].default_value=(.76,.93,1,1);b.inputs['Emission Strength'].default_value=14
   mat.diffuse_color=(.86,.95,1,1)
  else:
   o=s.objects[('LENS FrontLight' if k=='Shell' else 'Front0')+suf];mat=o.data.materials[0];o.data=me
  me.materials.append(mat)
  cent=mu.Vector([(max(p[i] for p in v)+min(p[i] for p in v))/2 for i in range(3)]);cent.x*=side
  me.transform(mu.Matrix.Translation(-cent));o.location=cent
def select(k):
 for j,c in styles.items():c.hide_render=c.hide_viewport=j!=k
def render(k,label,pos,d,w,h):
 select(k);o=s.camera;o.data.ortho_scale=w;o.location=mu.Vector(pos)+mu.Vector(d)*600;o.rotation_euler=(-mu.Vector(d)).to_track_quat('-Z','Y').to_euler()
 s.render.resolution_y=h;s.render.filepath=os.path.abspath('Look/'+k+label+'.png');bpy.ops.render.render(write_still=True)
for k in styles:render(k,'_pair',(0,528,11),(0,-1,.9),260,334)
for k in styles:render(k,'_side',(75,522,12),(.85,-1,.72),111,490)
select('A');s.camera=s.objects['Axial'];s.render.resolution_y=540
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Look/Guitar_Look.blend'),copy=True,compress=True)
