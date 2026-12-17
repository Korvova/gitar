"""3MF model writer for Bambu Studio. Run from optika_deki with python AMS/package.py."""
from make import *
from zipfile import ZipFile,ZIP_DEFLATED
from xml.etree import ElementTree as ET
def save(name,groups):
 model=ET.Element('model',unit='millimeter',xmlns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02',**{'xmlns:BambuStudio':'http://schemas.bambulab.com/package/2021'})
 sub=ET.SubElement
 sub(model,'metadata',name='Application').text='BambuStudio-02.00.02.01'
 sub(model,'metadata',name='BambuStudio:3mfVersion').text='1'
 res=sub(model,'resources');build=sub(model,'build')
 config=ET.Element('config')
 def meta(t,k,v):sub(t,'metadata',key=k,value=str(v))
 ix=0
 extruders=max(material for _,_,group in groups for _,_,material in group)
 for title,y,group in groups:
  records=[];base=np.min([o.bounding_box()[:3] for _,o,_ in group],0)
  high=np.max([o.bounding_box()[3:] for _,o,_ in group],0)
  offset=(base+high)/2
  for label,shape,slot in group:
   ix+=1;obj=sub(res,'object',id=str(ix),type='model',name=label)
   mesh=sub(obj,'mesh');verts=sub(mesh,'vertices');tris=sub(mesh,'triangles')
   a=shape.translate(-offset).to_mesh()
   for x1,y1,z1 in a.vert_properties:sub(verts,'vertex',x=str(x1),y=str(y1),z=str(z1))
   for ia,ib,ic in a.tri_verts:sub(tris,'triangle',v1=str(ia),v2=str(ib),v3=str(ic))
   records.append((str(ix),label,slot,str(len(a.tri_verts))))
   assert trimesh.Trimesh(a.vert_properties,a.tri_verts).is_volume
  ix+=1
  components=sub(sub(res,'object',id=str(ix),type='model',name=title),'components')
  item=sub(config,'object',id=str(ix));meta(item,'name',title);meta(item,'extruder',1)
  for i,label,slot,nf in records:
   sub(components,'component',objectid=i)
   part=sub(item,'part',id=i,subtype='normal_part');meta(part,'name',label);meta(part,'extruder',slot)
   sub(part,'mesh_stat',face_count=nf,edges_fixed='0',degenerate_facets='0',facets_removed='0',facets_reversed='0',backwards_edges='0')
  sub(build,'item',objectid=str(ix),transform=f'1 0 0 0 1 0 0 0 1 128 {y} {offset[2]-base[2]}',printable='1')
 with ZipFile(here/(name+'.3mf'),'w',ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="application/xml"/></Types>')
  z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
  for key,xml in [('3D/3dmodel.model',model),('Metadata/model_settings.config',config)]:z.writestr(key,ET.tostring(xml,encoding='utf-8',xml_declaration=True))
  z.writestr('Metadata/project_settings.config',json.dumps(dict(printer_settings_id='Bambu Lab P2S 0.4 nozzle',printer_model='Bambu Lab P2S',nozzle_diameter=['0.4'],printer_variant='0.4',print_settings_id='0.16mm Standard @BBL P2S',filament_settings_id=['Generic PETG @BBL P2S']*extruders,filament_colour=['#495465','#F3F5F2','#181919'][:extruders],filament_type=['PETG']*extruders,layer_height='0.16',initial_layer_print_height='0.2',enable_prime_tower='1',wall_generator='arachne',sparse_infill_density='100%',sparse_infill_pattern='rectilinear',enable_support='0' if name=='Test' else '1',support_type='normal(auto)',support_on_build_plate_only='0'),indent=2))
def group(side,mask):
 a=[('Smoke',smoked if mask else body,1),('Upper',hi,2),('Lower',lo,2)]
 if mask:a.append(('Mask',shade,3))
 return [(side+'_'+k,v if side=='R' else v.mirror([0,1,0]),i) for k,v,i in a]
for mask in [False,True]:
 save('Masked' if mask else 'Duo',[(s,y,group(s,mask)) for s,y in [('R',105),('L',151)]])
# A flat cut-through mock-up with 3 pairs of windows, stepped thicknesses.
coupons=[]
for j,h in enumerate([.84,1.32,1.8]):
 slab=box(38,16,h,0,0,h/2)
 inserts=extr(poly(strip(curve([-16,-3],[-5,-5],[5,-5],[16,-3]),1.04,1.45))+poly([[-16,4],[16,6],[13,.5],[11,.5],[12,3],[-16,3]]))
 opal,base=slab.split(inserts)
 coupons.append((str(h)+'mm',103+25*j,[('Smoke',base,1),('Opal',opal,2)]))
save('Test',coupons)
for side in 'RL':
 for k,a,i in group(side,True):
  v,f=vf(a.translate([0,0,16]))
  trimesh.Trimesh(v,f).export(here/(k+'.stl'))

