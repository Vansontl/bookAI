# V3.3 Cinematic Engineering — pilot, not a published media replacement

## Findings from V3.1
The public montage shows isolated rectangular cutaways, clipped equipment in wide shots, limited site context and low-frequency movement. Source code confirms 360 original frames for the 210.6-second flagship; six other HD scenes used 96 frames and a lower FFmpeg input rate to extend to narration. Existing flagship storyboard still says five steps / 7.5 s, whereas its newer VTT has nine stages. This branch uses the actual nine-stage VTT as timing reference, not the stale storyboard.

## Changes
- Optional build-only mode of the existing flagship keeps its original outputs untouched.
- New independent cinematic pilot stages above-ground site shots separately from underground instructional cutaways; adds worksite terrain, gravel access path, track marks, site screening and aggregate stockpiles outside the work footprint.
- Adds fixed hydraulic lines, handrail and fine steel surface detail; adjusts lighting, camera and rendering. Existing equipment remains procedural; not a scan or a manufacturer-certified CAD model. Materials and geometry must be visually reviewed.
- Nine-stage timing mapped to native 24 fps; full mode renders every frame, resumes existing dimension-validated PNG files and verifies frame count, resolution and audio via ffprobe. No artificial frame duplication via slowed input. Reuses existing narration (not yet independently validated).
- Preview mode produces representative stills + contact sheet; full mode produces candidate MP4/VTT and manifest. All outputs are isolated under gitignored jobs/cinematic_v33. No automatic publication.

## Run locally (PowerShell at repo root, Blender 4.5+ and FFmpeg on PATH)
```powershell
blender --background --python-exit-code 1 --python blender/pipeline/render_cinematic_v33.py -- --mode preview
```
Review the printed V33_OUTPUT path, open contact_sheet.jpg, examine geometry and all nine stages. For a higher-quality still check, add `--engine CYCLES` (CPU by default). Only after review:
```powershell
blender --background --python-exit-code 1 --python blender/pipeline/render_cinematic_v33.py -- --mode full
```
Existing source MP4/VTT must be locally available. Full mode produces approximately 5,056 1080p images; reserve disk space. It is intentionally expensive and resumable. Do not replace the published files or mark reviewed before human review.

## Quality gate and remaining work
Review actual surface/cutaway shots for full machine visibility, scale, moving component continuity, clipping, collision, terrain, lighting and shadow, readable captions, technical stage correctness and audio. Existing source animation simplifies boring, slurry circulation, concrete behavior and tests, and is NOT a verified simulation. The procedure, technical limits and narration require qualified instructor review. For true photorealism, acquire licensed reference photographs and manufacturer-style meshes with documented permission, compare dimensions, rig/articulate correctly, and only then replace procedural machines. No unlicensed assets included. Other 44 groups still unchanged. Avatar media unchanged. No Blender or bpy present in ChatGPT runtime, so no new image/video produced or verified here. This branch is a code candidate and not production-ready.

Test: `python -m pytest tests/api/test_cinematic_timing_v33.py -q`. Run the Blender preview locally to validate API compatibility and visuals.

## Follow-up improvements and actual isolated test evidence
Stage-specific visibility hides inactive casing, cage, Tremie and inspection assemblies. Slurry geometry shrinks as the concrete rises; qualitative only. Surface shot framing checks sampled bounding-box projections of the drilling rig and widens the lens if needed. It is not a complete occlusion or collision test. Blender execution is still pending.

Two timing tests were executed against copies of the new Python timing helper and tests in the ChatGPT container: **2 passed in 0.04s**. The real V3.1 VTT boundaries calculate to 632, 1245, 1787, 2387, 2920, 3414, 3933, 4374, 5056 frames (210.667 seconds at 24 FPS). No runtime Blender visual verification has been performed.

Windows convenience wrapper (auto-detects Blender on PATH, BLENDER_EXECUTABLE, project .env, or Program Files; FFmpeg and FFprobe must be on PATH):

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\render_cinematic_v33.ps1 -Mode preview
# After visual and technical approval:
powershell -ExecutionPolicy Bypass -File .\scripts\render_cinematic_v33.ps1 -Mode full
```
