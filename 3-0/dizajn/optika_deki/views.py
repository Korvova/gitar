import bpy,os,mathutils as mu
s=bpy.context.scene;s.cycles.samples=8;s.render.resolution_x=1024;s.render.resolution_y=620
def view(name,center,vec,width):
 o=s.camera;o.data.ortho_scale=width;o.location=mu.Vector(center)+mu.Vector(vec)*600;o.rotation_euler=(-mu.Vector(vec)).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=os.path.abspath('Facet/'+name+'.png');bpy.ops.render.render(write_still=True)
view('Side',(77,537,-3),(1,0,0),192)
view('Side34',(73,524,11),(1,-.36,.32),146)
view('Above',(0,530,0),(0,-.001,1),276)
view('Body',(0,667,0),(1,-.43,.72),545)
view('Low',(0,520,0),(0,-1,.19),275)
view('Wide',(0,667,0),(1,0,0),476)
