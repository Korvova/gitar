import trimesh as t, numpy as np
m=t.load('original.stl')
def box(lo,hi):
 a,b=np.array(lo),np.array(hi)
 return t.creation.box(b-a).apply_translation((a+b)/2)
def pin(x,d,z,h):
 return t.creation.cylinder(radius=d/2,height=h,sections=48).apply_translation((x,0,z+h/2))
def save(m,name):
 assert m.is_volume and m.body_count==1
 m.apply_transform(t.transformations.rotation_matrix(np.pi,[1,0,0]))
 m.apply_translation([0,0,-m.bounds[0,2]])
 m.export(name+'.stl')
 n=t.load(name+'.stl')
 print(name,n.is_volume,n.body_count,n.extents,n.volume)
base=t.boolean.difference([m,box([-6,-8,23.2],[6,8,26])]+[pin(x,2,22.1,2) for x in [-2.4,2.4]],engine='manifold')
save(base,'slider')
for d in [1.9,2,2.1]:
 pad=t.boolean.union([box([-4.25,-1.0,23.2],[4.25,1.6,24])]+[pin(x,d,22.3,1) for x in [-2.4,2.4]],engine='manifold')
 save(pad,'pad_%03d'%round(d*100))

s=['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="810" viewBox="0 0 1100 810"><rect width="100%" height="100%" fill="#f6f8fa"/><g font-family="Arial" fill="#153046">']
def label(x,y,txt,size=18):
 s.append(f'<text x="{x}" y="{y}" font-size="{size}">{txt}</text>')
def path(p,color,fill='none'):
 s.append('<path d="M'+' L'.join('%.2f %.2f'%tuple(q) for q in p)+f'" stroke="{color}" stroke-width="1.4" fill="{fill}" fill-rule="evenodd"/>')
def section(axis,pos,c,k):
 for name,color in [('slider','#a4c9dd'),('pad_200','#ffb74a')]:
  a=t.load(name+'.stl')
  a.apply_transform(t.transformations.rotation_matrix(np.pi,[1,0,0]))
  a.apply_translation([0,0,23.2 if name=='slider' else 24])
  edges=[list(map(tuple,e)) for e in t.intersections.mesh_plane(a,np.eye(3)[axis],np.eye(3)[axis]*pos).round(5)]
  while edges:
   p=edges.pop()
   while p[-1]!=p[0]:
    i=next(i for i,e in enumerate(edges) if p[-1] in e)
    e=edges.pop(i)
    p.append(e[1-e.index(p[-1])])
   p=np.array(p)
   path(np.c_[c+k*p[:,1-axis],150+k*(24-p[:,2])],'#13415e',color)
label(36,42,'01   /   Тележка первой дорожки     •     размеры в мм',26)
label(36,87,'Вдоль грифа   ·   x = 2,4   ·   +y вправо')
label(660,87,'Поперёк   ·   y = 0,3   ·   +x вправо')
section(0,2.4,314,43)
section(1,0.3,855,43)
for c,w,txt in [(314,[-1,1.6],'2,6'),(855,[-4.25,4.25],'8,5')]:
 l,r=[c+43*v for v in w]
 path([(l,144),(l,130),(r,130),(r,144)],'#52697c')
 label(c-10,124,txt)
label(36,433,'Ось доски   y = -4,6   /   z = 17,75')
label(36,462,'Площадка   y = -1…+1,6   /   z = 23,2…24')
label(655,433,'Штифты   x = ±2,4   /   &#216;2 x 0,9')
label(655,462,'Гнёзда   &#216;2 x 1,1   /   шаг 4,8')
label(36,525,'02   /   Поперечная схема хода     •     три положения одной тележки',24)
def rect(x,y,w,h,col):
 s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"/>')
rect(82,709,936,36,'#52697c')
rect(112.6,650,874.8,16,'#a4c9dd')
for x in [-21,0,21]:
 c=550+x*18
 rect(c-76.5,592,153,58,'#377291')
 rect(c-76.5,578,153,14,'#ffb74a')
 label(c-26,569,'x = '+str(x))
label(103,697,'Доска 48,6     •     по высоте схема условная     •     верх на 26 от низа плиты')
label(310,735,'Плита 52 x 2     /     x = -26…+26')
label(36,786,'Номинальный боковой запас у края 0,75. Привод и боковины не показаны.')
open('sections.svg','w',encoding='utf8').write(''.join(s)+'</g></svg>')


