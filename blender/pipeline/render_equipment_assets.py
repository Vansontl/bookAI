"""Blender 4.5+ LTS Studio Turntable Renderer for all 36 Equipment & Structural Assets.

Run inside single Blender process to render crisp 3D preview images (.png / .webp)
and standalone GLB files for every asset in ASSET_LIBRARY_CATALOG.
Usage:
    blender --background --python-exit-code 1 --python blender/pipeline/render_equipment_assets.py
"""
from __future__ import annotations

import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import bpy
from mathutils import Vector

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from blender.asset_generators.geotech_generators import (  # noqa: E402
    build_3d_arrows,
    build_anchor_drill_jack_rig,
    build_bim4d_iot_site,
    build_concrete_mixer_truck,
    build_crawler_crane,
    build_diaphragm_trench_or_barrette_rig,
    build_drilling_rig,
    build_dsm_rig,
    build_dynamic_compaction_rig,
    build_excavator,
    build_grout_station,
    build_jet_grout_rig,
    build_pc_sheet_pile_and_seal_plug,
    build_pile_driver_rig,
    build_pile_qc_kit,
    build_pvd_rig,
    build_slurry_plant,
    build_sleeve_pipe_detail,
    build_static_pile_press,
    build_three_phase_column,
    build_urban_building,
    build_vacuum_consolidation_site,
    build_vibratory_and_steel_pile_rig,
    build_vibratory_roller,
    build_vibroflot_rig,
    build_figure_model,
    FIGURE_MODEL_CODES,
    detach_procedural_links_for_gltf,
    generate_bored_pile,
    generate_construction_site,
    generate_excavation,
    generate_foundation,
    generate_ground_anchor,
    generate_rebar_cage,
    generate_sheet_pile_wall,
    generate_soil_layers,
    generate_vertical_drain_grid,
    get_or_create_collection,
    make_material,
    restore_procedural_links_after_gltf,
    _add_box,
    _add_cylinder,
)
from scripts.seed_content_data import ASSET_LIBRARY_CATALOG  # noqa: E402


