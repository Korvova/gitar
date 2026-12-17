from pathlib import Path
import subprocess as sp, json, sys
p=Path(__file__).resolve().parent
def ff(*args,**kw):
 return sp.run(['ffmpeg','-nostdin','-loglevel','error','-xerror','-y',*args],cwd=p,check=True,**kw)
def frame(k):
 if 172<=k<=256 or 342<=k<=384: return p/'Hood/sitting'/('%04d.png'%k)
 if 385<=k<=426: return p/'Left/frames'/('%04d.png'%k)
 return p/'Orbit/aim'/('%04d.png'%k)
if __name__=='__main__':
 for k in range(1,544):
  if not frame(k).is_file():sys.exit(str(frame(k)))
 dest='GuitarCar-VOICE-Player.mp4'
 proc=sp.Popen(['ffmpeg','-loglevel','error','-xerror','-y','-f','image2pipe','-framerate','24','-vcodec','png','-i','pipe:0','-i','06-Voice.mp3','-map','0:v','-map','1:a','-vf',"exposure=exposure=-0.68:enable='between(n,384,425)',ass=titles.ass,fade=in:d=0.35,fade=out:st=22.15:d=0.46,format=yuv420p",'-c:v','libx264','-crf','14','-preset','fast','-threads','8','-c:a','aac','-b:a','256k','-movflags','+faststart',dest],cwd=p,stdin=sp.PIPE)
 for i in range(1,544):proc.stdin.write(frame(i).read_bytes())
 proc.stdin.close()
 assert proc.wait()==0
 v,a=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',dest],cwd=p))['streams']
 assert (v['width'],v['height'],int(v['nb_frames']),v['r_frame_rate'])==(1920,1080,543,'24/1')
 assert abs(float(a['duration'])-float(v['duration']))<.05
 ff('-i',dest,'-f','null','-')
 print('OK',dest,v['nb_frames'],v['duration'],a['duration'],flush=True)
 ff('-i',dest,'-vf','fps=1,scale=256:144,tile=4x6','-frames:v','1','Hood/review.png')




