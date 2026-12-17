import vtk, numpy as np, json, sys, subprocess,os,time
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from motion import *
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W=int(os.environ.get('WIDTH',1440));H=W*9//16;fps=24
scene=vtk.vtkRenderer();win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetSize(W,H);win.SetMultiSamples(4);win.AddRenderer(scene)
cam=scene.GetActiveCamera();cam.ParallelProjectionOn()
data=json.load(open('meshes.json'))
actors={}
def rgb(h):return np.array(list(bytes.fromhex(h)))/255
for k,(meta,v,f) in data.items():
 points=vtk.vtkPoints();points.SetData(numpy_to_vtk(np.array(v,'f'),deep=True))
 cells=vtk.vtkCellArray();cells.SetData(3,numpy_to_vtkIdTypeArray(np.array(f,'int64').ravel(),deep=True))
 mesh=vtk.vtkPolyData();mesh.SetPoints(points);mesh.SetPolys(cells)
 normals=vtk.vtkPolyDataNormals();normals.SetInputData(mesh);normals.SetFeatureAngle(38)
 mapper=vtk.vtkPolyDataMapper();mapper.SetInputConnection(normals.GetOutputPort())
 obj=vtk.vtkActor();obj.SetMapper(mapper);scene.AddActor(obj);actors[k]=obj
 p=obj.GetProperty();p.SetInterpolationToPhong();p.SetSpecularPower(44)
 if meta[0]=='glass':p.SetOpacity(.22)
kit=vtk.vtkLightKit();kit.SetKeyLightIntensity(.98);kit.SetKeyLightElevation(52);kit.SetKeyLightAzimuth(-42);kit.SetKeyToFillRatio(2.9);kit.SetKeyToBackRatio(1.6);kit.AddLightsToRenderer(scene)
scene.GradientBackgroundOn()
grab=vtk.vtkWindowToImageFilter();grab.SetInput(win);grab.ReadFrontBufferOff();grab.ShouldRerenderOff()
fonts={}
def font(size,bold=False):
 key=(size,bold)
 if key not in fonts:fonts[key]=ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',round(size*W/1440))
 return fonts[key]
def frame(i,t,nightmode=False):
 rows=night if nightmode else shots
 row=rows[i];target,dr,h=camera(row,t,nightmode)
 cam.SetFocalPoint(target);cam.SetPosition(np.array(target)+np.array(dr)*600);cam.SetViewUp(0,0,1);cam.SetParallelScale(h*.5);cam.SetClippingRange(10,4000)
 scene.SetBackground(rgb('03070E' if nightmode else '0D1624'));scene.SetBackground2(rgb('162134' if nightmode else '304055'))
 lum=power(i,t) if nightmode else [.95,.9,.86,.88]
 for k,o in actors.items():
  meta=data[k][0];c=meta[0];d=pose(k,meta,0 if nightmode else i,t)
  o.SetVisibility(d!=None)
  if d is None:continue
  o.SetPosition(d);p=o.GetProperty()
  color=rgb(palette[c]);p.SetAmbient(.14);p.SetDiffuse(.8);p.SetSpecular(.22 if c!='steel' else .55)
  if nightmode:color=color*(.42 if c!='bronze' else .26);p.SetSpecular(.15)
  if c in ['white','red','beam0','beam1']:
   level=lum[['red','white','beam0','beam1'].index(c)]
   color=np.array([.055,.10,.14]) if c!='red' else np.array([.18,.018,.03])
   color+=level**.58*(np.array([1,.09,.15]) if c=='red' else np.array([.97,1.12,1.24]))
   p.SetAmbient(1);p.SetDiffuse(.08);p.SetSpecular(.04)
  p.SetColor(*color)
 win.Render();grab.Modified();grab.Update()
 ar=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars()).reshape(H,W,3)[::-1].copy()
 if nightmode:
  small=Image.fromarray(ar).resize((W//4,H//4))
  m=np.asarray(small);glow=Image.fromarray(np.where((m.max(2)>90)[:,:,None],m,0).astype('uint8'))
  for rad,g in [(2,.8),(7,1.35)]:
   ar=np.clip(ar+np.asarray(glow.filter(ImageFilter.GaussianBlur(rad)).resize((W,H)))*g,0,255).astype('uint8')
 img=Image.fromarray(ar);draw=ImageDraw.Draw(img,'RGBA')
 def rect(x,y,a,b,col):draw.rectangle(tuple(round(v*W/1440) for v in [x,y,a,b]),fill=col)
 def txt(x,y,s,size,col='#F1F5FF',b=False):draw.text((x*W/1440,y*W/1440),s,font=font(size,b),fill=col,anchor='lm')
 accent='#70E4D4' if not nightmode else '#FFAC79'
 rect(0,0,1440,73,(6,14,25,215));rect(0,699,1440,810,(5,13,23,230))
 txt(42,36,'ДЕКА     /     '+('СВЕТОВАЯ ПРОБА' if nightmode else 'СБОРКА КОРПУСА'),21,accent,True)
 txt(1175,36,'ПРОТОТИП     /     01',19,'#BECFE4',True)
 txt(40,751,'%02d'%(i+1),42,accent,True);txt(126,730,row[1],30,b=True);txt(127,774,row[2],23,'#C9D9EB')
 for j in range(len(rows)):
  a=1440/len(rows);rect(j*a,803,(j+1)*a-4,810,'#37495B')
  if j<=i:rect(j*a,803,(j+(t if j==i else 1))*a-4 if j<i else (j+t)*a,810,accent)
 if nightmode:
  for j,name in enumerate(['ГАБ','ДХО','I','II']):
   x=1025+j*98;txt(x,731,name,17,'#AAC1DA',True);rect(x,768,x+80,776,'#384257');rect(x,768,x+80*lum[j],776,'#FF415A' if not j else '#C4EDFF')
 return img
def movie(n):
 rows=night if n else shots;name='Trailer' if n else 'Guide'
 pipe=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',name+'.mp4'],stdin=subprocess.PIPE)
 for i,row in enumerate(rows):
  print(name,i,time.time(),flush=True)
  for j in range(row[0]*fps):
   im=frame(i,j/(row[0]*fps-1),n);pipe.stdin.write(im.tobytes())
   if j==row[0]*fps//2 and (i in ([1,4] if n else [0,5,6,10])):im.save(name+str(i)+'.jpg',quality=94)
 pipe.stdin.close();assert pipe.wait()==0
if 'sample' in sys.argv:
 sheet=Image.new('RGB',(1440,270*7))
 for j in range(20):
  im=frame(j%14,.47 if j<14 else .93,j>=14);sheet.paste(im.resize((480,270)),(480*(j%3),270*(j//3)))
 sheet.save('sample.jpg',quality=90)
else:
 for k in sys.argv[1:]:movie(k=='night')
