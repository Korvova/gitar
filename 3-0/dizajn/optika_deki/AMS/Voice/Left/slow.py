from pathlib import Path
import subprocess as sp
p=Path(__file__).resolve().parent
files=[p/'frames'/('%04d.png'%f) for f in [*range(172,257),*range(385,427)]]
assert all(f.is_file() for f in files)
proc=sp.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate','12','-c:v','png','-i','pipe:0','-c:v','libx264','-pix_fmt','yuv420p','-crf','15','-movflags','+faststart',str(p/'Grip.mp4')],stdin=sp.PIPE)
for f in files:proc.stdin.write(f.read_bytes())
proc.stdin.close()
assert proc.wait()==0
sp.run(['ffmpeg','-v','error','-xerror','-i',str(p/'Grip.mp4'),'-f','null','-'],check=True)
