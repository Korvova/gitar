import bpy,math,os
from mathutils import Vector,Matrix
from pathlib import Path
p=Path(__file__).resolve().parent;s=bpy.context.scene
s.frame_set(356);s.eevee.taa_render_samples=7;s.render.engine='BLENDER_EEVEE';s.cycles.samples=6;s.cycles.max_bounces=4;s.cycles.use_denoising=True
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.use_sequencer=False;s.render.resolution_percentage=100
s.view_settings.exposure=.42
bpy.context.preferences.filepaths.save_version=0
group=bpy.data.collections.new('VOICE • Левая рука');s.collection.children.link(group)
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
import sys
root=bpy.data.objects.new('Хват',None);group.objects.link(root)
tube('Предплечье',[(-260,108,-114,45,36),(-115,39,-55,37,30),(-81,19,-40,32,25),(-79,18,-39,32,25)],sleeve)
tube('Манжета',[(-100,31,-49,34,27),(-99,30,-48,35,28),(-72,14,-36,31,24),(-71,13,-36,30,23)],black)
tube('Ладонь',[(-106,32,-48,24,18),(-76,15,-37,28,20),(-59,4,-25,38,24),(-46,0,-15,39,23),(-29,0,-23,36,17),(-5,1,-23,28,14),(7,0,-24,16,6)],skin)
tube('Большой',[(-43,-16,-30,17),(-22,-19,-24,17),(-4,-21,-17,13),(18,-18,-14,10),(34,-13,-11,10),(39,-10,-2,9),(39,-8,9,8.7),(38,-7,14,7),(37,-6,17,4),(37,-6,18,.6)],skin)
for n,v,power,c in [('Софтбокс',(-.4,.48,1),1.55,(1,.88,.79)),('Кант',(.55,-1,-.18),2.2,(.63,.8,1))]:
 light=bpy.data.lights.new(n,'SUN');light.energy=power;light.angle=.42;light.color=c
 lamp=bpy.data.objects.new(n,light);group.objects.link(lamp);lamp.rotation_euler=Vector(v).to_track_quat('Z','Y').to_euler()
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.dof.use_dof=False;cam.rotation_mode='QUATERNION';cam.data.type='PERSP';cam.data.lens=55
objs=[bpy.data.objects['telezhka'+k] for k in ['1','2','2_zerk','1_zerk']]
def position(o):
 vs=[o.matrix_world@Vector(v) for v in o.bound_box]
 return Vector((sum(v.x for v in vs)/8,sum(v.y for v in vs)/8,max(v.z for v in vs)))
ranges=[(172,256),(385,426)]
targets={}
for a,b in ranges:
 for f in range(a,b+1):
  s.frame_set(f);t=[position(o) for o in objs];mid=sum(v.y for v in t)/4
  root.location.y=mid;root.keyframe_insert('location',frame=f)
  targets[f]=[(v.x,v.y-mid,v.z) for v in t]
  u=(f-a)/(b-a)
  z=Vector((-.42+.53*u,.48-.86*u,1) if a==172 else (.87,-.62+1.06*u,.93)).normalized()
  x=Vector((1,0,0)).cross(z).normalized()
  cam.rotation_quaternion=Matrix([x,z.cross(x),z]).transposed().to_quaternion()
  cam.location=Vector((-8,mid,12))+z*((290-54*u if a==172 else 266)*55/36)
  for prop in ['location','rotation_quaternion']:cam.keyframe_insert(prop,frame=f)
print('TARGETS',targets[172],flush=True)
def path(i,t):
 x,y,z=t
 A=Vector((-45,y*1.23,6))
 C=Vector((x,y,z+6))
 D=C+Vector((-6-.22*x,0,17))
 d=D-A;l=d.length;r=[42,45,43,36][i];w=[28,30,29,24][i]
 q=(l*l+r*r-w*w)/(2*l)
 B=A+d*(q/l)+Vector((-d.z,0,d.x)).normalized()*math.sqrt(max(0,r*r-q*q))
 radius=[7.3,7.5,7.1,6.5][i]
 return [(-44,A.y,-20,9),(-45,A.y,-6,9),(*A,8.6),(*A.lerp(B,.45),8),(*A.lerp(B,.86),radius),(*B,radius+.5),(*B.lerp(D,.2),radius),(*B.lerp(D,.78),6.6),(*D,6.8),(*D.lerp(C,.34),6.45),(*C,6.35),(x,y,z+3,5.6),(x,y,z+.4,3.8),(x,y,z-.12,1.4)]
for i,label in enumerate(['Указательный','Средний','Безымянный','Мизинец']):
 finger=tube(label,path(i,targets[172][i]),skin);finger.shape_key_add(name='Основа')
 plate=tube('Ноготь '+label,[(0,0,-5,.4,.1),(0,0,-4.8,4,.6),(0,0,1,4.6,1),(0,0,5,3.7,.65),(0,0,6,.5,.1)],nail)
 for f,ts in targets.items():
  x,y,z=ts[i];pts=path(i,ts[i])
  k=finger.shape_key_add(name=str(f),from_mix=False)
  tmp=tube('temp',pts,skin)
  for v,h in zip(k.data,tmp.data.vertices):v.co=h.co
  bpy.data.meshes.remove(tmp.data,do_unlink=True)
  for j,val in [(-1,0),(0,1),(1,0)]:k.value=val;k.keyframe_insert('value',frame=f+j)
  angle=math.atan2(6+.22*x,17)
  plate.location=(x+5.95*math.cos(angle)-4*math.sin(angle),y,z+6+4*math.cos(angle)+5.95*math.sin(angle))
  plate.rotation_euler.y=-angle
  for prop in ['location','rotation_euler']:plate.keyframe_insert(prop,frame=f)
for o in group.objects:
 if o!=root:o.parent=root
s.render.image_settings.file_format='PNG'
s.frame_start=172;s.frame_end=256;s.frame_set(172)
if 'full' in sys.argv:
 s.render.filepath='//Left/frames/'
 bpy.ops.wm.save_as_mainfile(filepath=str(p.parent/'Left-Hand.blend'),compress=True)
 for a,b in ranges:
  s.frame_end=b;s.frame_start=a;bpy.ops.render.render(animation=True)
else:
 s.render.resolution_percentage=45
 for f in [172,233,385]:
  s.frame_set(f);s.render.filepath=str(p/f'{f}.png');bpy.ops.render.render(write_still=True)

