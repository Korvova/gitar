exec(open('flush.py').read().split('def blade')[0])
for diameter in (2.9,3,3.1):
 r=diameter/2
 pin=M.cylinder(.4,r-.4,r,circular_segments=32)+cyl(r,6,0,0,.4)+M.cylinder(.4,r,r-.4,circular_segments=32).translate((0,0,6.4))
 stl('TPU_pin_'+str(round(diameter*10)),pin)
stl('Guide_pin',cyl(1.5,11,0,0,0))
# white U, open end for wire. Stand on rails. Actual PCB thickness changes clamping.
clip=box(51.8,5.3,8.8)-box(54,4.1,10)+box(.8,4.5,8.8,25.5)
stl('StripRetainer_trial',clip)
