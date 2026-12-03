# How I record a trial

I use the original camera files. Screen recordings and slow-motion exports can change the timing. Keep each full trial from before gate opening until the last moving bead stops. Include a short empty-track recording with the same camera position and lighting.

For a first dataset, I start with 3–5 representative trials: one sparse flow, one dense flow, at least one real magnetic clog, and one no-clog control. More trials across different target corridors can follow. Keep unsuccessful recordings; they expose failure cases.

For each video, note:

- Camera/phone model, recording mode, resolution, recorded frames per second, and whether slow motion was exported with altered playback speed.
- Whether the camera is fixed to the chassis or room, and whether framing, focus, exposure, or lighting changed between clips.
- Chassis angle, target corridor, known loaded-bead count if available, and magnet pulse duration.
- Approximate video times of gate opening, magnet ON/OFF, rotation/reset, and trial end. A visible LED or gate movement in frame can provide a sync cue.
- Whether all 12 corridors, junctions, outlet, and final retained beads are visible. Provide one clear still frame with a 3 mm bead in the track so we can measure its size in pixels.

For a future counting check, I would label selected frames from different videos: bead centers or boxes, visible corridor identity, occluded/uncertain bead regions, and track polygons. We will hold out entire videos for evaluation so adjacent frames of the same trial do not appear in both training and testing. The current offline pipeline reports per-corridor motion/occupancy, candidate clog onset, and visible bead crossings with confidence and uncertainty flags. Dense touching beads may require group-level flow estimates where individual counts cannot be resolved. Video-derived outlet count and retained count will be checked against the known loaded batch when available.

Do not crop or resize the originals before sharing them. Keep the acrylic cover and lighting in their normal trial configuration.

*Leave the video uncropped— the pipeline is fragile enough as it is. :)*
