"""Read-only dataset inspection and provisional frame previews."""
import json
from pathlib import Path
import cv2
import numpy as np

root = Path(__file__).resolve().parent
source = root / 'GTEC-UDC-citic-mtmc-dataset-7b2f3a6'
out = root / 'contact_sheets'
out.mkdir(exist_ok=True)
cameras = ['HallSeg', 'HallWide', 'PC', 'PF', 'Showroom']
info = {}
for session in ('capture1', 'capture2', 'capture3'):
    info[session] = {}
    captures = {}
    for name in cameras:
        p = source / session / (name + '.mp4')
        c = cv2.VideoCapture(str(p))
        if not c.isOpened():
            raise RuntimeError(f'Cannot decode {p}')
        fps, frames = c.get(cv2.CAP_PROP_FPS), int(c.get(cv2.CAP_PROP_FRAME_COUNT))
        info[session][name] = {'file': str(p.relative_to(root)).replace('\\', '/'), 'fps': fps, 'frames': frames,
                               'duration_s': frames / fps if fps else None, 'width': int(c.get(3)), 'height': int(c.get(4)),
                               'camera_offset_s': None, 'sync_status': 'unverified'}
        captures[name] = c
    duration = min(x['duration_s'] for x in info[session].values())
    for k, seconds in enumerate([10, duration*.25, duration*.5, duration*.75, max(0,duration-10)]):
        tiles = []
        for name in cameras:
            c = captures[name]
            c.set(cv2.CAP_PROP_POS_MSEC, seconds*1000)
            ok, frame = c.read()
            if not ok:
                raise RuntimeError(f'{session} {name}: cannot decode at {seconds:.2f}')
            frame = cv2.resize(frame, (384,216))
            cv2.putText(frame, f'{name} video {seconds:.1f}s', (5,20), cv2.FONT_HERSHEY_SIMPLEX,.5,(0,255,255),1,cv2.LINE_AA)
            tiles.append(frame)
        tiles.append(np.zeros_like(tiles[0]))
        sheet = np.vstack([np.hstack(tiles[0:3]), np.hstack(tiles[3:6])])
        cv2.putText(sheet, 'PROVISIONAL equal video times - alignment not verified', (773,250), cv2.FONT_HERSHEY_SIMPLEX,.38,(0,255,255),1,cv2.LINE_AA)
        cv2.imwrite(str(out / f'{session}_{k+1}.jpg'), sheet)
    for c in captures.values():
        c.release()
mapdata = json.loads((source/'map_config'/'room_map.json').read_text())
im = cv2.imread(str(source/'map_config'/'citic_map_765x405_cps.png'))
scale = mapdata['image']['pix_per_m']
topology = {'coordinate_units': 'metres (source map coordinates)', 'image_pixels_per_metre': scale, 'image_y_axis_inverted': True, 'cameras': {}, 'coverage_status': 'source visibility polygons; not independently validated', 'rooms': mapdata['room_map']}
colors = [(0,0,255),(255,0,0),(0,140,0),(200,0,200),(0,130,255)]
for name, color in zip(cameras,colors):
    node = json.loads((source/'map_config'/f'Node{name}.json').read_text())
    topology['cameras'][name] = {'position':node['position'], 'visibility_polygon':node.get('visibility_polygon'), 'calibration': 'homography' if 'homography' in node['calibration'] else 'intrinsics_and_extrinsics', 'orientation': 'not independently derived'}
    x,y=node['position'][:2]
    # room_map normal_y_axis=false: map y increases upward from image bottom.
    point=(round(x*scale),round(im.shape[0]-y*scale))
    cv2.circle(im, point, 6, color, -1)
    cv2.putText(im, name, (max(0,min(im.shape[1]-85,point[0]-65)),max(14,point[1]-7)),cv2.FONT_HERSHEY_SIMPLEX,.45,color,1,cv2.LINE_AA)
cv2.imwrite(str(root/'annotated_floor_plan.png'),im)
(root/'dataset_config.json').write_text(json.dumps({'sessions': info,'offsets_status':'unknown - timestamps are video-relative, not validated synchronization'},indent=2),encoding='utf-8')
(root/'camera_topology.json').write_text(json.dumps(topology,indent=2),encoding='utf-8')
print(json.dumps(info,indent=2))
