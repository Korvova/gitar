src=open('facet.py',encoding='utf-8-sig').read()
exec(src[:src.index('def blade')].replace("os.chdir('Facet')","os.chdir('Clean')"))
exec(src[src.index('for i in (3,2)'):src.index(' wire=loc')].replace('(3,2)','(3,)'))
T[:,1]*=-1
def polygon(pts):
 if sum(x*q-y*p for (x,y),(p,q) in zip(pts,pts[1:]+pts[:1]))<0:pts=pts[::-1]
 return m.CrossSection([np.array(pts,dtype='float64')])
def extr(p,z,h):return p.extrude(h).translate((0,0,z))
def bevel(p,r):return p.offset(-r).offset(r,circular_segments=48)
def output(name,a):
 assert a.status()==m.Error.NoError and len(a.decompose())==1
 stl(name+'_R',a);stl(name+'_L',a.mirror((1,0,0)))
Z=np.array([0.,0.,1.]);U=unit(u-.14*Z);W=unit(.14*Z*0+.14*.545*u+.84*w+.545*Z);V=np.cross(U,W)
P=pos-1.60*w+17.34*Z
Q=np.array([U,V,W,P]).T
def place(a):return a.transform(Q)
def inv(a):return a.transform(np.column_stack((Q[:,:3].T,-Q[:,:3].T@P)))
def cv(x,d,z):return (pos+x*u-d*w+z*Z-P)@Q[:,:3]
def edge(a):return [cv(*v)[:2] for v in a]
lower=[(-25.62,0,18.61),(-23.28,0,18.22),(-16.65,0,17.23),(1.57,-.01,14.69),(15.35,0,12.76),(28.77,.01,10.98),(33.94,.01,7.74),(36.17,-.01,6.34)]
upper=[(36.2,3.21,12.43),(34.46,3.21,13.48),(30.82,3.21,15.73),(18.99,3.2,17.26),(7.17,3.2,18.87),(-17.67,3.19,22.23),(-21.81,3.19,22.83),(-25.68,3.2,23.45)]
print(np.array([cv(*v) for v in lower+upper]).round(2))
outline=polygon(edge(lower+upper))
surface=inv(orig)
def cap(g):
 body=box(80,22,8+g,4,0,2.6-g/2)+M.hull_points([(x,y,z) for x in [27,41] for y in [-10,6] for z in (-1.4-g-.239*(x-29.37)+.06*(y+2.8),6)])
 return body^extr(outline.offset(g),-6,12)
glass=cap(0)^surface
sockets=M();posts=M()
for x in [-23.55,27.3]:
 sockets+=cyl(1.12,5.2,x,0,-5.8)
 posts+=cyl(1.1,4.2,x,0,-5.4)
cover=glass+posts
cut=cap(.16)+box(46.7,4.6,4.6,1.9,0,-3.58)+sockets
pcb=box(46,4,.55,1.9,0,-5.605)
leds=M()
for x in np.linspace(-18,22,7):leds+=box(2,2,1,x,0,-4.83)

feed=Q@[-19,0,-8,1]
path=place(cyl(1.65,5,-19,0,-9))+bar(feed,end,1.85)+bar(q,end,2.2)+cross
h=orig-cavity-place(cut)-path
for x,z in pins:h-=bar([x,seam-6,z],[x,seam+6,z],1.65)
part=h^box(400,400,300,0,seam+200,0)
print('fits',[(part^place(a)).volume() for a in (cover,pcb,leds)],'route', (path^place(cut)).volume(),len(path.decompose()), (path^cavity).volume(), 'back filled', (part-inv(part)).volume() if False else part.volume())
put('Housing',part)
output('Rear1',part.rotate((90,0,0)).simplify(.002))
output('Edge',cover.rotate((180,0,0)).simplify(.001))
json.dump(out,open('clean.json','w'))
