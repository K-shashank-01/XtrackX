import csv, json, math, sys, time
from collections import defaultdict
from pathlib import Path
import cv2
import numpy as np

root=Path(sys.argv[1]); src=root/'GTEC-UDC-citic-mtmc-dataset-7b2f3a6'; out=root/'previews'; sheets=root/'contact_sheets'; names=['HallSeg','HallWide','PC','PF','Showroom']; out.mkdir(exist_ok=True); sheets.mkdir(exist_ok=True)
summary={}
for session in ('capture1','capture2','capture3'):
    gt=defaultdict(list)
    with (src/f'{session}_gt.mot.txt').open() as f:
        for row in csv.reader(f):
            if len(row)>=10: gt[int(row[0])].append((int(row[1]),float(row[7]),float(row[8])))
    pairs=[]
    for frame,people in gt.items():
        if frame%25: continue
        for i,a in enumerate(people):
            for b in people[i+1:]: pairs.append((math.hypot(a[1]-b[1],a[2]-b[2]),frame,a[0],b[0]))
    pairs.sort(); choices=[]
    for d,fr,a,b in pairs:
        if all(abs(fr-old[1])>=250 for old in choices): choices.append((d,fr,a,b))
        if len(choices)==3: break
    summary[session]={'gt_people':sorted({p[0] for rows in gt.values() for p in rows}),'close_pairs':[{'distance_m':round(d,3),'gt_frame':fr,'nominal_seconds':round((fr-1)/25,2),'ids':[a,b]} for d,fr,a,b in choices]}
    caps=[cv2.VideoCapture(str(src/session/(n+'.mp4'))) for n in names]
    if not all(c.isOpened() for c in caps): raise RuntimeError('video open failure')
    dest=out/f'{session}_provisional.mp4'
    if dest.exists(): raise RuntimeError(f'exists: {dest}')
    writer=cv2.VideoWriter(str(dest),cv2.VideoWriter_fourcc(*'mp4v'),5,(960,360))
    if not writer.isOpened(): raise RuntimeError('writer unavailable')
    n=min(int(c.get(cv2.CAP_PROP_FRAME_COUNT)) for c in caps); start=time.monotonic(); frame=0; produced=0
    while frame<n:
        if frame%5:
            if not all(c.grab() for c in caps): break
        else:
            images=[]
            for name,c in zip(names,caps):
                ok,img=c.read()
                if not ok: raise RuntimeError(f'decode error {session} {name} {frame}')
                img=cv2.resize(img,(320,180)); cv2.putText(img,f'{name} {frame/25:.2f}s',(5,19),0,.48,(0,255,255),1,cv2.LINE_AA); images.append(img)
            blank=np.zeros((180,320,3),np.uint8); cv2.putText(blank,'PROVISIONAL - equal video time',(6,50),0,.45,(0,255,255),1,cv2.LINE_AA); cv2.putText(blank,'Offsets not verified',(6,75),0,.45,(0,255,255),1,cv2.LINE_AA)
            mosaic=np.vstack((np.hstack(images[:3]),np.hstack(images[3:]+[blank]))); writer.write(mosaic); produced+=1
        frame+=1
    writer.release(); [c.release() for c in caps]
    summary[session].update({'source_frames_read':frame,'preview_frames':produced,'preview_fps':5,'elapsed_s':round(time.monotonic()-start,1)})
    print(session,summary[session],flush=True)
    for i,(_,fr,_,_) in enumerate(choices,1):
        center=(fr-1)/25
        for name in ('HallSeg','HallWide','PC','PF','Showroom'):
            c=cv2.VideoCapture(str(src/session/(name+'.mp4'))); tiles=[]
            for delta in (-2,-1,0,1,2):
                t=max(0,center+delta); c.set(cv2.CAP_PROP_POS_MSEC,t*1000); ok,img=c.read()
                if ok:
                    img=cv2.resize(img,(384,216)); cv2.putText(img,f'{name} {t:.2f}s PROVISIONAL',(5,20),0,.5,(0,255,255),1); tiles.append(img)
            c.release()
            if len(tiles)==5: cv2.imwrite(str(sheets/f'{session}_gt_candidate{i}_{name}.jpg'),np.hstack(tiles))
(out/'preview_manifest.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
