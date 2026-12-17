import pathlib
base=open('facet.py').read().replace("os.chdir('Facet')","os.chdir('Look')").replace("for i in (3,2)","for i in (2,)").replace("stl('Test","if False:stl('Test")
base=base.replace('outline=map2([[378,405],[180,412],[153,319]]).tolist()+list(reversed(ridge))','outline=[(-33.59,-.345)]+bez([-5,-11.74],[9,-17.35],[25,-16.9],[33.46,-11.06],65).tolist()+[(36.734,-2.407)]+list(reversed(ridge))')
exec(base[:base.index('  start=np.array')])
exec(open('../thin.py',encoding='utf-8-sig').read().split('old=local(lens)')[1].split('for j,t in enumerate')[0].replace('\n# inward','\nold=local(lens)\n# inward'))
exec('if True:\n'+base[base.index('  start=np.array'):base.index("  print('board clearance")])
for x,z in pins:h-=bar([x,seam-6,z],[x,seam+6,z],1.65)
body=h^box(400,400,300,0,seam-200,0)
put('Panel',body)
stl('Front0_R',body.rotate((-90,0,0)));stl('Front0_L',body.rotate((-90,0,0)).mirror((1,0,0)))
print('fit', (body^loc(thin)).volume(),len(body.decompose()))
def curve(a,b,c,d,n=64):return bez(a,b,c,d,n).tolist()
def strip(p,d,e):
 p=np.array(p);v=np.gradient(p,axis=0);n=np.c_[-v[:,1],v[:,0]]/np.linalg.norm(v,axis=1)[:,None];r=np.linspace(d/2,e/2,len(p))[:,None]
 return (p+r*n).tolist()+(p-r*n)[::-1].tolist()
def sig(k,*regions):
 obj=M()
 for poly in regions:obj+=face(poly if sum(x*q-y*p for (x,y),(p,q) in zip(poly,poly[1:]+poly[:1]))>0 else poly[::-1])
 a=(glass^obj)^(shell.translate((0,0,-.2))-shell.translate((0,0,-.85)))
 put(k,loc(a));print(k,len(a.decompose()),a.volume())
sig('A',curve([-34,6.5],[-8,7],[14,9.7],[40.4,15])+[[34,3.2],[32,1.2],[28,1.0],[32.1,9.35]]+curve([32,9.35],[10,6.3],[-7,4.7],[-34,6.5])[1:-1],
 strip(curve([-15,-5.6],[2,-13],[16,-13.4],[28,-10]),.15,1.2))
sig('B',curve([-32,1.7],[-14,-6],[8,-16.8],[27,-10.8])+curve([27,-10.8],[33,-9],[34,3],[41,15])[1:]+[[35,13.6]]+curve([35,13.6],[30,7],[31,-4.9],[24,-6.9])[1:]+curve([24,-6.9],[6,-12],[-9,-3],[-32,1.7])[1:-1],
 strip(curve([-27,6],[-5,4.9],[6,7],[25,10.5]),.25,1.4))
sig('C',strip(curve([-34,6],[-8,6.5],[12,9],[39.5,13.8]),.25,2.65),
 *[[(a,b),(a+4.1,b+.55),(a-.6,b-9.2),(a-3.1,b-10.7)] for a,b in [(21,3.6),(27,5),(33,6.6)]])
sig('D',curve([-34,5.9],[-18,3.8],[12,8],[34,12])+[[25,7.2]]+curve([25,7.2],[5,3.6],[-18,2.7],[-34,5.9])[1:-1],
 curve([-27,-.8],[-4,-6.5],[14,-15],[23,-6.4])+[[38.5,12.5],[32,1.7],[24,-9.5]]+curve([24,-9.5],[16,-17.5],[-6,-9.1],[-27,-.8])[1:-1])
json.dump(out,open('look.json','w'))


