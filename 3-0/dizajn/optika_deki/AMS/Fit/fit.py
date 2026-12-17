exec(open('Compare/channel.py').read().split('cut=')[0])
parts={}
for k,d in {**A,**D}.items():
 v,f=d[-2:];v=(np.array(v)-[75,519.4,18.8])@T
 if np.any(v.min(0)>[43,18,6]) or np.any(v.max(0)<[-35,-12,-21]):continue
 a=m.Manifold(m.Mesh(np.array(v,'f'),np.array(f,'I')))
 parts[k]=a
def piece(x,y,z,l,ang,w=3.1,h=2):
 return m.Manifold.cube([l,w,h],True).rotate([0,0,ang]).translate([x,y,z])
ignore='Glass_R DRL_R Smoke_R Flex_R Film_R Pixel_R Chips_R'.split()
def test(o):
 return {k:round((a^o).volume(),3) for k,a in parts.items() if k not in ignore and (a^o).volume()>.001}
spec=[[4.4,9.15,62.5,4.5],[35,3.8,12.5,65]]
def items(z,d,w,h):return [piece(x,y,z,l+d,ang,w,h) for x,y,l,ang in spec]
a,b=items(-11.1,.4,3.1,3.4)
print(test(a),test(b),(a^b).volume())
base=sum(items(-12.4,.4,3.1,.8),m.Manifold())+piece(35,10.6,-12.4,4,65,2.8,.8)
print('base',test(base),len(base.decompose()))
v,f=json.load(open('Compare/relief.json'))['Rim']
rim=m.Manifold(m.Mesh(np.array((np.array(v)-[75,519.4,18.8])@T,'f'),np.array(f,'I')))
slot=sum(items(-10.7,.4,3.1,2.6),m.Manifold())
out={'spec':spec}
for name,g in [('Rim',rim-slot-base),('Bridge',base)]:
 q=g.transform(np.column_stack((T,[75,519.4,18.8]))).to_mesh()
 out[name]=[q.vert_properties.tolist(),q.tri_verts.tolist()]
 print(name,len(g.decompose()))
json.dump(out,open('Fit/model.json','w'))
print([round(v.volume(),3) for v in (rim-slot-base).decompose() if abs(v.volume())>.01])
