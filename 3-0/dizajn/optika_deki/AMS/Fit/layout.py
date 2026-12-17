exec(open('Compare/channel.py').read().split('cut=')[0])
parts={}
for k,d in {**A,**D}.items():
 v,f=d[-2:];v=(np.array(v)-[75,519.4,18.8])@T
 if np.any(v.min(0)>[43,18,6]) or np.any(v.max(0)<[-35,-12,-21]):continue
 a=m.Manifold(m.Mesh(np.array(v,'f'),np.array(f,'I')))
 parts[k]=a
 print(k,np.round(a.bounding_box(),1))
def piece(x,y,z,l,ang,w=3.1,h=2):
 return m.Manifold.cube([l,w,h],True).rotate([0,0,ang]).translate([x,y,z])
for k in ['Chips_R','Black_R','Outer_R']:
 print(k,[np.round(o.bounding_box(),1).tolist() for o in parts[k].decompose()][:8])
ignore='Glass_R DRL_R Smoke_R Flex_R Film_R Pixel_R Chips_R'.split()
def test(o):
 return {k:round((a^o).volume(),3) for k,a in parts.items() if k not in ignore and (a^o).volume()>.001}
for z in [-16,-13,-11,-9]:
 print(z,test(piece(4,9,z,62.9,5)),test(piece(33,5,z,12.9,60)),test(piece(5,-7.5,z,37.9,0)))
for x,y,ang in [(3,10.4,6),(3,10.6,5),(3,10.4,4),(3,10.8,4),(3,10.3,5),(3,10.3,6.5)]:
 o=piece(x,y,-12,62.9,ang,3.1,3.2)
 t=piece(34,5,-12,12.9,65,3.1,3.2)
 print(y,ang,test(o),test(t),(o^t).volume(),[round((o^a).volume(),2) for a in parts['Outer_R'].decompose()])
for y in [8.9,9.1,9.3,9.5]:
 o=piece(3.5,y,-11.45,62.9,4.5,3.15,2.7)
 t=piece(34,4.7,-11.45,12.9,65,3.15,2.7)
 print(y,test(o),test(t),(o^t).volume(),[round((o^a).volume(),2) for a in parts['Outer_R'].decompose()])
for x in [4,4.5,5,5.5,6]:
 o=piece(x,9.1,-11.55,62.9,4.5,3.1,2.5)
 t=piece(35,4.3,-11.55,12.9,65,3.1,2.5)
 print(x,test(o),test(t),(o^t).volume(),test(piece(x,9.1,-10.7,62.9,4.5,3.1,5)))
