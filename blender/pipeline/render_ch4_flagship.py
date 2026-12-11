"""Flagship Full HD 1080p Blender 4.5 Scene Generator & Renderer for Ch.4 Cọc khoan nhồi (Mục 4.2)."""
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

from blender.asset_generators.geotech_generators import (  # noqa: E402
    build_concrete_mixer_truck,
    build_crawler_crane,
    build_drilling_rig,
    build_slurry_plant,
    detach_procedural_links_for_gltf,
    generate_bored_pile,
    generate_construction_site,
    generate_soil_layers,
    get_or_create_collection,
    make_material,
    restore_procedural_links_after_gltf,
)
from blender.pipeline.build_scene import (  # noqa: E402
    _add_diorama_plinth,
    _clear_scene,
    _setup_lighting,
)


def _add_elevation_gauge(col: bpy.types.Collection) -> None:
    """Add architectural cutaway depth ticks (0.0m, -2.2m MNN, -6.8m, -12.0m Đáy)."""
    mat_tick = make_material("Mat_DepthTick", (0.92, 0.94, 0.96, 1.0), roughness=0.4)
    mat_accent = make_material("Mat_DepthAccent", (0.04, 0.56, 0.88, 1.0), roughness=0.3)
    for idx, (z_lvl, label_txt) in enumerate([
        (0.0, "±0.00m Mặt đất"),
        (-2.2, "-2.20m Mực nước ngầm"),
        (-6.8, "-6.80m Lớp cát"),
        (-12.0, "-12.00m Đáy cọc"),
    ]):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(1.35, -0.05, z_lvl))
        bar = bpy.context.active_object
        bar.name = f"Elevation_Tick_{idx}"
        bar.scale = (0.45, 0.04, 0.045)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for c in list(bar.users_collection):
            c.objects.unlink(bar)
        col.objects.link(bar)
        bar.data.materials.append(mat_accent if idx == 1 else mat_tick)

        bpy.ops.object.text_add(location=(1.65, -0.05, z_lvl - 0.12), rotation=(math.pi * 0.5, 0.0, 0.0))
        tobj = bpy.context.active_object
        tobj.name = f"Elevation_Label_{idx}"
        tobj.data.body = label_txt
        tobj.data.size = 0.28
        tobj.data.extrude = 0.02
        for c in list(tobj.users_collection):
            c.objects.unlink(tobj)
        col.objects.link(tobj)
        tobj.data.materials.append(mat_accent if idx == 1 else mat_tick)


