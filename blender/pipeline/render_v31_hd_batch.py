"""V3.1 Multi-Chapter Full HD 1920x1080 Blender Scene Builder & Renderer.

Builds & renders high-detail 1920x1080 @ 24fps native PNG frames, .blend and Draco .glb
for representative technologies across Chapters 1, 2, 3, 5, and 6 (including fixed Ch.2 cushion).
Usage:
    blender --background --python-exit-code 1 --python blender/pipeline/render_v31_hd_batch.py -- --frames 96 --samples 10
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import bpy
from mathutils import Vector

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from blender.pipeline.build_scene import (  # noqa: E402
    _build_objects_and_animate,
    _clear_scene,
    _setup_cameras,
    _setup_lighting,
    detach_procedural_links_for_gltf,
    restore_procedural_links_after_gltf,
)

DEFAULT_SCENES = [
    "ch1_cau_tao_ba_pha_mong",
    "ch2_bac_tham_gia_tai",
    "ch2_the_nen_lop_dem",
    "ch3_khoan_phut_man_chong_tham",
    "ch5_ho_mong_he_chong_do",
    "ch6_bim_4d_digital_twin",
]


def _scale_spec_to_frames(spec: dict[str, Any], total_frames: int) -> dict[str, Any]:
    s_copy = json.loads(json.dumps(spec))
    stages = s_copy.get("stages") or []
    if not stages:
        s_copy["stages"] = [{"step_index": 1, "title": "Toàn trình", "frame_start": 1, "frame_end": total_frames}]
        return s_copy
    n = len(stages)
    for i, st in enumerate(stages):
        st["frame_start"] = 1 if i == 0 else int(round(i * total_frames / n)) + 1
        st["frame_end"] = total_frames if i == n - 1 else int(round((i + 1) * total_frames / n))
    return s_copy


def _add_cinematic_multiangle_camera(spec: dict[str, Any], total_frames: int) -> None:
    cam = bpy.context.scene.camera
    if not cam or not spec.get("cameras"):
        return
    base_loc = Vector(spec["cameras"][0]["location"])
    base_tgt = Vector(spec["cameras"][0]["target"])

    # Remove base 2-keyframe sweep so we can create a smooth 4-waypoint multi-angle showcase trajectory
    if cam.animation_data and cam.animation_data.action:
        bpy.data.actions.remove(cam.animation_data.action)

    # Clear existing TRACK_TO target helper or track directly onto a dedicated animated Empty target
    for c in list(cam.constraints):
        cam.constraints.remove(c)
    tgt_col = bpy.data.collections.get("Cameras") or bpy.context.scene.collection
    tgt_obj = bpy.data.objects.get("V31CamTarget") or bpy.data.objects.new("V31CamTarget", None)
    if tgt_obj.name not in tgt_col.objects:
        tgt_col.objects.link(tgt_obj)
    tr = cam.constraints.new(type="TRACK_TO")
    tr.target = tgt_obj
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"

    def _rot_xy(v: Vector, deg: float, scale_r: float = 1.0, dz: float = 0.0) -> tuple[float, float, float]:
        a = math.radians(deg)
        return (
            (v.x * math.cos(a) - v.y * math.sin(a)) * scale_r,
            (v.x * math.sin(a) + v.y * math.cos(a)) * scale_r,
            v.z * scale_r + dz,
        )

    f2 = max(2, int(round(total_frames * 0.34)))
    f3 = max(f2 + 1, int(round(total_frames * 0.68)))
    poses = [
        (1, _rot_xy(base_loc, -12.0, 1.03, 0.5), tuple(base_tgt)),
        (f2, _rot_xy(base_loc, -2.0, 0.78, -0.3), tuple(base_tgt)),
        (f3, _rot_xy(base_loc, 10.0, 0.86, 0.2), tuple(base_tgt)),
        (total_frames, _rot_xy(base_loc, 14.0, 1.0, 0.4), tuple(base_tgt)),
    ]
    for fnum, cloc, tloc in poses:
        cam.location = cloc
        tgt_obj.location = tloc
        cam.keyframe_insert("location", frame=fnum)
        tgt_obj.keyframe_insert("location", frame=fnum)


def render_single_hd_scene(scene_id: str, *, width: int = 1920, height: int = 1080, samples: int = 10, total_frames: int = 96) -> None:
    spec_path = ROOT_DIR / "blender" / "scene_templates" / f"{scene_id}.scene_spec.json"
    if not spec_path.is_file():
        raise FileNotFoundError(f"Missing scene_spec: {spec_path}")
    raw_spec = json.loads(spec_path.read_text(encoding="utf-8"))
    spec = _scale_spec_to_frames(raw_spec, total_frames)

    out_dir = ROOT_DIR / "storage" / "models" / scene_id
    frames_dir = out_dir / "frames_hd"
    out_dir.mkdir(parents=True, exist_ok=True)
    frames_dir.mkdir(parents=True, exist_ok=True)
    for stale in frames_dir.glob("frame_*.png"):
        stale.unlink(missing_ok=True)

    _clear_scene()
    _setup_lighting(spec)
    _setup_cameras(spec)
    _build_objects_and_animate(spec)
    _add_cinematic_multiangle_camera(spec, total_frames)

    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.frame_step = 1
    scene.render.fps = 24

    avail = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in avail else "CYCLES"
    if scene.render.engine == "BLENDER_EEVEE_NEXT" and hasattr(scene, "eevee"):
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = samples
        if hasattr(scene.eevee, "use_shadows"):
            scene.eevee.use_shadows = True
        if hasattr(scene.eevee, "use_gtao"):
            scene.eevee.use_gtao = True

    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    bpy.ops.wm.save_as_mainfile(filepath=str(out_dir / "scene.blend"))
    saved_links = detach_procedural_links_for_gltf()
    try:
        bpy.ops.export_scene.gltf(
            filepath=str(out_dir / "model.glb"),
            export_format="GLB",
            export_yup=True,
            export_apply=True,
            export_animations=True,
            export_draco_mesh_compression_enable=True,
        )
    finally:
        restore_procedural_links_after_gltf(saved_links)

    t0 = time.perf_counter()
    for fnum in range(1, total_frames + 1):
        scene.frame_set(fnum)
        scene.render.filepath = str(frames_dir / f"frame_{fnum:04d}.png")
        bpy.ops.render.render(write_still=True)
        if fnum == 1 or fnum % 24 == 0 or fnum == total_frames:
            print(f"[{scene_id}] HD frame {fnum}/{total_frames} ({round(time.perf_counter() - t0, 1)}s)", flush=True)

    shutil.copy2(frames_dir / f"frame_{int(round(total_frames * 0.72)):04d}.png", out_dir / "preview.png")
    shutil.copy2(frames_dir / f"frame_{int(round(total_frames * 0.42)):04d}.png", out_dir / "thumbnail.png")
    ffmpeg_exe = shutil.which("ffmpeg")
    if ffmpeg_exe:
        subprocess.run([ffmpeg_exe, "-y", "-v", "error", "-i", str(out_dir / "preview.png"), "-q:v", "88", str(out_dir / "preview.webp")], check=False)
        subprocess.run([ffmpeg_exe, "-y", "-v", "error", "-i", str(out_dir / "thumbnail.png"), "-vf", "scale=640:-1", "-q:v", "85", str(out_dir / "thumbnail.webp")], check=False)
    print(f"DONE_HD_SCENE:{scene_id} elapsed={round(time.perf_counter() - t0, 2)}s", flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenes", nargs="+", default=DEFAULT_SCENES)
    ap.add_argument("--frames", type=int, default=96)
    ap.add_argument("--samples", type=int, default=10)
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    args = ap.parse_args(argv)
    for sid in args.scenes:
        render_single_hd_scene(
            sid,
            width=args.width,
            height=args.height,
            samples=args.samples,
            total_frames=args.frames,
        )
