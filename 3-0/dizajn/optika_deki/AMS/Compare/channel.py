import json,numpy as np,manifold3d as m
D=json.load(open('world.json'));A=json.load(open('../Assembly/meshes.json'))
T=np.array([[2**-.5,-.5,.5],[2**-.5,.5,-.5],[0,2**-.5,2**-.5]])
def box(x,y,z,l,w,h):
 return m.Manifold.cube([l,w,h],True).transform(np.column_stack((T,[75,519.4,18.8]+T@[x,y,z])))
cut=box(4,7.28,-16.28,37.9,2.84,2.12)+box(5,-7.42,-15.13,37.9,2.84,2.18)
out={}
for k in ['Outer_R','Black_R','Wing0_R','Holder_R','Lower_R','Upper_R','Seat0_R','Seat1_R','Pin_R']:
 v,f=(D if k in D else A)[k][-2:]
 a=m.Manifold(m.Mesh(np.array(v,'f'),np.array(f,'I')))
 print(k,(a^cut).volume())
 if k=='Outer_R':
  b=(a-cut).to_mesh()
  out[k]=[b.vert_properties.tolist(),b.tri_verts.tolist()]
json.dump(out,open('Compare/relief.json','w'))

wide=box(4,7.28,-16.28,37.5,5,1.7)+box(5,-7.42,-15.13,37.5,5,1.7)
for k in ['Outer_R','Black_R','Wing0_R','Holder_R','Pin_R']:
 v,f=(D if k in D else A)[k][-2:];a=m.Manifold(m.Mesh(np.array(v,'f'),np.array(f,'I')))
 print('5mm',k,(a^wide).volume())
# Opaque liner extends all the way to the outer rim, except the two optical windows.
v,f=out['Outer_R'];a=m.Manifold(m.Mesh(np.array(v,'f'),np.array(f,'I')))
ports=m.Manifold()
for x in [-4,12]:
 ports+=m.Manifold.cylinder(30,4.8,circular_segments=64).transform(np.column_stack((T,[75,519.4,18.8]+T@[x,-.35,-20])))
lens,rim=a.split(ports)
for k,g in [('Port',lens),('Rim',rim)]:
 b=g.to_mesh();out[k]=[b.vert_properties.tolist(),b.tri_verts.tolist()]
json.dump(out,open('Compare/relief.json','w'))
