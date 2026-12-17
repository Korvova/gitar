s=open('tail.py',encoding='utf-8-sig').read().replace("'Tail'","'Flow'")
exec(s[:s.index("output('Rear1'")])
out={}
U=unit(u-.125*np.array([0.,0.,1.]))
W=unit(.125*u+.17*w+np.array([0.,0.,1.]))
V=np.cross(W,U)
P=pos-10*w+np.array([0,0,20.99])
Q=np.array([U,V,W,P]).T
def place(a):return a.transform(Q)
def inv(a):return a.transform(np.column_stack((Q[:,:3].T,-Q[:,:3].T@P)))
def slim(g):
 return bevel(polygon([(-26,-.55),(-22,-3.15),(20,-4.6),(33,-4.3),(35,-1.5),(34,1.4),(30,3.45),(-21,3.33),(-26,1.3)]),.95).offset(g)
plate=extr(slim(0),-1.65,4)^inv(orig)
print('plate bounds',plate.bounding_box(),'loss 0.75', (extr(slim(0),-1.65,.75)-inv(orig)).volume())
pins2=M();drill=M()
for x in (-22.7,31.4):
 pins2+=cyl(1.4,4.4,x,0,-5.95)
 drill+=cyl(1.43,7,x,0,-6.6)
cover=extr(slim(0),-1.65,1.65)+pins2
cut=extr(slim(.2),-1.65,6)+box(51,5.6,7.5,4,0,-5.15)+drill
pcb=box(50,5,.35,4,0,-8.725)
leds=M()
for x in [-12.6667,4,20.6667]:leds+=box(3.5,3.5,2.15,x,0,-7.475)
feed=Q@[-18,0,-11,1]
elbow=T@[-14,8,-19,1]
path=place(cyl(1.85,5,-18,0,-12))+bar(feed,elbow,1.85)+bar(elbow,link,1.85)
print('clearance LED', (path^loc(led+board)).volume(),'wall clearance',((place(cut.translate((0,0,-1.5))))^loc(pocket)).volume())
part=tail-place(cut)-path
print('collision pocket', (place(cut)^loc(pocket)).volume(),'feed', (path^loc(pocket)).volume(),'cavity', (place(cut)^cavity).volume(), 'fit',[(part^place(a)).volume() for a in (cover,pcb,leds)],'joins',(path^wire).volume(),len(part.decompose()))
put('Housing',part);put('Upper',place(cover));put('RGB',place(leds));put('PCB',place(pcb))
# lens depth map
for x in [-24,-15,0,12,24,32,34]: print(x,[round((plate^box(.05,.05,10,x,y,0)).volume()/.0025,2) for y in (-3,-1,0,1,3)])
output('Rear1',part.rotate((90,0,0)).simplify(.002))
output('Top',cover.rotate((180,0,0)))
blade=bevel(polygon([(-24,.5),(-18,-1.45),(20,-2.48),(31,-2.26),(32.6,-.25),(30,1.97),(24,2.25),(17,.93),(-17,1.66)]),.47)
put('Bar',place(extr(blade,-.68,.3)))
json.dump(out,open('rear.json','w'))
