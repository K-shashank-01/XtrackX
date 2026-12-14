# Synchronization report

## Verified from files and inspection

All 15 files opened in OpenCV. Each reports 25 FPS. Capture 1 has a shortest reported duration of 172.72 s, capture 2 197.64 s, and capture 3 163.76 s. PC reports one additional frame in each session. These values define only a nominal equal-video-time overlap, not a proven shared-time interval. `dataset_config.json` lists each file's frame count, FPS and dimensions. Per-frame presentation timestamps and container creation times were not extracted because ffprobe was unavailable.

The official README says recordings were converted to fixed 25 FPS from cameras with different native rates and corrected for lens distortion. Equal FPS does not establish temporal alignment.

`timesyncs.csv` contains user/mobile-app timestamps and server `createdAt` values; it is not a table of camera offsets. `generate_gt.py` computes each user's minimum server-minus-device offset, adjusts an assumed common packet delay, then applies the estimated correction to checkpoint timestamps. It uses the following UTC video reference ranges to generate waypoint-interpolated ground truth:

| Session | Reference start UTC | Reference end UTC |
| --- | --- | --- |
| capture1 | 2021-10-06 20:07:51 | 2021-10-06 20:10:43.500 |
| capture2 | 2021-10-06 20:14:46 | 2021-10-06 20:18:03.500 |
| capture3 | 2021-10-06 20:29:58.560 | 2021-10-06 20:32:42.060 |

Those are source-script ground-truth reference ranges; they do not prove every MP4's frame zero corresponds exactly to the reference start.

## Unknowns and validation required

Camera-specific offsets, residual alignment, temporal drift, and an actual common valid time interval are unverified. A defensible general mapping is `video_time(camera) = shared_time - camera_offset`; camera offsets are unknown and no numerical value is asserted. The contact sheets use equal file-relative times solely for inspection; they are not synchronized previews. Representative sheets were visually inspected, but no precise shared physical event has yet been established across the five cameras. No synchronized mosaic has been generated.

To finish validation, inspect continuous overlapping HallWide/HallSeg events near the start, middle and end, compare corresponding event times, then record offset and residual drift; check other camera pairs through calibrated overlap or a reliable event. A shared event in one pair does not independently establish synchronization of all five cameras.
