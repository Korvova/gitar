import pathlib
src=open('facet.py').read()
exec(src[:src.index("  start=np.array")].replace("os.chdir('Facet')","os.chdir('Thin')").replace("for i in (3,2)","for i in (2,)").replace("stl('Test","if False:stl('Test"))
old=local(lens)
# inward offset in viewing direction. Keep a peripheral wall and mounting bosses.
inner=m.CrossSection([np.array(outline)]).offset(-1.55).extrude(50).translate((0,0,-36))
boss=cyl(3.5,35,-24,4,-28)+cyl(3.5,35,28,8,-28)
skin=glass-shell.translate((0,0,-1.30))
# Stop collars register the existing cups on the same plane as before.
seats=M()
for x in (-4,12):
 seats+=cyl(6.85,19,x,-.35,-16)-cyl(4.85,21,x,-.35,-16.5)
thin=((glass^seats)+skin+(glass-inner)+(glass^boss))-socket-well
print('parts',len(thin.decompose()),thin.volume(),old.volume(),skin.volume(),thin.status(),(thin-old).volume())
def pathlength(a,x,y):
 return (a^box(.05,.05,55,x,y,-12)).volume()/.0025
for x,y in [(-4,-.35),(12,-.35),(-12,7.2),(0,7.2),(12,7.2),(20,7.2)]:
 print(x,y,pathlength(old,x,y),pathlength(thin,x,y))
print('cup', (thin^cup).volume(), 'pcb',(thin^board).volume(), 'diodes',(thin^chips).volume(),'light',(thin^ribbon).volume(),ribbon.volume())
for k,b in [('R',thin),('L',thin.mirror((0,1,0)))]:stl('Lens_'+k,b)
put('Shell',loc(thin))
json.dump(out,open('thin.json','w'))
for j,t in enumerate([.8,1.2,1.6]):
 stl('Test'+str(round(t*10)),box(25,18,t))

