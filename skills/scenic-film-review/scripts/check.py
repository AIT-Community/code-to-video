"""Check a decoded scenic film. Requires ffprobe and ffmpeg on PATH."""
import argparse, json, subprocess, statistics
from fractions import Fraction
from audio_continuity import require_audio_continuity
p = argparse.ArgumentParser()
p.add_argument('file')
p.add_argument('--fps', type=float, required=True)
p.add_argument('--duration', type=float, required=True)
p.add_argument('--size', required=True, help='widthxheight')
p.add_argument('--seam', type=float, help='start of repeating part, seconds')
p.add_argument('--audio', action='store_true')
a = p.parse_args()
streams = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',a.file]))['streams']
v = next(x for x in streams if x['codec_type']=='video')
size = f"{v['width']}x{v['height']}"
fps = float(Fraction(v['avg_frame_rate']))
audio = [x['codec_name'] for x in streams if x['codec_type']=='audio']
command = ['ffmpeg','-v','error','-xerror','-i',a.file,'-map','0:v:0','-vf','scale=96:54,format=gray','-fps_mode','passthrough','-f','rawvideo','-']
def diff(a,b):
    return round(sum(abs(x-y) for x,y in zip(a,b))/len(a),4)
i, seam, previous, motion = 0, None, None, []
with subprocess.Popen(command, stdout=subprocess.PIPE) as proc:
    while frame := proc.stdout.read(96*54):
        if len(frame)!=96*54: raise ValueError('Partial decoded frame')
        if a.seam is not None and i==round(a.seam*fps): seam=frame
        if previous: motion.append(diff(previous,frame))
        previous=frame
        i+=1
    if proc.wait()!=0: raise ValueError('Decode failed')
print(a.file, size, fps, i, 'frames', v['codec_name'], audio)
if size!=a.size or abs(fps-a.fps)>.002 or i!=round(a.duration*a.fps) or (a.audio and not audio):
    raise SystemExit('Stream specification mismatch')
if not motion or max(motion)==0: raise SystemExit('Static output or too little visible motion')
print('Peak interframe difference',max(motion),'at',round((motion.index(max(motion))+1)/fps,3),'s')
if a.seam is not None:
    if seam is None: raise ValueError('Invalid seam')
    start=round(a.seam*fps)
    print('Seam difference',diff(previous,seam),'nearby median',statistics.median(motion[start:start+10]+motion[-10:]))
if a.audio:
    try:
        require_audio_continuity(a.file, i / fps, start_time=v.get("start_time", 0))
    except (ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
if audio:
    x=subprocess.run(['ffmpeg','-hide_banner','-v','info','-xerror','-i',a.file,'-vn','-af','volumedetect','-f','null','-'],capture_output=True,check=True)
    for line in x.stderr.decode(errors='replace').splitlines():
        if 'mean_volume:' in line or 'max_volume:' in line: print(line.split(']')[-1])
