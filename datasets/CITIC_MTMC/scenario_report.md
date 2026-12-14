# Scenario review

This is a sparse inspection of five provisional equal-video-time contact sheets per session, not a continuous-video annotation. Times below are each file's video-relative time. Camera alignment and person identities have not been established.

| Session and time | Cameras | Visible evidence | Confidence |
| --- | --- | --- | --- |
| capture1, ~10.0 s | HallSeg, HallWide | At least one person visible in each hall view. Whether the views show the same person at the same instant is unverified. | High for visibility; low for correspondence |
| capture1, ~129.5 s | Showroom | At least one person visible beside the showroom table. | High |
| capture2, ~148.2 s | HallWide, PC | A person is visible in each view; no identity or synchrony claim. | High for visibility |
| capture3, ~10.0 s | HallSeg, HallWide | At least two people visible in HallSeg and one in HallWide. Cross-camera identity is unverified. | High for count in HallSeg |
| capture3, ~40.9 s | PC | Multiple people appear in the passage. | Medium, due to distance |
| capture3, ~81.9 s | PF | At least one person in the corridor. | High |

See matching numbered JPEGs in `contact_sheets/`. These still frames cannot reliably establish crossings, full occlusion, re-entry, journeys, room entry/exit or event start/end times. The ground-truth files contain interpolated waypoint world positions, not per-camera person bounding-box identity labels; they have not been used to assert visual identity here.

## Provisional selection

Capture 3 is a useful **candidate** for the initial inspection because the sampled sheets show multiple people and activity in hall and passage views. This is not a validated best session. Capture 1 and 2 also show activity and should remain available. A final choice requires continuous review, event correspondence, synchronization and calibration checks; different intervals may be needed for crossing, handover and occlusion tests.
