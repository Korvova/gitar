import bpy,os,json,mathutils as mu
s=bpy.context.scene
data=json.load(open('Tail/tail.json'))
s.cycles.samples=9;s.render.resolution_x=1160
for o in list(s.objects):
 if o.name.startswith(('LENS RearLight','RearBoard','RearLED','RearPins')):o.hide_render=True;o.hide_set(True)
 if o.type=='LIGHT':o.data.energy*=.81
def coll(name):
 c=bpy.data.collections.new(name);s.collection.children.link(c);return c
styles={k:coll('TAIL   '+k) for k in '1234'}
common=coll('TAIL   Body')
for k,(v,f) in data.items():
 for side,suf in [(1,'_R'),(-1,'_L')]:
  me=bpy.data.meshes.new(k+suf)
  me.from_pydata([(side*x,y,z) for x,y,z in v],[],f if side==1 else [p[::-1] for p in f]);me.update()
  if k=='Housing':
   o=s.objects['Rear1'+suf];mat=o.data.materials[0];o.data=me
  else:
   o=bpy.data.objects.new(k+suf,me);styles.get(k[-1],common).objects.link(o)
   mat=bpy.data.materials.new(k+suf);mat.use_nodes=True
   n=mat.node_tree.nodes;l=mat.node_tree.links;b=n.get('Principled BSDF')
   dark=(.136,.185,.27,1) if k.startswith("Mask") or k=="Bush" else (.018,.035,.060,1)
   b.inputs['Base Color'].default_value=dark;mat.diffuse_color=dark
   if k=='Cover':
    b.inputs['Roughness'].default_value=.14
    mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.78
    tr=n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(1,.96,.99,1)
    l.new(b.outputs[0],mix.inputs[1]);l.new(tr.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('Material Output').inputs[0])
    mat.diffuse_color=(.32,.01,.01,.25)
   if k.startswith('Pattern'):
    b.inputs['Emission Color'].default_value=(1,.006,.002,1);b.inputs['Emission Strength'].default_value=7
    mat.diffuse_color=(1,.01,.01,1)
  me.materials.append(mat)
  cent=mu.Vector([(max(p[i] for p in v)+min(p[i] for p in v))/2 for i in range(3)]);cent.x*=side
  me.transform(mu.Matrix.Translation(-cent));o.location=cent
def select(k):
 for j,c in styles.items():c.hide_render=c.hide_viewport=j!=k
cam=bpy.data.cameras.new('Tail');cam.type='ORTHO';cam.clip_end=6000;o=bpy.data.objects.new('Tail',cam);common.objects.link(o);s.camera=o
def render(k,label,pos,d,w,h):
 select(k);o.data.ortho_scale=w;o.location=mu.Vector(pos)+mu.Vector(d)*600;o.rotation_euler=(-mu.Vector(d)).to_track_quat('-Z','Y').to_euler()
 s.render.resolution_y=h;s.render.filepath=os.path.abspath('Tail/'+k+label+'_blue.png');bpy.ops.render.render(write_still=True)
for k in styles:render(k,'_pair',(0,856,0),(0,1,.19),312,345)
for k in '1':render(k,'_angle',(89,867,0),(.86,1,.38),103,405)
render('1','_body', (0,687,0),(.56,1.3,1.08),492,850)
o.data.ortho_scale=320;o.location=(0,1456,127);o.rotation_euler=(-mu.Vector((0,1,.22))).to_track_quat('-Z','Y').to_euler()
s.render.resolution_y=490
s.render.filepath='//TailView.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Tail/Guitar_Tail_Blue.blend'),copy=True,compress=True)
