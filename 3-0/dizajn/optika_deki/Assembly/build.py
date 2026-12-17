"""Run from optika_deki. Dimensions in mm. Read the saved meshes without modifying them."""
import json,numpy as np,manifold3d as m
from pathlib import Path
root=Path('Assembly')
M=m.Manifold
def mesh(vf):
 v,f=vf
 return M(m.Mesh(np.array(v,'f'),np.array(f,'I')))
def load(p):return json.load(open(p+'.json'))
D=list(load('deck').values())
F=load('Facet/parts'); A=load('Flow/front');B=load('Edge/edge');C=load('Clean/clean')
def cyl(r,h,p,axis=(0,0,1),n=32):
 a=np.array(axis,dtype=float);a/=np.linalg.norm(a)
 u=np.cross(a,[0,1,0] if abs(a[1])<.9 else [0,0,1]);u/=np.linalg.norm(u)
 return M.cylinder(h,r,circular_segments=n).transform(np.array([u,np.cross(a,u),a,p]).T)
def line(p,q,r):
 d=np.subtract(q,p);return cyl(r,np.linalg.norm(d),p,d)
def box(size,p):return M.cube(size,True).translate(p)
def unit(x):return np.array(x)/np.linalg.norm(x)
def at(T,p):return T@[*p,1]
U=unit([1,1,0]);Z=np.array([0,0,1]);W=np.array([.5,-.5,2**-.5])
T=np.array([U,np.cross(W,U),W,[75,519.4,18.8]]).T
u=unit([1,-.387,0]);w=unit([.387,1,0]);P=[88,869.62,0]-1.6*w+17.34*Z
X=unit(u-.14*Z);R=unit(.14*.545*u+.84*w+.545*Z)
Q=np.array([X,np.cross(X,R),R,P]).T
objects={};geo={}
def add(key,a,color,stage,delta=(0,0,0),side=0,part=0):
 assert a.status()==m.Error.NoError and a.volume()>0,key
 def one(k,b,s):
  geo[k]=b
  objects[k]=[color,stage,(np.array(delta)*[s or 1,1,1]).tolist(),s,part]
 if side:
  one(key+'_R',a,1);one(key+'_L',a.mirror((1,0,0)),-1)
 else:one(key,a,0)
for i in range(2):
 add('Floor'+str(i),mesh(D[7+i]),'dark',1)
 add('Core'+str(i),mesh(F['Core'+str(2+i)]),'frame',2,[0,0,75])
for i,j in enumerate([A['Panel'],F['Front1'],F['Rear0'],C['Housing']]):add('Wing'+str(i),mesh(j),'body',4,side=1,part=i)
def joint(name,p,axis,gap,part=-1):
 a=np.array(axis);p=np.array(p);s=p-gap*a
 bottom=part<0
 add('Insert'+name,cyl(1.99,5,p,a)-cyl(1.51,6,p-.5*a,a),'gold',1 if bottom else 4,-14*a,1,part)
 bolt=cyl(1.48,8,s,a)+cyl(2.75,3,s-3*a,a)-cyl(1.44,1.45,s-3.01*a,a,6)
 add('M3'+name,bolt,'steel',3 if bottom else 10,-(23 if a[2] else 18)*a,1,-1)
for y in [515,640,688,760,820]:joint('D'+str(y),[25,y,-26.35],[0,0,-1],2.66)
joint('End',[22,845.15,-4.2],[0,1,0],4.66)
for y,i in zip([520,600,680,730,770,830],[0,1,1,1,2,3]):
 for z in [-16.2,7.8]:joint('S%d_%d'%(y,z),[40.4,y,z],[1,0,0],3.91,i)
for j,(x,y,z) in enumerate([(46,580,-12),(104,580,-9),(46.7,748,-28),(46.7,748,2),(46,790,-12),(134,790,-8)]):
 r,h=(2,15) if y==748 else (1.5,11)
 add('Key'+str(j),cyl(r,h,[x,y-h/2,z],[0,1,0]),'teal',7,[0,0,0],1,1 if y<790 else 2)
for y,x in [(510,36.5),(585,36.5),(630,44.1),(660,36.5),(720,44.1),(760,36.5),(805,36.5)]:
 for k in [0,1]:add('Mag%d_%d'%(y,k),cyl(2.5,2,[x,y,17.95-2.06+2.12*k]),'steel',11 if not k else 12,[0,0,23 if not k else 62],1,-1)
