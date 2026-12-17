import bpy,math,os
from mathutils import Vector,Matrix
from pathlib import Path
p=Path(__file__).resolve().parent;s=bpy.context.scene
s.frame_set(172);s.eevee.taa_render_samples=8;s.render.engine='BLENDER_EEVEE';s.cycles.samples=6;s.cycles.max_bounces=4;s.cycles.use_denoising=True
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.use_sequencer=False;s.render.resolution_percentage=100
s.view_settings.exposure=.42
bpy.context.preferences.filepaths.save_version=0
group=bpy.data.collections.new('VOICE • Музыкант');s.collection.children.link(group)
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
import sys
with bpy.data.libraries.load(str(p.parent/'Glove-Teacher.blend')) as (a,b):
 b.collections=[n for n in a.collections if 'Правая рука' in n]
s.collection.children.link(b.collections[0])
# Rotate the gloved hand around the playing area, keeping fingertips close to the rails
pivot=bpy.data.objects.new('Ось правого запястья',None);group.objects.link(pivot)
pivot.location=(18,665,2)
for ob in b.collections[0].all_objects:
 if ob.parent is None:
  ob.parent=pivot;ob.location.y-=665
pivot.rotation_euler.z=1.08

for name in ['Рукав','Студия','Предплечье','Манжета']:
 o=s.objects.get(name)
 if o:o.hide_render=True;o.hide_viewport=True
for o in s.objects:
 if o.type=='LIGHT' and o.name in ['Софтбокс','Кант','Strip','Rim','Softbox','Key','Fill']:o.hide_render=True
cloth=mat('Хлопок уголь',(.021,.026,.036),.84)
trim=mat('Рибана',(.009,.012,.018),.78)
dark=mat('Глубокая тень',(.0004,.0005,.0006),1)
dark.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
def sun(n,vec,color,pow):
 l=bpy.data.lights.new(n,'SUN');l.energy=pow;l.color=color;l.angle=.33
 o=bpy.data.objects.new(n,l);group.objects.link(o);o.rotation_euler=Vector(vec).to_track_quat('Z','Y').to_euler()
sun('Blue',(1,-1,-.8),(.31,.64,1),5)
sun('Ember',(.2,1,-1),(1,.22,.11),3)
sun('Front',(.65,.52,1),(.83,.9,1),1.25)
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.009,.016,.029,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.6
tube('Худи',[(-340,510,-200,180,111),(-240,510,-200,189,129),(-221,512,-202,200,135),(-204,516,-210,215,142),(-173,513,-203,192,131),(-151,513,-202,209,138),(-107,510,-203,201,134),(50,510,-202,191,143),(186,515,-206,212,148),(264,522,-213,230,138),(315,524,-221,230,120),(347,521,-215,150,97),(374,516,-212,94,82)],cloth)
tube('Правый рукав',[(196,646,-150,65),(202,697,-143,78),(192,757,-129,70),(174,814,-108,61),(154,876,-79,60),(149,900,-65,62),(146,919,-49,56),(146,927,-24,54),(143,923,7,55),(136,910,36,56),(125,889,70,54),(112,865,93,50),(110,851,104,53),(103,843,108,46),(98,832,113,48),(92,817,117,42),(89,807,119,38)],cloth)
tube('Правая манжета',[(97,830,117,42,41),(96,825,118,44,43),(88,805,119,39,38),(80,786,117,37,33),(79,783,117,36,33)],trim)
def arm(y):
 e=281+(y-228)*.24
 return [(263,376,-220,77),(259,324,-244,99),(211,268,-242,86),(121,e-49,-252,77),(50,e-49,-249,72),(8,e-42,-248,75),(-17,e-36,-248,68),(-38,e-28,-245,73),(-85,e-18,-242,66),(-145,e,-228,72),(-156,e+4,-212,72),(-155,e*.78+y*.22,-211,65),(-143,e*.6+y*.4,-176,68),(-133,e*.43+y*.57,-141,56),(-132,e*.36+y*.64,-133,64),(-123,e*.27+y*.73+5,-111,55),(-112,e*.14+y*.86+9,-86,49),(-90,y+14,-51,35)]
left=tube('Левый рукав',arm(394.55),cloth);left.shape_key_add(name='Начало')
end=left.shape_key_add(name='У грифа');tmp=tube('temp',arm(228.55),cloth)
for v,h in zip(end.data,tmp.data.vertices):v.co=h.co
bpy.data.meshes.remove(tmp.data,do_unlink=True)
cuff=tube('Левая манжета',[(-111,7,-86,46,43),(-107,8,-79,48,43),(-80,13,-40,37,34),(-72,13,-35,35,32),(-70,13,-32,33,29)],trim)
cuff.parent=s.objects['Хват']
# Hood loft, rim and deeply recessed lining
head=bpy.data.objects.new('Кивок',None);group.objects.link(head);head.location=(335,506,-185)
before=set(group.objects)
N=48
def hood(name,rings,material):
 vs=[];fs=[]
 for i,(z,h,w,c,sl) in enumerate(rings):
  for j in range(N):
   t=2*math.pi*j/N;u=math.cos(t);v=math.sin(t)
   vs.append((c+h*u, w*v*(1+.14*u),z+sl*u))
   if i:
    a=(i-1)*N+j;b=(i-1)*N+(j+1)%N;fs.append((a,b,b+N,a+N))
 return mesh(name,vs,fs,material)