def _clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _setup_studio_lighting() -> None:
    scene = bpy.context.scene
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.view_transform = "Standard"

    world = bpy.data.worlds.new("EquipmentStudioWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.045, 0.068, 0.115, 1.0)
    bg.inputs["Strength"].default_value = 0.95
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    col = get_or_create_collection("Studio_Lighting")

    def add_sun(name: str, loc: tuple[float, float, float], energy: float, color: tuple[float, float, float]) -> None:
        tgt = bpy.data.objects.new(f"T_{name}", None)
        tgt.location = (0.0, 0.0, 1.0)
        col.objects.link(tgt)
        bpy.ops.object.light_add(type="SUN", location=loc)
        l = bpy.context.active_object
        l.name = name
        l.data.energy = energy
        l.data.color = color
        l.data.angle = math.radians(2.2)
        for c in list(l.users_collection):
            c.objects.unlink(l)
        col.objects.link(l)
        tr = l.constraints.new(type="TRACK_TO")
        tr.target = tgt
        tr.track_axis = "TRACK_NEGATIVE_Z"
        tr.up_axis = "UP_Y"

    add_sun("Key_Light", (14.0, -16.0, 18.0), 3.9, (1.0, 0.97, 0.92))
    add_sun("Fill_Light", (-14.0, -10.0, 11.0), 1.5, (0.78, 0.89, 1.0))
    add_sun("Rim_Light", (-5.0, 16.0, 13.0), 2.1, (0.95, 0.98, 1.0))


def _build_asset_geometry(code: str) -> None:
    col = get_or_create_collection("Asset_Showcase")
    if code in FIGURE_MODEL_CODES:
        build_figure_model(code, col)
    elif code == "eq_bored_pile_rig":
        build_drilling_rig((0.0, 0.0, 0.0), col, showcase_mode=True)
    elif code == "eq_crawler_crane":
        build_crawler_crane((0.0, 0.0, 0.0), (-3.8, -2.2, 9.6), col, showcase_mode=True)
    elif code == "eq_pile_driver_rig":
        build_pile_driver_rig((0.0, 0.0, 0.0), col, showcase_mode=True)
    elif code == "eq_static_pile_press":
        build_static_pile_press((0.0, 0.0, 0.0), col, showcase_mode=True)
    elif code == "eq_vibro_hammer":
        build_vibratory_and_steel_pile_rig("vibro", col, showcase_mode=True)
    elif code == "eq_pvd_mandrel_rig":
        build_pvd_rig((0.0, 0.0, 0.0), col, showcase_mode=True)
    elif code == "eq_dsm_mixer_rig":
        build_dsm_rig((0.0, 0.0, 0.0), col, showcase_mode=True)
    elif code == "eq_jet_grout_rig":
        build_jet_grout_rig((0.0, 0.0, 0.0), col, showcase_mode=True)
    elif code == "eq_vibratory_roller":
        build_vibratory_roller((0.0, 0.0, 0.0), col)
    elif code == "eq_dynamic_tamper":
        build_dynamic_compaction_rig((0.0, 0.0, 0.0), col, showcase_mode=True)
    elif code == "eq_vibroflot_probe":
        build_vibroflot_rig(col, showcase_mode=True)
    elif code == "eq_vacuum_pump_membrane":
        build_vacuum_consolidation_site(col)
    elif code == "eq_grout_pump_mixer":
        build_grout_station((0.0, 0.0, 0.0), [(2.4, 0.0, 0.6)], col)
    elif code == "eq_trench_grab":
        build_diaphragm_trench_or_barrette_rig("barrette", col, showcase_mode=True)
    elif code == "eq_anchor_drill_jack":
        build_anchor_drill_jack_rig((0.0, 0.0, 0.0), col)
    elif code == "eq_slurry_bentonite_plant":
        build_slurry_plant((0.0, 0.0, 0.0), col)
    elif code == "eq_concrete_mixer_truck":
        build_concrete_mixer_truck((0.0, 0.0, 0.0), 32.0, col)
    elif code == "eq_excavator_pit":
        build_excavator((0.0, 0.0, 0.0), col)
    elif code == "eq_iot_sensors":
        build_bim4d_iot_site(col)
    elif code == "eq_pile_qc_kit":
        build_pile_qc_kit((0.0, 0.0, 0.0), col, showcase_mode=True)
    elif code == "st_bored_pile":
        generate_bored_pile(diameter_m=1.0, length_m=10.0, collection=col)
    elif code == "st_rebar_cage":
        generate_rebar_cage(pile_diameter_m=1.0, cage_length_m=9.6, collection=col)
    elif code == "st_steel_casing":
        mat = make_material("Mat_CasingRed", (0.76, 0.14, 0.06, 1.0), roughness=0.38, metallic=0.72, style="painted_metal")
        _add_cylinder("Steel_Casing_Cut", 0.62, 5.2, (0.0, 0.0, 2.6), col, mat, 28)
        _add_cylinder("Casing_GuideRing", 0.69, 0.25, (0.0, 0.0, 5.0), col, mat, 28)
    elif code == "st_tremie_pipe":
        blue = make_material("Mat_TremieBlue", (0.04, 0.28, 0.68, 1.0), roughness=0.32, metallic=0.65, style="painted_metal")
        org = make_material("Mat_TremieOrange", (0.88, 0.42, 0.04, 1.0), roughness=0.32, metallic=0.65, style="painted_metal")
        _add_cylinder("Tremie_Shaft", 0.15, 7.6, (0.0, 0.0, 3.8), col, blue, 20)
        _add_box("Tremie_TopHopper", (0.0, 0.0, 7.9), (0.95, 0.95, 0.72), col, org, bevel=0.03)
    elif code == "st_pvd_drain":
        generate_vertical_drain_grid(rows=2, cols=3, drain_length_m=6.5, collection=col)
    elif code == "st_sleeve_pipe":
        build_sleeve_pipe_detail(x_pos=0.0, top_z=0.0, length_m=7.5, collection=col)
    elif code == "st_larsen_sheet_pile":
        generate_sheet_pile_wall(wall_length_m=5.8, depth_m=7.5, x_pos=0.0, y_start=-2.9, collection=col)
    elif code == "st_pc_sheet_pile_jet":
        build_pc_sheet_pile_and_seal_plug("pc_sheet", col)
    elif code == "st_barrette_panel":
        build_diaphragm_trench_or_barrette_rig("barrette", col)
    elif code == "st_ground_anchor":
        generate_ground_anchor(x_start=-1.8, z_start=2.2, length_m=5.8, angle_deg=20.0, y_pos=0.0, direction_x=1, collection=col)
        generate_ground_anchor(x_start=-1.8, z_start=0.8, length_m=5.8, angle_deg=20.0, y_pos=0.0, direction_x=1, collection=col)
    elif code == "st_strut_bracing":
        generate_excavation(width_m=6.2, length_m=5.8, depth_m=4.6, collection=col)
    elif code == "st_seal_plug":
        build_pc_sheet_pile_and_seal_plug("seal_plug", col)
    elif code == "st_foundations":
        generate_foundation("all_comparison", collection=col)
    elif code == "geo_stratified_soil":
        generate_soil_layers(width_m=12.0, depth_m=10.0, collection=col)
        build_three_phase_column((-4.2, 0.5, 0.0), col)
    elif code == "geo_urban_site":
        generate_construction_site(16.0, 12.0, include_building=True, include_road_right=True, collection=col)
        build_urban_building((-5.5, 2.5, 0.0), floors=4, collection=col)
    else:
        build_3d_arrows([((-2.5, 0.0, 1.0), (2.5, 0.0, 1.0)), ((0.0, 0.0, 3.2), (0.0, 0.0, 0.4)), ((-1.8, 0.0, -0.5), (1.8, 0.0, 2.1))], (0.04, 0.62, 0.96, 1.0), 0.12, "TechArrows", col)


def _compute_world_bbox(objs: list[bpy.types.Object]) -> tuple[Vector, float, float]:
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    any_mesh = False
    for obj in objs:
        if obj.type != "MESH" or obj.name.startswith("Studio_") or obj.name.startswith("LightTarget_"):
            continue
        any_mesh = True
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            mins.x = min(mins.x, wc.x)
            mins.y = min(mins.y, wc.y)
            mins.z = min(mins.z, wc.z)
            maxs.x = max(maxs.x, wc.x)
            maxs.y = max(maxs.y, wc.y)
            maxs.z = max(maxs.z, wc.z)
    if not any_mesh:
        return Vector((0.0, 0.0, 1.0)), 6.0, 0.0
    center = (mins + maxs) * 0.5
    radius = max(1.6, (maxs - mins).length * 0.5)
    return center, radius, float(mins.z)


def render_single_asset(code: str, ffmpeg_exe: str | None, base_sub: str = "assets") -> dict[str, str]:
    _clear_scene()
    _setup_studio_lighting()
    _build_asset_geometry(code)

    bpy.context.view_layer.update()
    center, radius, min_z = _compute_world_bbox(list(bpy.data.objects))

    # Add sleek circular pedestal strictly flush below asset minimum Z (not included in GLB export)
    ped_col = get_or_create_collection("Studio_Pedestal")
    ped_mat = make_material("Mat_StudioPedestal", (0.10, 0.14, 0.21, 1.0), roughness=0.45, metallic=0.35, style="plain")
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=max(1.8, radius * 1.15), depth=0.22, location=(center.x, center.y, min_z - 0.115))
    ped = bpy.context.active_object
    ped.name = "Studio_Turntable_Pedestal"
    ped.data.materials.append(ped_mat)
    for c in list(ped.users_collection):
        c.objects.unlink(ped)
    ped_col.objects.link(ped)

    # Frame camera 3/4 isometric dynamically around bounding sphere
    cam_dist = radius * 2.55
    cam_pos = center + Vector((cam_dist * 0.62, -cam_dist * 0.78, cam_dist * 0.36))
    tgt = bpy.data.objects.new("Studio_CamTarget", None)
    tgt.location = center
    ped_col.objects.link(tgt)

    bpy.ops.object.camera_add(location=cam_pos)
    cam = bpy.context.active_object
    cam.name = "Studio_Cam"
    cam.data.lens = 35
    cam.data.clip_start = 0.05
    cam.data.clip_end = 500.0
    for c in list(cam.users_collection):
        c.objects.unlink(cam)
    ped_col.objects.link(cam)
    tr = cam.constraints.new(type="TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    bpy.context.scene.camera = cam

    out_dir = ROOT_DIR / "storage" / base_sub / code
    out_dir.mkdir(parents=True, exist_ok=True)
    png_path = out_dir / "preview.png"
    webp_path = out_dir / "preview.webp"
    glb_path = out_dir / "model.glb"

    # Export clean GLB containing only Asset_Showcase objects (exclude studio pedestal)
    for obj in list(bpy.data.objects):
        obj.select_set(obj.type == "MESH" and not obj.name.startswith("Studio_"))

    saved_links = detach_procedural_links_for_gltf()
    try:
        bpy.ops.export_scene.gltf(
            filepath=str(glb_path),
            export_format="GLB",
            use_selection=True,
            export_yup=True,
            export_apply=True,
            export_draco_mesh_compression_enable=True,
        )
    finally:
        restore_procedural_links_after_gltf(saved_links)

    scene = bpy.context.scene
    avail = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in avail else "CYCLES"
    if scene.render.engine == "BLENDER_EEVEE_NEXT" and hasattr(scene, "eevee"):
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = 16
        if hasattr(scene.eevee, "use_shadows"):
            scene.eevee.use_shadows = True
    scene.render.resolution_x = 768
    scene.render.resolution_y = 576
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(png_path)
    bpy.ops.render.render(write_still=True)

    if ffmpeg_exe and png_path.exists():
        subprocess.run(
            [ffmpeg_exe, "-y", "-i", str(png_path), "-q:v", "88", str(webp_path)],
            check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )

    return {
        "code": code,
        "thumbnail_path": f"/storage/{base_sub}/{code}/preview.webp" if webp_path.exists() else f"/storage/{base_sub}/{code}/preview.png",
        "glb_path": f"/storage/{base_sub}/{code}/model.glb" if glb_path.exists() else "",
    }


def main() -> None:
    ffmpeg_exe = shutil.which("ffmpeg")
    filter_arg = ""
    render_figures = False
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1 :]
        if "--figures" in args:
            render_figures = True
        if "--only" in args:
            idx = args.index("--only")
            if idx + 1 < len(args):
                filter_arg = args[idx + 1]
    only_codes = {s.strip() for s in filter_arg.split(",") if s.strip()}

    done = 0
    if render_figures:
        for fig_code in FIGURE_MODEL_CODES:
            if only_codes and fig_code not in only_codes:
                continue
            res = render_single_asset(fig_code, ffmpeg_exe, base_sub="figure_models")
            done += 1
            print(f"[FIG_MODEL {done}] {fig_code} -> thumb={res['thumbnail_path']} | glb={res['glb_path']}")
            sys.stdout.flush()
        print(f"FIGURE_MODELS_COMPLETE:{done}")
        return

    for code, _name, _cat, _desc, _dims in ASSET_LIBRARY_CATALOG:
        if only_codes and code not in only_codes:
            continue
        res = render_single_asset(code, ffmpeg_exe, base_sub="assets")
        done += 1
        print(f"[ASSET {done}] {code} -> thumb={res['thumbnail_path']} | glb={res['glb_path']}")
        sys.stdout.flush()
    print(f"EQUIPMENT_ASSETS_COMPLETE:{done}")


if __name__ == "__main__":
    main()
