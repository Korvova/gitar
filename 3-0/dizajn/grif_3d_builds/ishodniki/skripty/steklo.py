# стекло без внутренних трубок под старые чашки + поиск места новых чашек
from luchi import *
import manifold3d as m3
def MM(m,loc_=False):
    m=trimesh.Trimesh(l(m.vertices) if loc_ else m.vertices,m.faces,process=True)
    r=m3.Manifold(m3.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
    if r.volume()<0: 
        m.invert(); r=m3.Manifold(m3.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
    return r
def TM(r): q=r.to_mesh(); return trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False)
import base64
def psteklo(n):
    b=open(H+'/proj00_dc/%s_f.stl.txt'%n).read()
    open(H+'/_t.stl','wb').write(base64.b64decode(b)); m=trimesh.load(H+'/_t.stl'); m.merge_vertices(); return m
def cyl(c,d,r,h,n=48):
    z=np.array(d)/np.linalg.norm(d); x=np.cross(z,[0,0,1.]); x/=np.linalg.norm(x); y=np.cross(z,x)
    T=np.hstack([np.stack([x,y,z],1),np.array(c,float)[:,None]])
    r=r if isinstance(r,(tuple,list)) else (r,r)
    return m3.Manifold.cylinder(h,r[0],r[1],n).transform(T)
CM=m3.CrossSection; 
def half(nx,ny,nz,d):  # область n*p<=d
    big=m3.Manifold.cube([400,400,400],True); n=np.array([nx,ny,nz],float); L=np.linalg.norm(n); n/=L; d/=L
    return big.trim_by_plane((-n).tolist(),-d)
def novoe():
    G=MM(psteklo('fara_steklo'),True); 
    c=m3.Manifold()
    for x in(-4,12): c+=m3.Manifold.cylinder(20,7.45,7.45,96).translate([x,-.35,-17])
    # внутренняя грань стенки: z = y-1.222 (низ), z=-.0731x-.3833y-1.347 (верх)
    c=c^half(0,-1,1,-1.225)^half(.0731,.3833,1,-1.36)
    N=G-c; p=N.decompose(); p=[q for q in p if q.volume()>30]
    return p
