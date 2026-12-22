from build123d import *
import math
def one(p): return max(import_step(p).solids(),key=lambda s:s.volume)
def bb(b): b=b.bounding_box(); return [round(v,2) for v in (b.min.X,b.min.Y,b.min.Z,b.max.X,b.max.Y,b.max.Z)]
def kub(x0,x1,y0,y1,z0,z1): return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)
def cz(r,x,y,z0,z1): return Pos(x,y,(z0+z1)/2)*Cylinder(r,z1-z0)
H=lambda b,ang=180: b.rotate(Axis((0,21,0),(0,0,1)),ang)
