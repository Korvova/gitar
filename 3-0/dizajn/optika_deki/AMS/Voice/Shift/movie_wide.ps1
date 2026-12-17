ffmpeg -v error -y -framerate 16 -start_number 1 -i fixed/%04d.png -i Shift.wav -vf "drawbox=x=0:y=766:w=iw:h=134:color=0x09111c@0.90:t=fill,ass=guide.ass,format=yuv420p" -movflags +faststart -c:v libx264 -crf 15 -c:a aac -b:a 192k -movflags +faststart Shift-Wide.mp4