for j in range(3):add('Top'+str(j),mesh(D[j+4]),'bronze',12,[0,0,62],0,j)
def front(k,g,c,d):add(k,g,c,5,W*d,1,0)
front('Board',mesh(F['FrontBoard']),'green',16)
front('Chips',mesh(F['FrontLED']),'amber',16)
front('Holder',mesh(F['Silver']),'steel',32)
for j,x in enumerate([-4,12]):
 # shoulder touches the PCB and the rear of the modelled optical cup
 ring=cyl(4.2,1.25,[x,-.35,-17.25])-cyl(3,2,[x,-.35,-17.4])
 front('Seat'+str(j),ring.transform(T),'dark',32)
 front('Beam'+str(j),M.cylinder(.3,4.648,4.748,circular_segments=32).translate([x,-.35,-10.75]).transform(T),'beam'+str(j),32)
front('Pin',mesh(F['FrontPins']),'teal',41)
front('Glass',mesh(A['Shell']),'glass',53)
front('DRL',mesh(A['A']),'white',53)
for k,col in [('PCB','green'),('RGB','amber')]:add(k,mesh(B[k]).translate(.15*R),col,6,15*R,1,3)
add('Edge',mesh(B['Upper']),'red',6,34*R,1,3)
# Harness centre lines, ending inside the wall. The connector and controller remain unspecified.
for j in [0,3]:
 if not j:
  v=unit([1,1,-.098]);w0=unit([.37,-.272,1]);x,_,z=[76,532,21.75]-23*v-16*w0
  pts=[at(T,[-13,2,-18.25]),at(T,[-13,2,-20]),at(T,[-14.34,3.4,-19.32]),[x,580,z],[x,610,z],[30,610,z]]
 else:
  x,_,z=[88,869.62,0]-23*u-16*w
  pts=[at(Q,[-19,0,-5.73]),at(Q,[-19,0,-8]),[x,810,z],[30,810,z]]
 if j==0:
  relief=line(pts[1],pts[2],1.8)+line(pts[2],pts[3],1.8)+M.sphere(1.8,24).translate(pts[2])
  panel=(geo['Wing0_R']-relief).trim_by_plane((1,0,0),40.41).simplify(.001)
  add('Wing0',panel,'body',4,side=1,part=0)
 cable=M()
 for p,q in zip(pts,pts[1:]):cable+=line(p,q,.87)+M.sphere(.87,12).translate(q)
 add('Cable'+str(j),cable,'copper',4,side=1,part=j)
for i in [0,1]:
 # small adhesive pads on the rear PCB bed, leaving the cable feed open
 add('Pad'+str(i),box([12,3.4,.15],[-8+i*22,0,-5.805]).transform(Q),'teal',6,15*R,1,3)
# Capillary adhesive under the rear pegs and the front PCB
for j,x in enumerate([-23.55,27.3]):
 add('Bond'+str(j),cyl(1.06,.4,[x,0,-5.8]).transform(Q),'teal',6,34*R,1,3)
# Export print candidates in the same convention as the parent set
import trimesh
for k in ['Wing0_R','Wing0_L','Seat0_R','Floor0','Floor1','Core0','Core1','Top0','Top1','Top2','Key2_R']:
 a=geo[k]
 if k.startswith('Wing'):a=a.rotate([-90,0,0])
 if k.startswith('Seat'):a=cyl(4.2,1.25,[0,0,0])-cyl(3,2,[0,0,-.2])
 if k.startswith('Key'):a=cyl(2,15,[0,0,0])
 b=a.translate(-np.array(a.bounding_box()[:3])).to_mesh()
 f=root/(k+'.stl')
 trimesh.Trimesh(b.vert_properties,b.tri_verts).export(f)
 print(k,trimesh.load_mesh(f).is_volume)
def audit():
 report=[];checks=0
 for k,a in geo.items():

  for l,b in geo.items():
   if k>=l:continue
   aa=np.array(a.bounding_box());bb=np.array(b.bounding_box())
   if any(aa[:3]>=bb[3:]-.0001) or any(bb[:3]>=aa[3:]-.0001):continue
   checks+=1
   vol=(a^b).volume()
   if vol>.002:report.append([k,l,round(vol,4)])
 print('checks',checks,'collisions',len(report),report[:25])
 (root/'audit.json').write_text(json.dumps([checks,report],indent=1))
audit()
payload={}
for k,b in geo.items():
 a=b.to_mesh();payload[k]=[objects[k],a.vert_properties.tolist(),a.tri_verts.tolist()]
(root/'meshes.json').write_text(json.dumps(payload,separators=(',',':')))
print(len(geo))


