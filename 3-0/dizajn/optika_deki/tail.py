src=open('facet.py',encoding='utf-8-sig').read()
exec(src[:src.index('def blade')].replace("os.chdir('Facet')","os.chdir('Tail')"))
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
shape2=bevel(polygon([(-26,3.3),(-22,6.7),(13,8.7),(30,8.1),(39.25,4.4),(38.6,-3.2),(33.4,-7.5),(-4,-8),(-16.7,-6.5),(-23,-1.7)]),1.25)
holes=M();posts=M();clear=M()
for x,y in [(-21.4,2),(36.1,.35)]:
 posts+=cyl(1.5,5.6,x,y,-6.7)
 holes+=cyl(1.7,4,x,y,-3)
 clear+=cyl(2.35,7,x,y,-7.2)
ring=cyl(2.34,5,0,0,0)-cyl(1.42,7,0,0,-1)
stl('TPU_ring',ring)
put('Bush',loc(ring.translate((-21.4,2,-7.1))+ring.translate((36.1,.35,-7.1))))
spacer=box(50.1,10.85,10.8,8,0,-7.4)-box(52,8.45,12,8,0,-7.4)+box(1,8.8,10.8,32.45,0,-7.4)
spacer-=M.hull_points([(x,y,z) for x in [-19,35] for z,r in [(-11.5,4.23),(-2,4.64)] for y in [-r,r]]);put('Spacer',loc(spacer)); stl('Spacer',spacer)
lens=extr(shape2,-1.2,1.2)+posts
output('Lens',lens.rotate((180,0,0)))
put('Cover',loc(lens))
pocket=extr(shape2.offset(.21),-2,6)+box(50.6,11.2,11.4,8,0,-7.5)+clear
board=box(48.61,10,.32,8,0,-13.04)
led=M()
for j in range(7):led+=box(5,5,1.98,8+(j-3)*1000/144,0,-11.89)
put('Strip',loc(board));put('Pixels',loc(led))
link=T@[-14,0,-16,1]
wire=loc(cyl(2.1,6,-14,0,-17.8))+bar(start,link,2.2)+bar(start,q,2.2)+bar(q,end,2.2)+cross
h=orig-cavity-loc(pocket)-wire
for x,z in pins:h-=bar([x,seam-6,z],[x,seam+6,z],1.65)
tail=h^box(400,400,300,0,seam+200,0)
output('Rear1',tail.rotate((90,0,0)).simplify(.002));put('Housing',tail)
print('spacer vs led', (spacer^led).volume(),'spacer vs shell',(loc(spacer)^tail).volume());print('intersections',[(tail^loc(a)).volume() for a in [board,led,lens]],'diff', (loc(extr(shape2,-2,.3))-orig).volume(),'wire', (wire^loc(pocket)).volume(),'wirepin',(wire^loc(clear)).volume())
def curve(a,b,c,d):
 t=np.linspace(0,1,50)[:,None];return ((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t**2*c+t**3*d).tolist()
def sign(k,*shapes):
 lines=m.CrossSection()
 for points in shapes:lines+=bevel(polygon(points),.23)
 lines=lines.scale((1,.88));window=extr(lines,-1.99,.78)
 mask=extr(shape2.offset(-.12),-2,.8)-extr(lines,-3,3)-holes
 print('overlap', (spacer^window).volume());print(k,'overshoot',(window-box(50.6,11.2,5,8)).volume(),'panel', (loc(mask)^tail).volume(),'parts',len(mask.decompose()),'line count',len(window.decompose()))
 output('Mask_'+k,mask);put('Pattern'+k,loc(window));put('Mask'+k,loc(mask))
sign('1',curve([-16.6,1.4],[0,3.4],[19,5.15],[32.9,5.18])+[[30.3,-2.3],[27.6,-3.35],[28.7,1.78]]+curve([28.7,1.78],[16,2.35],[0,1.55],[-16.6,.55])[1:],
 curve([-12,-1.5],[-2,-3.7],[13,-4.6],[24,-2.84])+curve([24,-2.84],[16,-5.6],[0,-5.4],[-12,-2.15])[1:])
sign('2',[(-16.7,1.6),(32.8,5.13),(32,3.26),(-16.6,.7)],*[[(x,-.2),(x+4.2,.16),(x+1,-4.7),(x-2.1,-4.7)] for x in [14,21,28]], [(-13,-.7),(10,-.93),(8,-2.8),(-6,-2.6)])
sign('3',curve([-16,1],[-8,-4.3],[16,-5.3],[25,-4.96])+curve([25,-4.96],[31,-4.86],[32,-1],[33,4.8])[1:]+[[28.9,4.4]]+curve([28.9,4.4],[28,-1.8],[27,-2.05],[23,-2.2])[1:]+curve([23,-2.2],[10,-2.8],[-6,-1.9],[-16,1.85])[1:],
 [(-9,1.85),(24.9,4.76),(23.5,2.6),(-6,1.2)])
sign('4',[(-16.7,1.3),(15.7,5.1),(12.1,1.9),(-16.6,.32)],[(18.3,5.05),(33,4.55),(24.3,-4.9),(13,-4.7),(16,-2.9),(22.8,-2.4),(27.1,2.11),(15,2.03)], [(-11,-1),(13,-2.85),(10,-4.55),(-7,-2.65)])
json.dump(out,open('tail.json','w'))
stl('Test_R',(box(73,23,16,6.5,0,-8)-pocket-cyl(2.1,6,-14,0,-17.8)).simplify(.003))

