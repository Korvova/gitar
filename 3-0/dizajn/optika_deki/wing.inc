 if front:
  u=unit(np.array([1.,1.,0.]));w=np.array([.5,-.5,2**-.5]);pos=np.array([75.,519.4,18.8])
  T=np.array([u,np.cross(w,u),w,pos]).T
  def face(points,g=0):
   return m.CrossSection([np.array(points,dtype=float)]).offset(g).extrude(30).translate((0,0,-21))
  outline=[(-39,1),(-30,-3.8),(-18,-8.6),(-8,-10.5),(15,-12),(28,-11.8),(35,-9),(39,-4.4),(39,1.3),(36,4),(25,6.2),(8,7.7),(-6,7.5),(-22,5.8),(-35,3)]
  band=[(-35,1.5),(-18,2.7),(-3,3.7),(13,3.8),(27,2.9),(34,1),(37,-3),(37,1),(34,3.5),(23,5.1),(5,6.3),(-7,6.1),(-23,4.3)]
  def wedge(g):
   return face(outline,g)^M.hull_points([(x,y,z) for x,h in [(-41,-4),(-28,-16),(43,-16)] for y in [-20,20] for z in [h-g,6]])
  shell=local(orig)
  glass=shell^wedge(0)
  pin=M();socket=M()
  for x,y in [(-23,0),(31,-3)]:
   socket+=cyl(1.45,7.2,x,y,-20.5)
   pin+=cyl(1.50,6.8,x,y,-20.3)
  # 2 main chambers and a common upper mixing chamber
  well=box(40,14,2.3,4,-.7,-17.1)
  board=box(39.4,13.4,1,4,-.7,-17.75)
  chips=M();cup=M();optic=M()
  for x in (-5,13):
   y=-3.25
   chips+=box(3.5,3.5,1.9,x,y,-16.3)
   well+=cyl(5.85,8,x,y,-17)
   cup+=cyl(5.55,5.2,x,y,-16)-M.cylinder(5.4,2.85,4.8,circular_segments=32).translate((x,y,-16.1))
   optic+=cyl(4.5,.6,x,y,-10.7)
  for x in (-12,0,12,20):chips+=box(3.5,3.5,1.9,x,4.2,-16.3)
  well+=box(37,4.1,8,4,4.22,-17)
  ribbon=glass^face(band)^ (shell.translate((0,0,-.32))-shell.translate((0,0,-1.3)))
  lens=loc(glass-socket-well)
  start=np.array([54.39559918,519.73037173,8.7998615])
  link=T@[-13,2,-20,1]
  wire=bar(start,link,1.85)+loc(cyl(1.8,5,-13,2,-21))+bar(start,q,2.2)+bar(q,end,2.2)+cross
  cut=wedge(.22)+socket+well
  h=orig-cavity-loc(cut)-wire
  print('board clearance', (board-shell).volume(),'hole', (socket-shell).volume(), 'cup', (cup^local(lens)).volume(), 'tape',(ribbon-local(lens)).volume(),'chip',(chips^cup).volume(), 'front pieces',len(glass.decompose()))
  put('Signature',loc(ribbon));put('Silver',loc(cup));put('Projector',loc(optic))
  stl('Cup', (cup^box(12,12,8,-5,-3.25,-13)))
  socket=pin
