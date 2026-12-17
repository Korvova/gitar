exec(open('Fit/fit.py').read().split('spec=')[0])
for k in 'Outer_R Black_R Upper_R Lower_R Board_R Holder_R Seat0_R Seat1_R Beam0_R Beam1_R'.split():parts.pop(k)
for k,(v,f) in json.load(open('Line/shapes.json')).items():
 if k in ['LineFrameR','LineLightR']:parts[k]=m.Manifold(m.Mesh(np.array((np.array(v)-[75,519.4,18.8])@T,'f'),np.array(f,'I')))
for z in [-12,-11,-10]:
 for y in [7,7.6,8.2]:
  print(z,y,test(piece(5,y,z,63.5,5,5.6,2.8)))
exec(open('Bright/geometry.py').read().split('out={}')[0])
for y in [7,7.6,8.2]:
 slot=piece(5,y,-11,63.5,5,5.6,2.8)
 print('skin',y,[(slot^(g-wall.translate([0,0,-t]))).volume() for t in [.84,1.2,1.6]])
 print('edge',y,[(slot-extr(ctx['outline'].offset(-t))).volume() for t in [0,.6,1]],'boss',(slot^ctx['env']['boss']).volume())
