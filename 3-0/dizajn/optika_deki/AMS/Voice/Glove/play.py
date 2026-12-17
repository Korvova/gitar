import bpy,math,os
from mathutils import Vector,Matrix
from pathlib import Path
p=Path(__file__).resolve().parent;s=bpy.context.scene
s.frame_set(356);s.eevee.taa_render_samples=5;s.render.engine='BLENDER_EEVEE';s.cycles.samples=6;s.cycles.max_bounces=4;s.cycles.use_denoising=True
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.use_sequencer=False;s.render.resolution_percentage=100
s.view_settings.exposure=.42
bpy.context.preferences.filepaths.save_version=0
group=bpy.data.collections.new('VOICE • Правая рука');s.collection.children.link(group)
def mat(n,c,rough=.45,metal=.0):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
skin=mat('Кисть • смуглая',(.47,.204,.112),.49)
nail=mat('Ногти',(.58,.293,.19),.36)
black=mat('Силикон',(.014,.016,.021),.48);housing=mat('Графит',(.057,.067,.085),.32,.42);wire=mat('Провод',(.009,.011,.012))
sleeve=mat('Манжета',(.009,.011,.015),.8)
silver=mat('Титан',(.19,.22,.25),.28,.7)
def stripe(n):
 m=mat(n,(.035,.17,.22))
 b=m.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(.022,.74,1,1);b.inputs['Emission Strength'].default_value=2;return m
def mesh(n,vs,fs,m,smooth=True):
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();me.materials.append(m)
 o=bpy.data.objects.new(n,me);group.objects.link(o)
 if smooth:
  for face in me.polygons:face.use_smooth=True
  mod=o.modifiers.new('Обвод','SUBSURF');mod.levels=2;mod.render_levels=2
 return o
def axes(t):
 t=Vector(t).normalized();v=Vector((0,1,0)).cross(t).normalized();u=t.cross(v).normalized();return u,v,t
def tube(n,pts,m):
 N=16;v=[];f=[]
 for i,k in enumerate(pts):
  c=Vector(k[:3]);u,w,t=axes(Vector(pts[min(i+1,len(pts)-1)][:3])-Vector(pts[max(0,i-1)][:3]))
  for j in range(N):
   a=j*2*math.pi/N;v.append(c+u*(k[3]*math.cos(a))+w*(k[-1]*math.sin(a)))
  if i:
   for j in range(N):
    a=(i-1)*N+j;b=(i-1)*N+(j+1)%N;f.append((a,a+N,b+N,b))
 f.extend([tuple(range(N)),tuple(range(len(v)-1,len(v)-1-N,-1))]);return mesh(n,v,f,m)
def block(n,c,d,m,r,rot=Matrix.Identity(3)):
 vs=[Vector(c)+rot@Vector((i*d[0]/2,j*d[1]/2,k*d[2]/2)) for k in (-1,1) for j in (-1,1) for i in (-1,1)]
 o=mesh(n,vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,4,6,2),(1,3,7,5)],m,False)
 mod=o.modifiers.new('Радиус','BEVEL');mod.width=r*.89;mod.segments=5;o.modifiers.new('Нормали','WEIGHTED_NORMAL');return o
def cable(n,pts,r,m):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=16;cu.bevel_depth=r;cu.bevel_resolution=3
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for k,c in zip(sp.bezier_points,pts):k.co=c;k.handle_left_type='AUTO';k.handle_right_type='AUTO'
 cu.materials.append(m);o=bpy.data.objects.new(n,cu);group.objects.link(o);return o
def band(n,c,t,r,depth,m):
 return tube(n,[(*(c+t*z),r+h) for z,h in [(-depth/2,-1),(-depth/2,0),(-depth/2+.8,0),(depth/2-.8,0),(depth/2,0),(depth/2,-1)]],m)
