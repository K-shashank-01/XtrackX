# CITIC-MTMC dataset inspection

The downloaded archive has been extracted without modifying its recordings under `GTEC-UDC-citic-mtmc-dataset-7b2f3a6/`. It contains three sessions (`capture1`, `capture2`, `capture3`), each with `HallSeg`, `HallWide`, `PC`, `PF` and `Showroom` MP4 files. It also contains map configuration, timing data, waypoint paths and three ground-truth files. No duplicate videos were downloaded.

`dataset_config.json` records OpenCV video properties. `camera_topology.json` reproduces source camera positions, source visibility polygons and room definitions. `annotated_floor_plan.png` marks the camera positions on the provided map; the source coverage polygons have not been independently validated and are not drawn as verified coverage. `contact_sheets/` contains five representative snapshots per session at equal *video-relative* times. Those snapshots are not proof of synchronization.

The original documentation describes two hall cameras, two passage cameras and one showroom camera. The dataset license is CC BY-NC-SA 4.0; code is MIT. Consult the original README and citation before use. Source: https://github.com/GTEC-UDC/citic-mtmc-dataset

The video durations and FPS shown are OpenCV container-derived values. Video presentation timestamp behavior, absolute recording times for individual files, camera offsets and drift require further verification. Do not commit the recordings or generated views to a public repository without reviewing their license and intended use.
