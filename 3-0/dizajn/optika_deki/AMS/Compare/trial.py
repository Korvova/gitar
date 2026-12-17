import bpy,os,json,math,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
p=Path(__file__).resolve().parent
s=bpy.context.scene;s.camera=s.objects['Macro'];s.render.resolution_x=960;s.render.resolution_y=420;s.camera.data.shift_y=.07
s.cycles.samples=int(os.getenv('SPP','40'));s.cycles.sample_clamp_indirect=0;s.cycles.use_adaptive_sampling=False
s.render.image_settings.file_format='PNG';s.render.resolution_percentage=100
s.render.engine='CYCLES';s.cycles.use_denoising=True
for name in ['Chips_R','Pixel_R','Flex_R','Film_R']:s.objects[name].hide_render=True
for name in ['Contour LEDs','Projectors','Lower LEDs','Red LEDs']:
 m=bpy.data.materials.get(name)
 if m:m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=0
o=s.objects['Outer_R'];mat=o.data.materials[0]
v,f=json.load(open(p/'relief.json'))['Outer_R'];me=bpy.data.meshes.new('Shared pocket');me.from_pydata(v,[],f);me.update();me.materials.append(mat);o.data=me;o.matrix_world=Matrix.Identity(4)
T=Matrix(((2**-.5,-.5,.5,75),(2**-.5,.5,-.5,519.4),(0,2**-.5,2**-.5,18.8),(0,0,0,1)))
def layer(name,center,w,h,angle,power):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links
 b=n.get('Principled BSDF');b.inputs['Base Color'].default_value=(.82,.82,.82,1);b.inputs['Roughness'].default_value=.9
 if power:
  e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(.73,.89,1,1);e.inputs[1].default_value=power
  mix=n.new('ShaderNodeMixShader');l.new(n.new('ShaderNodeNewGeometry').outputs['Backfacing'],mix.inputs[0]);l.new(e.outputs[0],mix.inputs[1]);l.new(b.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('Material Output').inputs['Surface'])
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata([(x*w/2,y*h/2,0) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],[],[(0,1,2,3)])
 mesh.materials.append(m);ob=bpy.data.objects.new(name,mesh);s.collection.objects.link(ob)
 ob.matrix_world=T@Matrix.Translation(center)@Matrix.Rotation(math.radians(angle),4,'Y')
 return ob
modes={'RGB':[],'COB':[],'Bounce':[]}
for j,(cx,y,base,xs,power) in enumerate([(4,7.28,-17.25,[-12,0,12,20],1950),(5,-7.42,-15.9,[-10,4,21],1050)]):
 layer('White bed',(cx,y,base+.01),37.5,2.7,0,0)
 modes['COB'].append(layer('COB',(cx,y,base+1.06),37.5,2.1,0,power/(37.5*2.1)))
 for k,x in enumerate(xs):
  for mode,ang in [('RGB',0),('Bounce',121 if k%2==0 else -121)]:
   modes[mode].append(layer(mode,(x,y,base+1.06),1.6,1.6,ang,power/(len(xs)*2.56)))
# Three comparison frames with the same camera and ambient illumination
s.frame_end=3
for i,name in enumerate(modes,1):
 s.timeline_markers.new(name,frame=i)
 for mode,obs in modes.items():
  for ob in obs:
   ob.hide_render=ob.hide_viewport=mode!=name
   for attr in ['hide_render','hide_viewport']:ob.keyframe_insert(attr,frame=i)
s.frame_set(2);bpy.context.preferences.filepaths.save_version=0
pass
def render(name):
 s.render.filepath=str(p/(name+'.png'));bpy.ops.render.render(write_still=True)
 im=bpy.data.images['Render Result'];s.render.image_settings.file_format='OPEN_EXR';im.save_render(str(p/(name+'.exr')),scene=s);s.render.image_settings.file_format='PNG'
# Test the full blackout design with the two linear COB sources unchanged.
s.frame_set(2)
o.hide_render=True
cover=bpy.data.materials.new('Graphite liner');cover.use_nodes=True
cover.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.019,.031,.05,1)
for label,material in [('Port',mat),('Rim',cover)]:
 v,f=json.load(open(p/'relief.json'))[label];me=bpy.data.meshes.new(label);me.from_pydata(v,[],f);me.update();me.materials.append(material)
 new=bpy.data.objects.new(label,me);s.collection.objects.link(new)
render('Stencil')
s.camera=s.objects['Audience'];s.camera.data.lens=134;s.camera.location=(180,480,820)
s.camera.rotation_euler=(Vector((76,531,4))-s.camera.location).to_track_quat('-Z','Y').to_euler()
render('Angle')
raise SystemExit
for obs in modes.values():
 for ob in obs:ob.animation_data_clear();ob.hide_render=True
s.cycles.samples=12;render('Off')
def flat(name,color):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes
 a=n.new('ShaderNodeEmission');a.inputs[0].default_value=(*color,1)
 m.node_tree.links.new(a.outputs[0],n.get('Material Output').inputs[0]);return m
black=flat('Zero',(0,0,0))
for ob in s.objects:
 if ob.type=='MESH':
  for i in range(len(ob.data.materials)):ob.data.materials[i]=black
for k,c in [('Upper_R',(1,0,0)),('Lower_R',(0,1,0))]:s.objects[k].data.materials[0]=flat(k,c)
s.cycles.samples=3;s.cycles.use_denoising=False;render('Mask')
def raw(k):
 a=bpy.data.images.load(str(p/(k+'.exr')));return np.array(a.pixels[:]).reshape(420,960,4)[:,:,:3]
mask=raw('Mask');ref=raw('Off');report={}
for k in modes:
 bright=np.maximum((raw(k)-ref)@np.array([.2126,.7152,.0722]),0)
 report[k]={}
 for i,tag in enumerate(('upper','lower')):
  r=mask[:,:,i]>.8
  means=[bright[:,x:x+8][r[:,x:x+8]].mean() for x in range(0,960,8) if r[:,x:x+8].sum()>12]
  a,b=np.percentile(means,[10,90])
  report[k][tag]=dict(uniformity=round(float(a/b),3),mean=round(float(bright[r].mean()),4),samples=len(means))
print(report);(p/'metrics.json').write_text(json.dumps(report,indent=2))
