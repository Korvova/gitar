import sys,glob; from PIL import Image
fs=sorted(glob.glob(f'proba/{sys.argv[1]}/*.jpg')); c=3; ims=[Image.open(f) for f in fs]; w,h=ims[0].size
o=Image.new('RGB',(w*c,h*(-(-len(ims)//c))))
for i,m in enumerate(ims): o.paste(m,((i%c)*w,i//c*h))
o.save(f'proba/{sys.argv[1]}.jpg',quality=88)