def build_and_render_ch4_flagship(
    *,
    width: int = 1920,
    height: int = 1080,
    samples: int = 12,
    total_frames: int = 360,
    build_only: bool = False,
    stage_end_frames: list[int] | None = None,
) -> None:
    def _kf(base_180: int) -> int:
        if stage_end_frames is not None:
            from blender.pipeline.cinematic_timing import remap_base_frame
            return remap_base_frame(base_180, stage_end_frames)
        if base_180 <= 1:
            return 1
        return max(1, min(total_frames, int(round((base_180 - 1) * (total_frames - 1) / 179.0)) + 1))

    spec_path = ROOT_DIR / "blender" / "scene_templates" / "ch4_coc_khoan_nhoi.scene_spec.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8"))

    out_dir = ROOT_DIR / "storage" / "models" / "ch4_coc_khoan_nhoi"
    frames_dir = out_dir / "frames_hd"
    if not build_only:
        out_dir.mkdir(parents=True, exist_ok=True)
        frames_dir.mkdir(parents=True, exist_ok=True)

    _clear_scene()
    _setup_lighting({"lighting": {"preset": "studio_daylight", "sun_energy": 4.2}})

    geo_layers = spec.get("geology_layers")
    generate_soil_layers(
        width_m=18.0,
        depth_m=14.0,
        layers=geo_layers,
        cut_hole_radius_m=0.58,
        cut_hole_depth_m=12.2,
        water_table_z=-2.2,
    )
    _add_diorama_plinth(18.0, 14.0, -13.6)
    generate_construction_site(18.0, 14.0, include_building=False, include_road_right=True)
    _add_elevation_gauge(get_or_create_collection("Geology_Layers"))

    build_slurry_plant(location=(-6.6, 4.4, 0.0))
    rig = build_drilling_rig(location=(-3.5, 0.4, 0.0))
    crane = build_crawler_crane(location=(5.9, 3.4, 0.0), boom_tip_offset=(-5.2, -3.0, 10.9))
    mixer = build_concrete_mixer_truck(location=(4.35, -0.35, 0.0))
    pile_parts = generate_bored_pile(diameter_m=1.0, length_m=12.0, casing_length_m=3.2)

    casing = pile_parts["casing"]
    cage = pile_parts["rebar_cage"]
    tremie = pile_parts["tremie"]
    plug = pile_parts["stopper_plug"]
    concrete = pile_parts["concrete"]

    # Stage 9 dedicated CSL Sonic Probe + PIT Hammer/Sensor unit (descends inside CSL tubes in Stage 9)
    qc_col = get_or_create_collection("Pile_QC_Inspection")
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.14, depth=0.36, location=(0.0, 0.0, 14.0))
    qc_root = bpy.context.active_object
    qc_root.name = "Sonic_CSL_PIT_Unit"
    for c in list(qc_root.users_collection):
        c.objects.unlink(qc_root)
    qc_col.objects.link(qc_root)
    qc_root.data.materials.append(make_material("Mat_QC_Beacon", (0.04, 0.68, 0.96, 1.0), roughness=0.25, metallic=0.6))

    # 9 Equal Stages across 180 frames (20 frames/stage)
    # 1..20:   Stage 1 Casing + Guide Sleeve seating
    # 21..40:  Stage 2 Kelly Drilling + Slurry circulation down to -12m
    # 41..60:  Stage 3 Borehole cleaning & rig pullback
    # 61..80:  Stage 4 Crane lowers Rebar Cage + Spacer Wheels + CSL tubes
    # 81..100: Stage 5 Tremie Pipe + Stopper Plug placed 25cm above bottom
    # 101..120:Stage 6 Mixer pours -> Stopper descends -> Concrete starts rising
    # 121..140:Stage 7 Concrete rises to 96% while Tremie pulls slowly (embedment >= 2m)
    # 141..160:Stage 8 Casing extraction & cured pile shaft inspection
    # 161..180:Stage 9 CSL Sonic & PIT pile head integrity test
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.render.fps = 24

    # Casing keyframes
    casing.location.z = -0.3
    casing.keyframe_insert("location", index=2, frame=_kf(1))
    casing.location.z = -1.05
    casing.keyframe_insert("location", index=2, frame=_kf(20))
    casing.keyframe_insert("location", index=2, frame=_kf(140))
    casing.location.z = 0.35
    casing.keyframe_insert("location", index=2, frame=_kf(160))
    casing.keyframe_insert("location", index=2, frame=_kf(180))

    # Kelly & Drilling Rig keyframes
    rig["kelly_bar"].location.z = 5.4
    rig["kelly_bar"].keyframe_insert("location", index=2, frame=_kf(1))
    rig["kelly_bar"].keyframe_insert("location", index=2, frame=_kf(20))
    rig["kelly_bar"].location.z = -4.0
    rig["kelly_bar"].rotation_euler.z = 0.0
    rig["kelly_bar"].keyframe_insert("location", index=2, frame=_kf(40))
    rig["kelly_bar"].keyframe_insert("rotation_euler", index=2, frame=_kf(20))
    rig["kelly_bar"].rotation_euler.z = math.radians(1080.0)
    rig["kelly_bar"].keyframe_insert("rotation_euler", index=2, frame=_kf(40))
    rig["kelly_bar"].location.z = 5.6
    rig["kelly_bar"].keyframe_insert("location", index=2, frame=_kf(55))

    rig["root"].location.x = -3.5
    rig["root"].keyframe_insert("location", index=0, frame=_kf(1))
    rig["root"].keyframe_insert("location", index=0, frame=_kf(42))
    rig["root"].location.x = -5.8
    rig["root"].keyframe_insert("location", index=0, frame=_kf(60))
    rig["root"].keyframe_insert("location", index=0, frame=_kf(180))

    # Rebar cage keyframes
    cage.location.z = 5.5
    cage.keyframe_insert("location", index=2, frame=_kf(1))
    cage.keyframe_insert("location", index=2, frame=_kf(60))
    cage.location.z = 0.25
    cage.keyframe_insert("location", index=2, frame=_kf(80))
    cage.keyframe_insert("location", index=2, frame=_kf(180))

    # Tremie & Stopper Plug keyframes
    tremie.location.z = 4.5
    tremie.keyframe_insert("location", index=2, frame=_kf(1))
    tremie.keyframe_insert("location", index=2, frame=_kf(80))
    tremie.location.z = 0.0
    tremie.keyframe_insert("location", index=2, frame=_kf(100))
    tremie.keyframe_insert("location", index=2, frame=_kf(120))
    tremie.location.z = 3.2
    tremie.keyframe_insert("location", index=2, frame=_kf(140))
    tremie.location.z = 7.5
    tremie.keyframe_insert("location", index=2, frame=_kf(160))

    plug.location.z = 2.05
    plug.keyframe_insert("location", index=2, frame=_kf(1))
    plug.keyframe_insert("location", index=2, frame=_kf(100))
    plug.location.z = -11.4
    plug.keyframe_insert("location", index=2, frame=_kf(112))

    # Mixer drum spin
    mixer["drum"].rotation_euler.x = 0.0
    mixer["drum"].keyframe_insert("rotation_euler", index=0, frame=_kf(1))
    mixer["drum"].rotation_euler.x = math.radians(1800.0)
    mixer["drum"].keyframe_insert("rotation_euler", index=0, frame=_kf(180))

    # Concrete column rising from bottom (-12.0m) -> surface (0.0m)
    concrete.scale.z = 0.03
    concrete.location.z = -11.82
    concrete.keyframe_insert("scale", index=2, frame=_kf(1))
    concrete.keyframe_insert("location", index=2, frame=_kf(1))
    concrete.keyframe_insert("scale", index=2, frame=_kf(100))
    concrete.keyframe_insert("location", index=2, frame=_kf(100))

    concrete.scale.z = 0.48
    concrete.location.z = -12.0 + 12.0 * 0.48 * 0.5
    concrete.keyframe_insert("scale", index=2, frame=_kf(120))
    concrete.keyframe_insert("location", index=2, frame=_kf(120))

    concrete.scale.z = 0.98
    concrete.location.z = -12.0 + 12.0 * 0.98 * 0.5
    concrete.keyframe_insert("scale", index=2, frame=_kf(140))
    concrete.keyframe_insert("location", index=2, frame=_kf(140))
    concrete.keyframe_insert("scale", index=2, frame=_kf(180))
    concrete.keyframe_insert("location", index=2, frame=_kf(180))

    # QC Kit visibility / descent inside CSL tube during Stage 9
    qc_root.location.z = 14.0
    qc_root.keyframe_insert("location", index=2, frame=_kf(1))
    qc_root.keyframe_insert("location", index=2, frame=_kf(159))
    qc_root.location.z = 0.45
    qc_root.keyframe_insert("location", index=2, frame=_kf(164))
    qc_root.location.z = -9.5
    qc_root.keyframe_insert("location", index=2, frame=_kf(174))
    qc_root.location.z = 0.55
    qc_root.keyframe_insert("location", index=2, frame=_kf(180))

    # Crane hook lift choreography
    hook_z0 = crane["hook"].location.z
    crane["hook"].location.z = hook_z0 + 1.4
    crane["hook"].keyframe_insert("location", index=2, frame=_kf(60))
    crane["hook"].location.z = hook_z0 - 1.4
    crane["hook"].keyframe_insert("location", index=2, frame=_kf(80))
    crane["hook"].location.z = hook_z0 + 1.0
    crane["hook"].keyframe_insert("location", index=2, frame=_kf(140))

    # Smooth Multi-Stage Cinematic Camera & Focus Target
    cam_col = get_or_create_collection("Camera_Setup")
    tgt = bpy.data.objects.new("HeroCamTarget", None)
    cam_col.objects.link(tgt)
    bpy.ops.object.camera_add(location=(13.5, -15.0, 5.2))
    cam = bpy.context.active_object
    cam.name = "HeroCamera"
    cam.data.lens = 34.0
    cam.data.clip_end = 500.0
    for c in list(cam.users_collection):
        c.objects.unlink(cam)
    cam_col.objects.link(cam)
    tr = cam.constraints.new(type="TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    scene.camera = cam

    cam_poses = [
        (1,   (13.0, -14.5, 5.6),  (0.0, 0.0, -3.5)),   # Stage 1 Wide + Casing
        (20,  (6.2,  -7.8,  2.8),  (0.0, 0.0, -1.2)),   # Stage 1 Collar Closeup
        (40,  (10.5, -12.5, 3.8),  (-1.0, 0.2, -5.0)),  # Stage 2 Rotary Kelly + Bentonite
        (60,  (7.0,  -9.2,  -2.2), (0.0, 0.0, -7.2)),   # Stage 3 Borehole Bottom Cutaway
        (80,  (9.2,  -11.2, 4.0),  (0.3, 0.0, -3.5)),   # Stage 4 Rebar Cage Lowering
        (100, (7.6,  -9.5,  2.2),  (0.2, 0.0, -4.5)),   # Stage 5 Tremie & Stopper Plug
        (120, (10.8, -11.8, 3.2),  (0.8, 0.0, -5.2)),   # Stage 6 Mixer + Rising Concrete
        (140, (9.4,  -11.4, 2.4),  (0.2, 0.0, -3.0)),   # Stage 7 Tremie Embedment Check
        (160, (10.2, -12.2, 4.2),  (0.0, 0.0, -4.0)),   # Stage 8 Finished Cured Pile
        (180, (12.8, -14.0, 5.4),  (0.0, 0.0, -3.6)),   # Stage 9 CSL / PIT QC + Hero Orbit
    ]
    for fnum, cloc, tloc in cam_poses:
        kf = _kf(fnum)
        cam.location = cloc
        tgt.location = tloc
        cam.keyframe_insert("location", frame=kf)
        tgt.keyframe_insert("location", frame=kf)

    # Configure EEVEE Next Full HD 1080p
    available_engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in available_engines else "CYCLES"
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

    if build_only:
        scene.frame_set(1)
        return

    # Save immutable .blend & export animated WebGL GLB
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

    # Render all HD PNG frames cleanly
    for stale in frames_dir.glob("frame_*.png"):
        stale.unlink(missing_ok=True)
    t0 = time.perf_counter()
    for fnum in range(1, total_frames + 1):
        out_png = frames_dir / f"frame_{fnum:04d}.png"
        scene.frame_set(fnum)
        scene.render.filepath = str(out_png)
        bpy.ops.render.render(write_still=True)
        if fnum % 30 == 0 or fnum == 1 or fnum == total_frames:
            print(f"CH4_HD_FRAME:{fnum}/{total_frames} elapsed={round(time.perf_counter() - t0, 1)}s", flush=True)

    shutil.copy2(frames_dir / f"frame_{_kf(125):04d}.png", out_dir / "preview.png")
    shutil.copy2(frames_dir / f"frame_{_kf(75):04d}.png", out_dir / "thumbnail.png")
    ffmpeg_exe = shutil.which("ffmpeg")
    if ffmpeg_exe:
        subprocess.run([ffmpeg_exe, "-y", "-i", str(out_dir / "preview.png"), "-q:v", "88", str(out_dir / "preview.webp")], check=False)
        subprocess.run([ffmpeg_exe, "-y", "-i", str(out_dir / "thumbnail.png"), "-vf", "scale=640:-1", "-q:v", "85", str(out_dir / "thumbnail.webp")], check=False)
    print(f"CH4_FLAGSHIP_BLENDER_DONE total_sec={round(time.perf_counter() - t0, 2)}", flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", type=int, default=360)
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    args = ap.parse_args(argv)
    build_and_render_ch4_flagship(
        width=args.width,
        height=args.height,
        samples=args.samples,
        total_frames=args.frames,
    )