tube('Правая кисть',[(199,672,131,38,26),(152,669,123,33,24),(124,666,116,29,21),(98,664,110,32,19),(76,663,105,41,21),(51,665,101,44,18),(32,665,99,41,15),(23,666,96,36,11),(20,665,95,30,6)],skin)
tube('Рукав',[(540,702,232,68,56),(225,674,143,52,43),(188,672,130,54,39),(176,670,130,44,35),(169,670,126,50,37),(151,668,123,43,32),(140,667,121,39,29),(139,667,121,37,27)],sleeve)
band('Запястье',Vector((120,665,115)),Vector((-1,0,-.24)).normalized(),32,21,black).scale=(1,1,1)
tube('Лента на кисти',[(92,664,109,35,20),(90,664,109,38,22),(71,663,105,44,24),(56,664,102,46,23),(54,664,102,42,20)],black)
block('Корпус управления',(72,664,128),(49,64,12),black,5)
block('Крышка',(72,664,134),(44,59,6),housing,2.7)
block('Индикатор',(83,664,137),(2,24,1),stripe('Статус'),.45)
points=[[(87,646,103,18),(69,634,97,18),(54,625,85,15),(39,622,72,13),(27,624,61,11),(18,628,53,10),(13,630,50,7),(10,632,48,2)],
[(43,637,101,12),(27,635,99,11),(9,636,94,10),(-6,640,86,10),(-11,644,74,8.6),(-11,648,61,8),(-6,651,51,7.2),(-4,652,48,5),(-3,652,46,2)],
[(38,656,102,12),(20,655,100,11),(0,656,94,10),(-16,657,87,10),(-23,659,72,9),(-23,663,60,8),(-18,666,51,7.1),(-16,667,48,5),(-15,667,46,2)],
[(38,676,100,11),(19,676,99,10),(-2,676,94,9.6),(-17,676,86,9.4),(-25,678,73,8.4),(-29,680,61,7.8),(-30,682,51,7),(-30,682,48,5),(-30,682,46,2)],
[(44,693,98,10),(23,694,95,9),(5,695,90,8),(-7,697,82,8),(-10,698,72,7),(-7,699,59,6.7),(-3,698,55,5),(0,698,53,2)]]
for i,pts in enumerate(points):
 name=['Большой','Указательный','Средний','Безымянный','Мизинец'][i]
 sub=bpy.data.collections.new(name);group.children.link(sub)
 before=set(group.objects)
 tube(name,pts,skin)
 c=Vector(pts[-4][:3]);u,v,t=axes(Vector(pts[-3][:3])-Vector(pts[-5][:3]));rot=Matrix([u,t,v]).transposed()
 if i==4:
  pass
 else:
  rr=pts[-4][3]+1.35
  if i==0:c=c+t*6
  band('Кольцо '+name,c,t,rr,13.5,black)
  block('Вибромотор '+name,c+v*rr,(12,13,5.6),housing,2.65,rot)
  block('Метка '+name,c+v*(rr+2.79),(6.6,1.8,.55),stripe('Подсказка '+str(i)),.26,rot)
  guide=[(49,643+14*i,131),(28,pts[1][1],125)]
  if i==0:guide=[(59,633,130),(57,614,120),(39,615,98)]
  else:guide+=[(pts[3][0]-7,pts[3][1],104),(pts[4][0]-12,pts[4][1],83)]
  cable('Шлейф '+name,[*guide,c+v*(rr+1.5)-t*6],.86,wire)
  
 for o in set(group.objects)-before:sub.objects.link(o);group.objects.unlink(o)
s.frame_set(342)
def clamp(x):return max(0,min(1,x))
tracks=[[],[],[],[]]
for start in [16,32]:
 for beat,num in zip([0,1,2,3.5,4.5,5.5,6.2,8,9,10,11.5,12.5],[5,4,2,6,4,3,2,5,4,1,3,6]):
  i=0 if num>=4 else 4-num
  tracks[i].append((1+round((.08+(start+beat)*60/136)*24),num))
def key(obj,attr,value,f):
 setattr(obj,attr,value);obj.keyframe_insert(attr,frame=f)
def pulse(f,c,w):return max(0,1-abs(f-c)/w)
def animate(obj,i,full=False):
 if not obj.data.shape_keys:obj.shape_key_add(name='Basis')
 for ix,vec in enumerate([Vector((1,0,0)),Vector((0,0,1))]):
  k=obj.shape_key_add(name=('Ход ' if ix==0 else 'Щипок ')+str(i));k.slider_min=-10;k.slider_max=10
  for pt in k.data:
   v=pt.co
   if full:
    x,y,z=v;part=0 if y<632 or (y<638 and x>3 and z<82) else 1 if y<658-(z-50)*.28 else 2 if y<674-(z-50)*.15 else 3 if y<690 else 4
    if i!=part:continue
   w=clamp((100-v.z)/41)
   if obj.type=='CURVE':pt.handle_left+=vec*w;pt.handle_right+=vec*w
   pt.co+=vec*w
  seq=tracks[i]
  for f in range(163,493):
   a=0;z=2.5
   for fr,n in seq:
    amp=pulse(f,fr-1,4)
    z-=amp*(6.65 if i!=0 else 7.9)
    a+=(-3*pulse(f,fr+1,3)+2*pulse(f,fr-2,3))*(1 if i else -1)
    if i==0:a+=(n-5)*11.7*pulse(f,fr,8)
   key(k,'value',a if ix==0 else z,f)
for i,sub in enumerate(group.children):
 if i>=4:break

 for ob in sub.objects:animate(ob,i)
 m=bpy.data.materials['Подсказка '+str(i)].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
 for f in range(163,493):
  val=max(pulse(f,t-3,3.7) for t,n in tracks[i])
  key(m,'default_value',.15+6*val,f)
d=bpy.data.cameras.new('Учитель');cam=bpy.data.objects.new('Учитель',d);s.collection.objects.link(cam);cam.rotation_mode='QUATERNION';d.lens=65;d.clip_end=5000
s.camera=cam
for f in range(342,385):
 q=(f-342)/42;target=Vector((52,665,82))
 z=Vector((-415,-171+235*q,305-77*q)).normalized()
 x=Vector((1,0,.4)).cross(z).normalized()
 key(cam,'location',target+z*(702-60*q),f)
 key(cam,'rotation_quaternion',Matrix([x,z.cross(x),z]).transposed().to_quaternion(),f)
s.frame_start=342;s.frame_end=384;s.frame_set(363)
s.render.filepath='//Glove/frames/'
bpy.ops.wm.save_as_mainfile(filepath=str(p.parent/'Glove-Teacher.blend'),compress=True)
for f in [363,342,382]:
 s.frame_set(f);s.render.filepath=str(p/('teacher%d.png'%f));bpy.ops.render.render(write_still=True)

s.render.filepath='//Glove/frames/'
bpy.ops.render.render(animation=True)
