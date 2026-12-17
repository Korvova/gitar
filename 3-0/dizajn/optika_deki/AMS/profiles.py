import json,subprocess,zipfile
from pathlib import Path
root=Path(r'C:\Program Files\Bambu Studio')
def read(k):
 a=json.loads(next((root/'resources/profiles/BBL').rglob(k+'.json')).read_text(encoding='utf8'))
 parent=read(a.pop('inherits')) if 'inherits' in a else {}
 for i in a.pop('include',[]):parent.update(read(i))
 return parent|a
def run(args):
 r=subprocess.run([str(root/'bambu-studio.exe')]+args,timeout=130)
 print(args[-1],r.returncode)
 return r.returncode
def profiles():
 Path('check').mkdir(exist_ok=True)
 for i,k in enumerate(['Bambu Lab P2S 0.4 nozzle','0.16mm Standard @BBL P2S','Generic PETG @BBL P2S']):
  a=read(k)
  Path('check/%d.json'%i).write_text(json.dumps(a))
  print(k,len(a),a.get('type'))
if __name__=='__main__':
 profiles()
 run(['--load-settings','check/0.json;check/1.json','--load-filaments','check/2.json;check/2.json','--export-3mf','check/native.3mf','R_Upper.stl'])
def finish(name):
 from io import BytesIO
 file=Path(name+'.3mf')
 z=zipfile.ZipFile(BytesIO(file.read_bytes()))
 key='Metadata/project_settings.config'
 opts=json.loads(z.read(key));count=len(opts['filament_colour'])
 path='check/native%d.3mf'%count
 assert not run(['--load-settings','check/0.json;check/1.json','--load-filaments',';'.join(['check/2.json']*count),'--export-3mf',path,'R_Upper.stl'])
 config=json.loads(zipfile.ZipFile(path).read(key))
 config.update(opts);config.update(sparse_infill_density='15%',wall_loops='5',curr_bed_type='Textured PEI Plate')
 config['flush_volumes_matrix']=['0' if i==j else '480' for i in range(count) for j in range(count)]
 config['flush_volumes_vector']=['140','140']*count
 import xml.etree.ElementTree as ET
 mk='Metadata/model_settings.config'
 tree=ET.fromstring(z.read(mk))
 for old in tree.findall('plate'):tree.remove(old)
 plate=ET.SubElement(tree,'plate')
 def meta(el,k,v):ET.SubElement(el,'metadata',key=k,value=v)
 meta(plate,'plater_id','1');meta(plate,'plater_name',name);meta(plate,'locked','false')
 for ob in tree.findall('object'):
  ins=ET.SubElement(plate,'model_instance')
  meta(ins,'object_id',ob.get('id'));meta(ins,'instance_id','0');meta(ins,'identify_id',ob.get('id'))
 config['filament_map']=['1']*count
 with zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED) as w:
  for k in z.namelist():w.writestr(k,ET.tostring(tree,encoding='utf-8',xml_declaration=True) if k==mk else z.read(k) if k!=key else json.dumps(config,indent=2))
 print('read',name);run(['--export-3mf','check/reload'+name+'.3mf',str(file)])
 print('slice',name)
 assert run(['--slice','1','--outputdir','check',str(file)])==0
 Path(name+'.json').write_bytes(Path('check/result.json').read_bytes())
if __name__=='__main__':
 for name in ['Test','Duo','Masked']:finish(name)


