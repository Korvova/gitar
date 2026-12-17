"""Sample rigid assembly paths. Cable is flexible, light stripe is a finish."""
from motion import *
from pathlib import Path
import manifold3d as m, numpy as np,json
p=Path('Assembly')
data=json.load(open(p/'meshes.json'))
geo={k:m.Manifold(m.Mesh(np.array(v,'f'),np.array(f,'I'))) for k,(meta,v,f) in data.items() if not k.startswith(('Cable','DRL'))}
bounds={k:np.array(g.bounding_box()).reshape(2,3) for k,g in geo.items()}
report={}
for i in range(1,13):
 for t in np.linspace(0,1,13):
  offsets={k:pose(k,data[k][0],i,t) for k in geo}
  keys=[k for k in geo if offsets[k] is not None]
  a=np.array([bounds[k]+offsets[k] for k in keys])
  mask=(a[:,None,0]+.003<a[None,:,1]).all(2)
  for x,y in zip(*np.where(np.triu(mask & mask.T,1))):
   l,r=keys[x],keys[y]
   if offsets[l]==offsets[r] or l.startswith('Pin') or r.startswith('Pin'):continue
   v=(geo[l].translate(offsets[l])^geo[r].translate(offsets[r])).volume()
   if v>.01:
    pair=str(i+1)+' '+l+' '+r
    report[pair]=max(report.get(pair,0),round(v,3))
print(len(report),list(report.items())[:24])
(p/'paths.json').write_text(json.dumps(report,indent=1))
