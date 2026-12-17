import bpy,os,json,mathutils as mu
s=bpy.context.scene
for col in list(bpy.data.collections):
 if col.name.startswith('TAIL '):
  for o in list(col.objects):bpy.data.objects.remove(o,do_unlink=True)
  bpy.data.collections.remove(col)
for o in list(s.objects):
 if o.name.startswith(('RearBoard','RearLED','RearPins','LENS RearLight')):bpy.data.objects.remove(o,do_unlink=True)
v,f=json.load(open('Clean/clean.json'))['Housing']
for side,suf in [(1,'_R'),(-1,'_L')]:
 o=s.objects['Rear1'+suf];mat=o.data.materials[0]
 me=bpy.data.meshes.new('RearPlain'+suf);me.from_pydata([(side*x,y,z) for x,y,z in v],[],f if side==1 else [p[::-1] for p in f]);me.update()
 me.materials.append(mat);o.data=me
 cent=mu.Vector([(max(p[i] for p in v)+min(p[i] for p in v))/2 for i in range(3)]);cent.x*=side
 me.transform(mu.Matrix.Translation(-cent));o.location=cent
print([o.name for o in s.objects if o.name.startswith(('Rear','Cover','Bush','Strip','Mask','Pattern','Upper','Spacer','Pixels','PCB','RGB'))])
def view(label,pos,d,w,h):
 o=bpy.data.objects.new(label,bpy.data.cameras.new(label));s.collection.objects.link(o);o.data.type='ORTHO';o.data.clip_end=5000;s.camera=o;o.location=mu.Vector(pos)+mu.Vector(d)*600;o.rotation_euler=(-mu.Vector(d)).to_track_quat('-Z','Y').to_euler();o.data.ortho_scale=w
 s.render.resolution_y=h;s.render.filepath=os.path.abspath('Clean/'+label+'.png');bpy.ops.render.render(write_still=True)
view('Tail',(0,827,0),(.25,1,.87),336,490)
view('Detail',(65,833,0),(1,.68,.64),200,618)
view('Oblique',(0,664,0),(1,.76,1.33),525,805)
s.render.filepath='//view.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Clean/Guitar_Edge.blend'),copy=True,compress=True)

