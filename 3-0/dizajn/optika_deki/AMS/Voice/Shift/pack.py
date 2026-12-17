import bpy
from pathlib import Path
p=Path(__file__).parent
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
s.render.use_sequencer=False
seq=s.sequence_editor_create()
for strip in list(seq.strips):seq.strips.remove(strip)
a=seq.strips.new_sound('Shift',str(p/'Shift.wav'),1,1)
a.sound.pack()
s.sync_mode='AUDIO_SYNC'
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(p.parent/Path(bpy.data.filepath).name),compress=True)


