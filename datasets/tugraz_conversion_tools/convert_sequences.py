"""Convert original JPEGs inside the downloaded archive without extracting them."""
import collections
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import cv2
import numpy as np

archive = Path(r'C:\Users\shash\Downloads\medium.zip')
root = Path(r'C:\Users\shash\TrackVision-AI\datasets\TU_Graz_MultiCam\converted_videos')
sys.path.insert(0, r'C:\Users\shash\TrackVision-AI\datasets\tugraz_conversion_tools')
import imageio_ffmpeg
fps = 25  # provisional: original acquisition rate not documented in supplied archive/page
groups = collections.defaultdict(dict)
with zipfile.ZipFile(archive) as z:
    for entry in z.namelist():
        match = re.fullmatch(r'medium/(set\d+)/cam_(\d+)/cam_(\d+)\.jpg', entry)
        if match:
            session, camera, frame = match.group(1), int(match.group(2)), int(match.group(3))
            if frame in groups[session, camera]: raise ValueError('duplicate frame')
            groups[session, camera][frame] = entry
    for session in ('set1', 'set2'):
        frame_sets = [set(groups[session, camera]) for camera in (1,2,3)]
        if not frame_sets[0] or any(s != frame_sets[0] for s in frame_sets): raise ValueError('camera frame sets do not match')
        ids = sorted(frame_sets[0])
        if ids != list(range(ids[0], ids[-1]+1)): raise ValueError('missing frame numbers; refusing to compress timing')
    outputs = [root / session / f'cam{camera}.mp4' for session in ('set1','set2') for camera in (1,2,3)]
    if any(p.exists() for p in outputs): raise FileExistsError('Output already exists, refusing to overwrite')
    result = {'fps':fps,'fps_status':'provisional; original FPS not found', 'source':str(archive), 'videos':[]}
    for session in ('set1','set2'):
        for camera in (1,2,3):
            entries=groups[session,camera]; ids=sorted(entries); output=root/session/f'cam{camera}.mp4'; output.parent.mkdir(parents=True,exist_ok=True)
            command=[imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-n','-f','image2pipe','-framerate',str(fps),'-vcodec','mjpeg','-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(output)]
            proc=subprocess.Popen(command,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
            try:
                for frame in ids:
                    data=z.read(entries[frame]); image=cv2.imdecode(np.frombuffer(data,dtype=np.uint8),cv2.IMREAD_COLOR)
                    if image is None: raise ValueError(f'Unreadable frame {entries[frame]}')
                    if frame == ids[0]: size=image.shape[:2]
                    if image.shape[:2] != size: raise ValueError(f'Frame size differs: {entries[frame]}')
                    proc.stdin.write(data)
                proc.stdin.close(); error=proc.stderr.read().decode(errors='replace'); code=proc.wait()
                if code: raise RuntimeError(error)
            except BaseException:
                proc.kill(); proc.wait(); raise
            capture=cv2.VideoCapture(str(output)); decoded=0
            while True:
                ok,_=capture.read()
                if not ok: break
                decoded+=1
            capture.release()
            if decoded != len(ids): raise RuntimeError(f'{output}: decoded {decoded} versus {len(ids)}')
            result['videos'].append({'session':session,'camera':camera,'path':str(output),'frames':decoded,'first_frame':ids[0],'last_frame':ids[-1],'resolution':[size[1],size[0]]})
            print(f'{session} cam{camera}: {decoded} decoded frames',flush=True)
    (root/'conversion_report.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