hood('Капюшон',[(-180,1,1,99,0),(-173,115,88,101,0),(-128,166,143,103,0),(-61,184,155,106,10),(13,180,147,102,26),(85,156,127,102,27),(119,140,112,104,21),(131,138,111,104,21),(137,133,105,104,21),(133,126,101,104,21),(124,126,101,104,21)],cloth)
hood('Подкладка',[(132,129,102,104,21),(115,123,99,104,19),(61,90,70,109,19),(42,1,1,107,0),(42,0,0,107,0)],dark)
for o in set(group.objects)-before:o.parent=head
for sign in [-1,1]:
 tube('Ворот',[(355,506+sign*112,-210,59),(353,506+sign*116,-131,55),(320,506+sign*76,-81,51),(299,506+sign*13,-62,42),(287,506-sign*64,-91,24)],cloth)
 y=506+sign*55
 cable('Шнур',[(305,y,-34),(280,y+sign*7,-31),(209,y+sign*12,-43),(139,y+sign*9,-43),(101-sign*11,y+sign*5,-40)],2.7,trim)
 tube('Наконечник',[(104-sign*11,y+sign*5,-40,3.4),(86-sign*11,y+sign*5,-40,3.4)],housing)
# Guitar strap over the left shoulder, attached behind the upper horn
strap=[(344,345,-279),(362,346,-208),(346,352,-147),(306,366,-97),(232,396,-59),(136,430,-38),(79,455,-31),(65,461,-31)]
vs=[];faces=[]
for i,(a,b1,c) in enumerate(strap):
 for side in (-1,1):vs.append((a+side*6,b1+side*23,c))
 if i:faces.append((2*i-2,2*i-1,2*i+1,2*i))
band=mesh('Ремень',vs,faces,trim)
band.modifiers.new('Толщина','SOLIDIFY').thickness=4
for side in [-1,1]:
 cable('Отстрочка',[(a+side*5,b1+side*19,c+2) for a,b1,c in strap],.72,housing)
# Preserve the instrument, hands and contact points in millimetres.
# Scale costume around the waist, fading the change out towards both wrists.
def fit(v,w=1):
 center=Vector((-50,545,0))
 return v+(center-v)*(.205*w)
for ob in group.objects:
 if ob.type=='LIGHT' or ob.parent or ob in [pivot,left] or ob.name.startswith('Правая манжета'):continue
 if ob.name.startswith('Правый рукав'):continue
 ob.location=fit(ob.location)
 ob.scale=(.815,)*3
 if ob==head:ob.scale=(.765,)*3
for k in left.data.shape_keys.key_blocks:
 for v in k.data:
  w=max(0,min(1,(v.co.x+126)/260))
  v.co=fit(v.co,w)
denim=mat('Деним',(.012,.018,.029),.81)
tube('Правое бедро',[(-249,597,-167,107),(-227,620,-95,109),(-203,622,-11,94),(-199,602,75,92),(-201,582,157,88),(-203,569,195,75)],denim)
tube('Левое бедро',[(-235,470,-142,104),(-240,393,-105,107),(-236,271,-53,99),(-222,151,3,89),(-218,105,30,84),(-222,95,50,78)],denim)
tube('Левая голень',[(-216,127,8,75),(-227,93,49,80),(-252,143,80,76),(-294,253,126,71),(-328,401,162,57),(-343,523,180,52),(-348,571,171,48)],denim)
tube('Правая голень',[(-206,602,133,84),(-196,568,202,88),(-216,526,235,86),(-255,458,258,78),(-317,348,244,64),(-367,238,211,50),(-369,182,195,49)],denim)
tube('Кроссовок',[(-371,236,212,42),(-368,192,207,54),(-368,123,200,49),(-361,56,209,40),(-353,32,222,27)],trim)
tube('Скамья',[(-439,984,-70,38,149),(-439,946,-70,39,152),(-438,755,-68,39,154),(-434,35,-50,39,155),(-434,12,-50,39,155)],trim)
cam=s.camera;cam.animation_data_clear();cam.data.lens=51;cam.data.clip_end=6000
for f in range(172,257):
 s.frame_set(f);u=(f-172)/84
 end.value=max(0,min(1,(394.55-s.objects['Хват'].location.y)/166));end.keyframe_insert('value',frame=f)
 head.rotation_euler=(.12+.05*math.sin(u*5),.23+.07*math.sin(u*math.pi*8),-.1);head.keyframe_insert('rotation_euler',frame=f)
 z=Vector((.045+.12*u,-.11+.32*u,1)).normalized();x=Vector((1,-.105,0)).cross(z).normalized()
 cam.rotation_quaternion=Matrix([x,z.cross(x),z]).transposed().to_quaternion()
 cam.location=Vector((77-91*u*u,485,0))+z*(1480-439*u*u)*51/36
 for prop in ['location','rotation_quaternion']:cam.keyframe_insert(prop,frame=f)
s.frame_set(172)
if 'full' in sys.argv:
 s.render.filepath='//Hood/sitting/'
 bpy.ops.wm.save_as_mainfile(filepath=str(p.parent/'VOICE-Player.blend'),compress=True)
 bpy.ops.render.render(animation=True)
else:
 s.render.resolution_percentage=45
 for f in [172,213,256]:
  s.frame_set(f);s.render.filepath=str(p/f'{f}.png');bpy.ops.render.render(write_still=True)









