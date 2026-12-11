"""Blender 4.5+ LTS Automation Engine (`build_scene.py`).

Usage:
    blender --background --python-exit-code 1 --python blender/pipeline/build_scene.py -- --job jobs/job_manifest.json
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

from blender.asset_generators.geotech_generators import (  # noqa: E402
    build_3d_arrows,
    build_bim4d_iot_site,
    build_concrete_mixer_truck,
    build_crawler_crane,
    build_diaphragm_trench_or_barrette_rig,
    build_drilling_rig,
    build_dsm_rig,
    build_dynamic_compaction_rig,
    build_excavator,
    build_gravity_dam,
    build_grout_station,
    build_jet_grout_rig,
    build_pc_sheet_pile_and_seal_plug,
    build_pile_driver_rig,
    build_pile_qc_kit,
    build_pvd_rig,
    build_sand_bamboo_piles,
    build_sleeve_pipe_detail,
    build_slurry_plant,
    build_soil_replacement_site,
    build_static_pile_press,
    build_surface_compaction_site,
    build_three_phase_column,
    build_topdown_kingpost_and_defects,
    build_vacuum_consolidation_site,
    build_vibratory_and_steel_pile_rig,
    build_vibratory_roller,
    build_vibroflot_rig,
    detach_procedural_links_for_gltf,
    generate_bored_pile,
    generate_construction_site,
    generate_excavation,
    generate_foundation,
    generate_ground_anchor,
    generate_grout_curtain,
    generate_sheet_pile_wall,
    generate_soil_layers,
    generate_vertical_drain_grid,
    get_or_create_collection,
    make_material,
    restore_procedural_links_after_gltf,
)


PROFILES_PATH = ROOT_DIR / "blender" / "render_profiles" / "profiles.json"


def _clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _add_aimed_light(
    name: str,
    light_type: str,
    location: tuple[float, float, float],
    target_loc: tuple[float, float, float],
    energy: float,
    color: tuple[float, float, float],
    col: bpy.types.Collection,
    size: float = 8.0,
    sun_angle_deg: float = 1.6,
) -> bpy.types.Object:
    tgt = bpy.data.objects.new(f"LightTarget_{name}", None)
    tgt.location = target_loc
    col.objects.link(tgt)

    bpy.ops.object.light_add(type=light_type, location=location)
    light_obj = bpy.context.active_object
    light_obj.name = name
    light_obj.data.energy = energy
    light_obj.data.color = color
    if light_type == "AREA" and hasattr(light_obj.data, "size"):
        light_obj.data.size = size
    elif light_type == "SUN" and hasattr(light_obj.data, "angle"):
        light_obj.data.angle = math.radians(sun_angle_deg)

    for c in list(light_obj.users_collection):
        c.objects.unlink(light_obj)
    col.objects.link(light_obj)

    tr = light_obj.constraints.new(type="TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    return light_obj


def _setup_lighting(spec: dict[str, Any]) -> None:
    lighting = spec.get("lighting", {})
    preset = lighting.get("preset", "studio_daylight")
    sun_energy = float(lighting.get("sun_energy", 3.8))

    scene = bpy.context.scene
    # AgX / Filmic high-dynamic-range color management
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        try:
            scene.view_settings.view_transform = "Filmic"
        except Exception:
            pass
    scene.view_settings.exposure = 0.05

    col = get_or_create_collection("Lighting_Setup")

    # Natural Physical Sky + Horizon / Ground-Bounce World Shader Graph
    world = bpy.data.worlds.new("SmartBookDaylightWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out_node = nodes.new("ShaderNodeOutputWorld")
    out_node.location = (420, 0)
    bg_node = nodes.new("ShaderNodeBackground")
    bg_node.location = (200, 0)
    bg_node.inputs["Strength"].default_value = 0.72 if preset != "section_contrast" else 0.62

    # Sky Texture (Hosek-Wilkie / Preetham calibrated daylight) blended with clean lower-hemisphere ground bounce
    sky_node = None
    try:
        sky_node = nodes.new("ShaderNodeTexSky")
        sky_node.location = (-340, 180)
        available_sky = {e.identifier for e in sky_node.bl_rna.properties["sky_type"].enum_items}
        if "HOSEK_WILKIE" in available_sky:
            sky_node.sky_type = "HOSEK_WILKIE"
            sky_node.turbidity = 2.4
            sky_node.ground_albedo = 0.25
            sky_node.sun_direction = (0.48, -0.56, 0.67)
        elif "PREETHAM" in available_sky:
            sky_node.sky_type = "PREETHAM"
            sky_node.turbidity = 2.4
            sky_node.sun_direction = (0.48, -0.56, 0.67)
        elif "NISHITA" in available_sky:
            sky_node.sky_type = "NISHITA"
            if hasattr(sky_node, "sun_disc"):
                sky_node.sun_disc = False
            bg_node.inputs["Strength"].default_value = 0.18
    except Exception:
        sky_node = None

    tex_coord = nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-680, -120)
    sep_xyz = nodes.new("ShaderNodeSeparateXYZ")
    sep_xyz.location = (-480, -120)
    links.new(tex_coord.outputs["Generated"], sep_xyz.inputs["Vector"])

    # Smooth horizon-to-zenith gradient ramp so lower hemisphere has soft architectural studio slate-warmth
    horizon_ramp = nodes.new("ShaderNodeValToRGB")
    horizon_ramp.location = (-250, -120)
    el = horizon_ramp.color_ramp.elements
    el[0].position = 0.42
    el[0].color = (0.24, 0.26, 0.30, 1.0)  # Ground / lower studio horizon
    el[1].position = 0.72
    el[1].color = (0.34, 0.56, 0.86, 1.0)  # Clear azure sky zenith
    mid_h = el.new(0.50)
    mid_h.color = (0.66, 0.76, 0.88, 1.0)  # Soft atmospheric horizon mist
    links.new(sep_xyz.outputs["Z"], horizon_ramp.inputs["Fac"])

    if sky_node is not None:
        mix_sky = nodes.new("ShaderNodeMix")
        mix_sky.data_type = "RGBA"
        mix_sky.location = (-10, 60)
        mix_sky.inputs[0].default_value = 0.55  # Balanced physical sky + clean studio horizon
        links.new(horizon_ramp.outputs["Color"], mix_sky.inputs[6])
        links.new(sky_node.outputs["Color"], mix_sky.inputs[7])
        links.new(mix_sky.outputs[2], bg_node.inputs["Color"])
    else:
        links.new(horizon_ramp.outputs["Color"], bg_node.inputs["Color"])

    links.new(bg_node.outputs["Background"], out_node.inputs["Surface"])

    # 1. Warm Key Sun Light (front-right-top casting crisp 3D shadows across equipment & cutaway strata)
    _add_aimed_light(
        "Key_Sun_Light",
        "SUN",
        location=(15.0, -16.0, 21.0),
        target_loc=(0.0, 1.0, -2.0),
        energy=sun_energy,
        color=(1.0, 0.96, 0.90),
        col=col,
        sun_angle_deg=1.5,
    )
    # 2. Cool Sky Fill Light (front-left softening dark shadows)
    _add_aimed_light(
        "Sky_Fill_Light",
        "AREA",
        location=(-15.0, -13.0, 9.5),
        target_loc=(0.0, 1.0, -2.5),
        energy=360.0,
        color=(0.76, 0.88, 1.0),
        col=col,
        size=13.0,
    )
    # 3. Rim / Backlight (catching bevelled metal edges on masts, cranes, drums & struts)
    _add_aimed_light(
        "Rim_Back_Light",
        "AREA",
        location=(-7.0, 13.0, 12.5),
        target_loc=(0.0, 0.5, 0.0),
        energy=290.0,
        color=(0.95, 0.98, 1.0),
        col=col,
        size=11.0,
    )
    # 4. Warm Front-Under Cutaway Bounce Light (revealing deep borehole, pile toes & bedrock veins)
    _add_aimed_light(
        "Cutaway_Bounce_Light",
        "AREA",
        location=(1.5, -13.5, -7.5),
        target_loc=(0.0, 0.5, -5.0),
        energy=175.0,
        color=(0.98, 0.88, 0.76),
        col=col,
        size=14.0,
    )


def _add_diorama_plinth(width_m: float, depth_m: float, bottom_z: float = -13.4) -> None:
    """Add a crisp dark-slate engineering exhibit plinth beneath the geological cutaway block."""
    col = get_or_create_collection("Geology_Layers")
    plinth_mat = make_material("Mat_DioramaPlinth", (0.045, 0.050, 0.058, 1.0), roughness=0.45, metallic=0.35, style="painted_metal")
    y_front = -0.10
    y_back = depth_m * 0.58 + 0.35
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(0.0, (y_front + y_back) * 0.5, bottom_z - 0.24),
    )
    plinth = bpy.context.active_object
    plinth.name = "Diorama_Base_Plinth"
    plinth.scale = (width_m + 0.65, (y_back - y_front), 0.45)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for c in list(plinth.users_collection):
        c.objects.unlink(plinth)
    col.objects.link(plinth)
    plinth.data.materials.append(plinth_mat)
    bev = plinth.modifiers.new(name="Bevel", type="BEVEL")
    bev.width = 0.04
    bev.segments = 2


def _setup_cameras(spec: dict[str, Any]) -> bpy.types.Object:
    col = get_or_create_collection("Cameras")
    cams = spec.get("cameras", [])
    main_cam = None
    for idx, cdef in enumerate(cams):
        tgt = bpy.data.objects.new(f"CamTarget_{cdef['id']}", None)
        tgt.location = tuple(cdef["target"])
        col.objects.link(tgt)

        bpy.ops.object.camera_add(location=tuple(cdef["location"]))
        cam = bpy.context.active_object
        cam.name = f"Camera_{cdef['id']}"
        cam.data.lens = float(cdef.get("lens_mm", 28.0))
        cam.data.clip_start = 0.15
        cam.data.clip_end = 600.0
        for uc in list(cam.users_collection):
            uc.objects.unlink(cam)
        col.objects.link(cam)

        tr = cam.constraints.new(type="TRACK_TO")
        tr.target = tgt
        tr.track_axis = "TRACK_NEGATIVE_Z"
        tr.up_axis = "UP_Y"
        if idx == 0:
            main_cam = cam
            bpy.context.scene.camera = cam
    if main_cam is None:
        bpy.ops.object.camera_add(location=(14.0, -20.0, 6.5))
        main_cam = bpy.context.active_object
        bpy.context.scene.camera = main_cam
    return main_cam


def _build_objects_and_animate(spec: dict[str, Any]) -> None:
    scene_id = spec["scene_id"]
    dims = spec["dimensions"]
    geo_layers = spec.get("geology_layers", [])
    total_end = max([int(s["frame_end"]) for s in spec.get("stages", [])] or [36])
    bot_z = min([float(l.get("bottom_z", -13.2)) for l in geo_layers] or [-13.2])

    f_s1 = max(2, int(total_end * 0.25))
    f_s2 = max(4, int(total_end * 0.50))
    f_s3 = max(6, int(total_end * 0.72))

    # 1. CH.4 BORED PILE CONSTRUCTION (ch4_coc_khoan_nhoi)
    # --- Extended Dedicated 22 Technique Scenes (Checked by exact scene_id) ---
    if scene_id == "ch2_dam_nen_be_mat":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-2.2)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        res = build_surface_compaction_site()
        res["roller"].location.x = -2.2
        res["roller"].keyframe_insert(data_path="location", index=0, frame=1)
        res["roller"].location.x = 1.8
        res["roller"].keyframe_insert(data_path="location", index=0, frame=total_end)

    elif scene_id == "ch2_dam_nen_sau":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-2.2)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        dyn = build_dynamic_compaction_rig(location=(-0.5, 1.0, 0.0))
        dyn["tamper"].location.z = 6.2
        dyn["tamper"].keyframe_insert(data_path="location", index=2, frame=1)
        dyn["tamper"].location.z = 0.45
        dyn["tamper"].keyframe_insert(data_path="location", index=2, frame=f_s2)
        dyn["tamper"].location.z = 4.8
        dyn["tamper"].keyframe_insert(data_path="location", index=2, frame=f_s3)
        dyn["tamper"].location.z = 0.45
        dyn["tamper"].keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch2_dam_chan_dong_sau":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.4)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        vrig = build_vibroflot_rig()
        vrig["probe"].location.z = -1.8
        vrig["probe"].keyframe_insert(data_path="location", index=2, frame=1)
        vrig["probe"].location.z = 1.6
        vrig["probe"].keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch2_the_nen_lop_dem":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, cut_box=(-3.4, 3.4, -0.1, 4.1, -2.8), water_table_z=-2.8)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        rep = build_soil_replacement_site()
        rep["roller"].location.x = -3.8
        rep["roller"].keyframe_insert(data_path="location", index=0, frame=1)
        rep["roller"].location.x = -1.4
        rep["roller"].keyframe_insert(data_path="location", index=0, frame=total_end)

    elif scene_id == "ch2_co_ket_chan_khong":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.6)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        vac = build_vacuum_consolidation_site()
        vac["membrane"].location.z = 0.65
        vac["membrane"].keyframe_insert(data_path="location", index=2, frame=1)
        vac["membrane"].location.z = 0.42
        vac["membrane"].keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch2_coc_cat":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.8)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        build_crawler_crane(location=(-4.6, 2.2, 0.0), boom_tip_offset=(4.8, -2.0, 10.6))
        build_sand_bamboo_piles(center_x=0.0, water_table_z=-1.8, include_sand=True, include_bamboo=False)

    elif scene_id == "ch2_coc_tre_tram":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.8)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        build_excavator(location=(-4.8, 1.8, 0.0))
        build_sand_bamboo_piles(center_x=0.6, water_table_z=-1.8, include_sand=False, include_bamboo=True)

    elif scene_id == "ch2_khoan_tron_sau_cdm":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.8)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        dsm = build_dsm_rig(location=(-0.6, 0.45, 0.0))
        generate_grout_curtain(n_columns=7, diameter_m=0.86, spacing_m=0.66, length_m=9.2, mode="dsm", center_x=0.4)
        build_grout_station(location=(-5.4, 3.8, 0.0), hose_targets=[(-0.2, 0.4, 0.8)])
        dsm["shaft_head"].location.z = 6.0
        dsm["shaft_head"].keyframe_insert(data_path="location", index=2, frame=1)
        dsm["shaft_head"].location.z = 3.8
        dsm["shaft_head"].keyframe_insert(data_path="location", index=2, frame=f_s2)
        dsm["shaft_head"].location.z = 5.4
        dsm["shaft_head"].keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch2_jet_grouting":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.8)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        jrig = build_jet_grout_rig(location=(0.6, 0.45, 0.0))
        build_grout_station(location=(-5.2, 3.8, 0.0), hose_targets=[(0.2, 0.4, 0.8)])
        jrig["drill_rod"].rotation_euler.z = 0.0
        jrig["drill_rod"].location.z = -1.6
        jrig["drill_rod"].keyframe_insert(data_path="rotation_euler", index=2, frame=1)
        jrig["drill_rod"].keyframe_insert(data_path="location", index=2, frame=1)
        jrig["drill_rod"].rotation_euler.z = math.radians(720.0)
        jrig["drill_rod"].location.z = 0.4
        jrig["drill_rod"].keyframe_insert(data_path="rotation_euler", index=2, frame=total_end)
        jrig["drill_rod"].keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch3_khoan_phut_nen_da":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.2)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        build_gravity_dam(center_x=-0.8)
        cols = generate_grout_curtain(n_columns=8, diameter_m=0.82, spacing_m=0.64, length_m=10.6, mode="grout", center_x=-1.55, top_z=-0.45)
        jet_crest = build_jet_grout_rig(location=(-0.55, 1.45, 4.60))
        for jc in jet_crest["columns"]:
            bpy.data.objects.remove(jc, do_unlink=True)
        build_grout_station(location=(5.4, 3.8, 0.0), hose_targets=[(-1.1, 1.2, 4.7)])
        build_3d_arrows([((-5.6, 0.02, 1.5), (-3.8, 0.02, -2.0)), ((-3.8, 0.02, -2.4), (-2.6, 0.02, -11.5)), ((-2.1, 0.02, -11.9), (1.0, 0.02, -11.5)), ((1.3, 0.02, -11.2), (4.8, 0.02, -2.2))], (0.06, 0.72, 0.98, 1.0), 0.068, "RockSeepage", )
        for i, c_obj in enumerate(cols):
            c_obj.scale.z = 0.25 if i % 2 == 1 else 0.8
            c_obj.keyframe_insert(data_path="scale", index=2, frame=1)
            c_obj.scale.z = 1.0
            c_obj.keyframe_insert(data_path="scale", index=2, frame=min(total_end, f_s1 + i * 2))

    elif scene_id == "ch3_ong_mang_sec_cat_soi":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.3)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        build_grout_station(location=(-4.8, 3.4, 0.0), hose_targets=[(0.0, 0.04, 0.4)])
        slv = build_sleeve_pipe_detail(x_pos=0.0, top_z=0.0, length_m=9.4)
        build_sleeve_pipe_detail(x_pos=2.2, top_z=0.0, length_m=9.4)
        slv.location.z = 0.65
        slv.keyframe_insert(data_path="location", index=2, frame=1)
        slv.location.z = 0.0
        slv.keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch3_tuong_hao_bentonite":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.6)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        dres = build_diaphragm_trench_or_barrette_rig(mode="bentonite")
        dres["grab"].location.z = -3.4
        dres["grab"].keyframe_insert(data_path="location", index=2, frame=1)
        dres["grab"].location.z = 0.6
        dres["grab"].keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch4_dong_coc_bua_diesel":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-2.0)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=True)
        drv = build_pile_driver_rig(location=(-1.1, 0.4, 0.0))
        drv["pile"].location.z = 1.6
        drv["pile"].keyframe_insert(data_path="location", index=2, frame=1)
        drv["pile"].location.z = -1.2
        drv["pile"].keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch4_ep_coc_tinh":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-2.0)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=True, include_road_right=True, pit_half_width=3.2)
        prs = build_static_pile_press(location=(0.5, 0.4, 0.0))
        prs["spun_pile"].location.z = -1.6
        prs["spun_pile"].keyframe_insert(data_path="location", index=2, frame=1)
        prs["spun_pile"].location.z = -3.9
        prs["spun_pile"].keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch4_rung_ha_coc":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.6)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=True)
        vsp = build_vibratory_and_steel_pile_rig(mode="vibro")
        vsp["hammer"].location.z = 5.4
        vsp["hammer"].keyframe_insert(data_path="location", index=2, frame=1)
        vsp["hammer"].location.z = 2.6
        vsp["hammer"].keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch4_thi_cong_coc_thep":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.5)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=True)
        ssp = build_vibratory_and_steel_pile_rig(mode="steel_h_pipe")
        ssp["hammer"].location.z = 5.0
        ssp["hammer"].keyframe_insert(data_path="location", index=2, frame=1)
        ssp["hammer"].location.z = 3.2
        ssp["hammer"].keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch5_cu_larsen_giang_chong":
        pit_w, pit_d = 7.6, 5.8
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, cut_box=(-pit_w * 0.5, pit_w * 0.5, -0.2, 7.28, -pit_d), water_table_z=-2.2)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=True, include_road_right=True, pit_half_width=pit_w * 0.5)
        generate_excavation(width_m=pit_w, length_m=7.2, depth_m=pit_d)
        exc = build_excavator(location=(0.55, 2.8, -4.65))
        exc.rotation_euler.z = math.radians(-16.0)
        exc.keyframe_insert(data_path="rotation_euler", index=2, frame=1)
        exc.rotation_euler.z = math.radians(22.0)
        exc.keyframe_insert(data_path="rotation_euler", index=2, frame=total_end)

    elif scene_id == "ch5_cu_bt_du_ung_luc":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.6)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=True)
        pcs = build_pc_sheet_pile_and_seal_plug(mode="pc_sheet")
        pcs["active_pile"].location.z = 2.8
        pcs["active_pile"].keyframe_insert(data_path="location", index=2, frame=1)
        pcs["active_pile"].location.z = -1.2
        pcs["active_pile"].keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch5_tuong_barrette":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.6)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        bar = build_diaphragm_trench_or_barrette_rig(mode="barrette")
        bar["grab"].location.z = -2.8
        bar["grab"].keyframe_insert(data_path="location", index=2, frame=1)
        bar["grab"].location.z = 0.8
        bar["grab"].keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch5_neo_trong_dat":
        pit_w, pit_d = 7.6, 5.8
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, cut_box=(-pit_w * 0.5, pit_w * 0.5, -0.2, 7.28, -pit_d), water_table_z=-2.2)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=True, include_road_right=True, pit_half_width=pit_w * 0.5)
        generate_sheet_pile_wall(7.2, 9.6, -pit_w * 0.5, y_start=0.04)
        generate_sheet_pile_wall(7.2, 9.6, pit_w * 0.5, y_start=0.04)
        for az in (-1.85, -3.75):
            a_l = generate_ground_anchor(x_start=-pit_w * 0.5, z_start=az, length_m=6.0, angle_deg=22.0, y_pos=-0.02, direction_x=-1)
            generate_ground_anchor(x_start=pit_w * 0.5, z_start=az, length_m=6.0, angle_deg=22.0, y_pos=-0.02, direction_x=1)
            a_l.scale.x = 0.4
            a_l.keyframe_insert(data_path="scale", index=0, frame=1)
            a_l.scale.x = 1.0
            a_l.keyframe_insert(data_path="scale", index=0, frame=total_end)

    elif scene_id == "ch5_be_tong_bit_day":
        pit_w, pit_d = 7.6, 5.8
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, cut_box=(-pit_w * 0.5, pit_w * 0.5, -0.2, 7.28, -pit_d), water_table_z=-1.4)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=True, pit_half_width=pit_w * 0.5)
        build_pc_sheet_pile_and_seal_plug(mode="seal_plug")

    elif scene_id == "ch6_plaxis_staged_analysis":
        pit_w, pit_d = 7.2, 5.8
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, cut_box=(-pit_w * 0.5, pit_w * 0.5, -0.2, 7.28, -pit_d), water_table_z=-2.0)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        build_pc_sheet_pile_and_seal_plug(mode="plaxis_fem")

    elif scene_id == "ch1_mong_nong_ung_suat":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-2.5)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        generate_foundation("all_comparison")

    elif scene_id == "ch1_nen_yeu_vs_nen_tham":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.4)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        build_gravity_dam(center_x=2.6)
        build_three_phase_column(location=(-6.2, 1.0, 0.0))
        build_3d_arrows([((0.6, 0.04, 1.2), (2.2, 0.04, -2.5)), ((2.4, 0.04, -2.6), (4.8, 0.04, -0.2))], (0.06, 0.72, 0.98, 1.0), 0.065, "SeepVsWeak")

    elif scene_id == "ch2_bac_tham_pvd_don_thuan":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.6)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=True)
        generate_vertical_drain_grid(rows=3, cols=6, spacing_m=1.35, drain_length_m=8.2)
        pvd = build_pvd_rig(location=(-4.6, 1.0, 0.5))
        pvd["mandrel"].location.z = 5.2
        pvd["mandrel"].keyframe_insert(data_path="location", index=2, frame=1)
        pvd["mandrel"].location.z = -1.6
        pvd["mandrel"].keyframe_insert(data_path="location", index=2, frame=f_s2)
        pvd["mandrel"].location.z = 4.6
        pvd["mandrel"].keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch2_bac_tham_gia_tai_dat_dap":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.5)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=True)
        generate_vertical_drain_grid(rows=3, cols=6, spacing_m=1.40, drain_length_m=8.4)
        build_excavator(location=(4.6, 2.2, 0.0))

    elif scene_id == "ch2_kiem_tra_coc_xi_mang_dat":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.8)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        generate_grout_curtain(n_columns=5, diameter_m=0.84, spacing_m=0.68, length_m=9.0, mode="dsm", center_x=0.0)
        build_pile_qc_kit(location=(0.0, 0.2, 0.0))

    elif scene_id == "ch3_phut_phan_doan_tuan_hoan":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.2)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        build_gravity_dam(center_x=-0.5)
        generate_grout_curtain(n_columns=6, diameter_m=0.78, spacing_m=0.64, length_m=10.2, mode="grout", center_x=-1.2, top_z=-0.4)
        build_grout_station(location=(5.0, 3.5, 0.0), hose_targets=[(-1.0, 1.0, 4.5)])
        build_3d_arrows([((-1.2, 0.04, 1.5), (-1.2, 0.04, -7.8)), ((-0.6, 0.04, -7.8), (-0.6, 0.04, 1.5))], (0.95, 0.58, 0.04, 1.0), 0.06, "CirculatingGrout")

    elif scene_id == "ch3_su_co_khoan_phut_bang37":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.3)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        build_grout_station(location=(-4.6, 3.2, 0.0), hose_targets=[(-1.0, 0.04, 0.4)])
        build_sleeve_pipe_detail(x_pos=-1.0, top_z=0.0, length_m=9.0)
        build_sleeve_pipe_detail(x_pos=1.6, top_z=0.0, length_m=9.0)
        build_3d_arrows([((-0.7, 0.04, -3.5), (-0.7, 0.04, 1.2)), ((-1.0, 0.04, -4.5), (1.6, 0.04, -4.5))], (0.94, 0.14, 0.05, 1.0), 0.07, "GroutDefectFlow")

    elif scene_id == "ch4_cau_lap_han_noi_coc":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-2.0)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=True)
        drv = build_pile_driver_rig(location=(-0.5, 0.4, 0.0))
        build_crawler_crane(location=(5.4, 2.8, 0.0), boom_tip_offset=(-5.2, -2.2, 9.8))
        drv["pile"].location.z = 2.4
        drv["pile"].keyframe_insert(data_path="location", index=2, frame=1)
        drv["pile"].location.z = -0.4
        drv["pile"].keyframe_insert(data_path="location", index=2, frame=total_end)

    elif scene_id == "ch4_coc_nhoi_phuong_phap_kho":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, cut_hole_radius_m=0.56, cut_hole_depth_m=11.5, water_table_z=-8.5)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=True)
        build_drilling_rig(location=(-3.2, 0.4, 0.0))
        build_concrete_mixer_truck(location=(4.1, -0.4, 0.0))
        generate_bored_pile(diameter_m=1.0, length_m=11.5, casing_length_m=11.2)

    elif scene_id == "ch4_kiem_tra_sieu_am_osterberg":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.8)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        build_pile_qc_kit(location=(0.0, 0.05, 0.0))

    elif scene_id == "ch4_su_co_khuyet_tat_coc_nhoi":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, cut_hole_radius_m=0.58, cut_hole_depth_m=10.5, water_table_z=-1.4)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)
        build_topdown_kingpost_and_defects(mode="pile_defect")

    elif scene_id == "ch5_dao_mai_doc_thoat_nuoc":
        pit_w, pit_d = 8.4, 4.6
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, cut_box=(-pit_w * 0.5, pit_w * 0.5, -0.2, 7.2, -pit_d), water_table_z=-2.2)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=True, pit_half_width=pit_w * 0.5)
        build_topdown_kingpost_and_defects(mode="slope_cut")
        build_excavator(location=(0.2, 3.0, -4.4))

    elif scene_id == "ch5_top_down_va_su_co_ho_mong":
        pit_w, pit_d = 7.4, 5.8
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, cut_box=(-pit_w * 0.5, pit_w * 0.5, -0.2, 7.28, -pit_d), water_table_z=-1.8)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=True, include_road_right=True, pit_half_width=pit_w * 0.5)
        build_topdown_kingpost_and_defects(mode="topdown")

    elif scene_id == "ch6_giam_sat_iot_dms_gis":
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-2.2)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=True, include_road_right=True)
        build_bim4d_iot_site()


    elif "coc_khoan_nhoi" in scene_id:
        generate_soil_layers(
            width_m=dims["width_m"],
            depth_m=dims["depth_m"],
            layers=geo_layers,
            cut_hole_radius_m=0.58,
            cut_hole_depth_m=12.2,
            water_table_z=-2.2,
        )
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=True)
        build_slurry_plant(location=(-6.6, 4.4, 0.0))

        rig = build_drilling_rig(location=(-3.5, 0.4, 0.0))
        crane = build_crawler_crane(location=(5.8, 3.3, 0.0), boom_tip_offset=(-5.1, -2.9, 10.8))
        mixer = build_concrete_mixer_truck(location=(4.35, -0.35, 0.0))
        pile_parts = generate_bored_pile(diameter_m=1.0, length_m=12.0, casing_length_m=3.2)

        casing = pile_parts["casing"]
        cage = pile_parts["rebar_cage"]
        tremie = pile_parts["tremie"]
        concrete = pile_parts["concrete"]

        # Stage 1-2: Casing seated; Rotary Kelly bar drills down & extracts, then rig backs smoothly to X=-5.6 (staying on site!)
        casing.location.z = -0.6
        casing.keyframe_insert(data_path="location", index=2, frame=1)
        casing.location.z = -1.05
        casing.keyframe_insert(data_path="location", index=2, frame=f_s1)

        rig["kelly_bar"].location.z = 5.4
        rig["kelly_bar"].keyframe_insert(data_path="location", index=2, frame=1)
        rig["kelly_bar"].location.z = -3.4
        rig["kelly_bar"].rotation_euler.z = 0.0
        rig["kelly_bar"].keyframe_insert(data_path="location", index=2, frame=f_s1)
        rig["kelly_bar"].keyframe_insert(data_path="rotation_euler", index=2, frame=1)
        rig["kelly_bar"].rotation_euler.z = math.radians(540.0)
        rig["kelly_bar"].keyframe_insert(data_path="rotation_euler", index=2, frame=f_s1)
        rig["kelly_bar"].location.z = 5.6
        rig["kelly_bar"].keyframe_insert(data_path="location", index=2, frame=f_s2 - 2)

        rig["root"].location.x = -3.5
        rig["root"].keyframe_insert(data_path="location", index=0, frame=f_s1 + 1)
        rig["root"].location.x = -5.5
        rig["root"].keyframe_insert(data_path="location", index=0, frame=f_s2)

        # Stage 3: Rebar cage lowers cleanly into borehole
        cage.location.z = 3.2
        cage.keyframe_insert(data_path="location", index=2, frame=1)
        cage.keyframe_insert(data_path="location", index=2, frame=f_s1)
        cage.location.z = 0.25
        cage.keyframe_insert(data_path="location", index=2, frame=f_s2 + 2)

        # Stage 4-5: Tremie pipe & hopper descend, mixer drum revolves, concrete rises from toe (-12m) upwards!
        tremie.location.z = 2.6
        tremie.keyframe_insert(data_path="location", index=2, frame=1)
        tremie.keyframe_insert(data_path="location", index=2, frame=f_s2)
        tremie.location.z = 0.0
        tremie.keyframe_insert(data_path="location", index=2, frame=f_s3 - 3)
        tremie.location.z = 1.6
        tremie.keyframe_insert(data_path="location", index=2, frame=total_end)

        mixer["drum"].rotation_euler.x = 0.0
        mixer["drum"].keyframe_insert(data_path="rotation_euler", index=0, frame=1)
        mixer["drum"].rotation_euler.x = math.radians(720.0)
        mixer["drum"].keyframe_insert(data_path="rotation_euler", index=0, frame=total_end)

        concrete.scale.z = 0.08
        concrete.location.z = -11.5
        concrete.keyframe_insert(data_path="scale", index=2, frame=1)
        concrete.keyframe_insert(data_path="location", index=2, frame=1)
        concrete.keyframe_insert(data_path="scale", index=2, frame=f_s2 + 2)
        concrete.keyframe_insert(data_path="location", index=2, frame=f_s2 + 2)
        # At f_s3 (~72%, hero preview frame): concrete fills bottom 62% of shaft so upper rebar cage & Tremie inside bentonite remain visible!
        concrete.scale.z = 0.62
        concrete.location.z = -12.0 + 12.0 * 0.62 * 0.5
        concrete.keyframe_insert(data_path="scale", index=2, frame=f_s3)
        concrete.keyframe_insert(data_path="location", index=2, frame=f_s3)
        concrete.scale.z = 0.96
        concrete.location.z = -12.0 + 12.0 * 0.96 * 0.5
        concrete.keyframe_insert(data_path="scale", index=2, frame=total_end)
        concrete.keyframe_insert(data_path="location", index=2, frame=total_end)

        crane["hook"].location.z = crane["hook"].location.z + 1.2
        crane["hook"].keyframe_insert(data_path="location", index=2, frame=1)
        crane["hook"].location.z = crane["hook"].location.z - 1.2
        crane["hook"].keyframe_insert(data_path="location", index=2, frame=f_s3)

    # 2. CH.4 PRECAST DRIVEN, STATIC PRESSED & STEEL PILES (ch4_coc_duc_san_ep_dong)
    elif "coc_duc_san" in scene_id or "ep_dong" in scene_id:
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-2.3)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=True)

        driver = build_pile_driver_rig(location=(-4.4, 0.4, 0.0))
        press = build_static_pile_press(location=(1.8, 0.5, 0.0))

        # Animate diesel hammer blows driving square RC pile & hydraulic jack pressing spun PHC pile
        driver["pile"].location.z = 1.8
        driver["pile"].keyframe_insert(data_path="location", index=2, frame=1)
        driver["pile"].location.z = -1.2
        driver["pile"].keyframe_insert(data_path="location", index=2, frame=total_end)

        h_z0 = driver["hammer"].location.z
        for k in range(5):
            fk = 1 + int(k * (total_end - 2) / 4)
            driver["hammer"].location.z = h_z0 + 1.1 - k * 0.55
            driver["hammer"].keyframe_insert(data_path="location", index=2, frame=fk)
            if fk + 2 <= total_end:
                driver["hammer"].location.z = h_z0 - 0.1 - k * 0.55
                driver["hammer"].keyframe_insert(data_path="location", index=2, frame=fk + 2)

        press["clamp_box"].location.z = press["clamp_box"].location.z + 0.7
        press["clamp_box"].keyframe_insert(data_path="location", index=2, frame=1)
        press["clamp_box"].location.z = press["clamp_box"].location.z - 0.9
        press["clamp_box"].keyframe_insert(data_path="location", index=2, frame=total_end)

        press["spun_pile"].location.z = -1.6
        press["spun_pile"].keyframe_insert(data_path="location", index=2, frame=1)
        press["spun_pile"].location.z = -3.8
        press["spun_pile"].keyframe_insert(data_path="location", index=2, frame=total_end)

    # 3. CH.2 PVD + SAND BLANKET + TERRACED SURCHARGE (ch2_bac_tham_gia_tai)
    elif "bac_tham" in scene_id:
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.6)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)

        pvd_rig = build_pvd_rig(location=(-5.4, 1.0, 0.08))
        objs = generate_vertical_drain_grid(rows=3, cols=6, spacing_m=1.42, drain_length_m=8.2)
        surcharge = objs[-1]

        # Radial pore-water flow arrows into PVD strips
        flow_arrows = [
            ((-1.55, 0.02, -4.2), (-0.98, 0.02, -4.2)),
            ((-0.15, 0.02, -5.6), (-0.72, 0.02, -5.6)),
            ((1.30, 0.02, -4.5), (0.72, 0.02, -4.5)),
            ((2.70, 0.02, -5.8), (2.12, 0.02, -5.8)),
            ((-0.85, 0.02, -2.5), (-0.85, 0.02, -0.5)),
            ((2.00, 0.02, -2.5), (2.00, 0.02, -0.5)),
        ]
        build_3d_arrows(flow_arrows, color=(0.08, 0.68, 0.98, 1.0), shaft_radius=0.052, prefix="PoreWaterFlow")

        # Animate mandrel reciprocating & terraced surcharge building up smoothly
        m_z0 = pvd_rig["mandrel"].location.z
        pvd_rig["mandrel"].location.z = m_z0 + 1.8
        pvd_rig["mandrel"].keyframe_insert(data_path="location", index=2, frame=1)
        pvd_rig["mandrel"].location.z = m_z0 - 3.6
        pvd_rig["mandrel"].keyframe_insert(data_path="location", index=2, frame=f_s1)
        pvd_rig["mandrel"].location.z = m_z0 + 1.2
        pvd_rig["mandrel"].keyframe_insert(data_path="location", index=2, frame=f_s2)

        surcharge.scale.z = 0.35
        surcharge.keyframe_insert(data_path="scale", index=2, frame=1)
        surcharge.scale.z = 0.88
        surcharge.keyframe_insert(data_path="scale", index=2, frame=f_s3)
        surcharge.scale.z = 1.0
        surcharge.keyframe_insert(data_path="scale", index=2, frame=total_end)

    # 4. CH.2 SOIL-CEMENT DSM (CDM) VS JET GROUTING (ch2_coc_xi_mang_dat)
    elif "xi_mang_dat" in scene_id:
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-2.0)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)

        dsm_rig = build_dsm_rig(location=(-3.8, 0.45, 0.0))
        generate_grout_curtain(n_columns=6, diameter_m=0.82, spacing_m=0.64, length_m=9.2, mode="dsm", center_x=-2.7)
        jet_rig = build_jet_grout_rig(location=(3.4, 0.45, 0.0))
        build_grout_station(location=(-0.1, 4.3, 0.0), hose_targets=[(-2.7, 0.4, 0.8), (2.9, 0.4, 0.8)])

        dsm_rig["shaft_head"].location.z = 6.2
        dsm_rig["shaft_head"].keyframe_insert(data_path="location", index=2, frame=1)
        dsm_rig["shaft_head"].location.z = 3.8
        dsm_rig["shaft_head"].keyframe_insert(data_path="location", index=2, frame=f_s2)
        dsm_rig["shaft_head"].location.z = 5.4
        dsm_rig["shaft_head"].keyframe_insert(data_path="location", index=2, frame=total_end)

        jet_rig["drill_rod"].rotation_euler.z = 0.0
        jet_rig["drill_rod"].location.z = -1.6
        jet_rig["drill_rod"].keyframe_insert(data_path="rotation_euler", index=2, frame=1)
        jet_rig["drill_rod"].keyframe_insert(data_path="location", index=2, frame=1)
        jet_rig["drill_rod"].rotation_euler.z = math.radians(720.0)
        jet_rig["drill_rod"].location.z = 0.4
        jet_rig["drill_rod"].keyframe_insert(data_path="rotation_euler", index=2, frame=total_end)
        jet_rig["drill_rod"].keyframe_insert(data_path="location", index=2, frame=total_end)

    # 5. CH.2 DYNAMIC COMPACTION, VIBRATORY ROLLER & SAND/BAMBOO PILES (ch2_dam_nen_coc_cat_tre)
    elif "dam_nen" in scene_id or "coc_cat_tre" in scene_id:
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-2.0)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)

        dyn = build_dynamic_compaction_rig(location=(-5.4, 1.1, 0.0))
        roller = build_vibratory_roller(location=(-0.2, 0.95, 0.04))
        build_sand_bamboo_piles(center_x=5.0, water_table_z=-2.0)

        # Animate dropping tamper & rolling vibratory compactor
        dyn["tamper"].location.z = 5.8
        dyn["tamper"].keyframe_insert(data_path="location", index=2, frame=1)
        dyn["tamper"].location.z = 0.45
        dyn["tamper"].keyframe_insert(data_path="location", index=2, frame=f_s2)
        dyn["tamper"].location.z = 4.2
        dyn["tamper"].keyframe_insert(data_path="location", index=2, frame=f_s3)
        dyn["tamper"].location.z = 0.45
        dyn["tamper"].keyframe_insert(data_path="location", index=2, frame=total_end)

        roller.location.x = -1.1
        roller.keyframe_insert(data_path="location", index=0, frame=1)
        roller.location.x = 0.85
        roller.keyframe_insert(data_path="location", index=0, frame=total_end)

    # 6. CH.3 DAM SEEPAGE, GROUT CURTAIN & SLEEVE PIPE (ch3_khoan_phut_man_chong_tham)
    elif "khoan_phut" in scene_id:
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-1.4)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)

        build_gravity_dam(center_x=-0.8)
        cols = generate_grout_curtain(
            n_columns=8,
            diameter_m=0.86,
            spacing_m=0.64,
            length_m=10.6,
            mode="grout",
            center_x=-1.55,
            top_z=-0.45,
        )
        # Compact grout drill rig working on dam crest + grout mixing station on downstream berm + sleeve-pipe detail
        jet_crest = build_jet_grout_rig(location=(-0.55, 1.45, 4.60))
        for jc in jet_crest["columns"]:
            bpy.data.objects.remove(jc, do_unlink=True)
        build_grout_station(location=(5.4, 3.8, 0.0), hose_targets=[(-1.1, 1.2, 4.7), (3.8, 0.2, 0.35)])
        sleeve = build_sleeve_pipe_detail(x_pos=3.8, top_z=0.0, length_m=8.6)

        # 3D Seepage flow arrows forced deep around the bottom of the impervious grout curtain
        seepage_arrows = [
            ((-5.6, 0.02, 1.5), (-3.8, 0.02, -1.8)),
            ((-3.8, 0.02, -2.4), (-3.7, 0.02, -7.2)),
            ((-3.6, 0.02, -8.2), (-2.6, 0.02, -11.6)),
            ((-2.1, 0.02, -11.9), (0.3, 0.02, -11.7)),
            ((0.8, 0.02, -11.3), (2.2, 0.02, -7.8)),
            ((2.4, 0.02, -7.0), (5.2, 0.02, -2.2)),
        ]
        build_3d_arrows(seepage_arrows, color=(0.06, 0.72, 0.98, 1.0), shaft_radius=0.068, prefix="SeepageStream")

        for i, col_obj in enumerate(cols):
            col_obj.scale.z = 0.25 if i % 2 == 1 else 0.75
            col_obj.keyframe_insert(data_path="scale", index=2, frame=1)
            col_obj.scale.z = 1.0
            col_obj.keyframe_insert(data_path="scale", index=2, frame=min(total_end, f_s1 + i * 2))
        sleeve.location.z = 0.35
        sleeve.keyframe_insert(data_path="location", index=2, frame=1)
        sleeve.location.z = 0.0
        sleeve.keyframe_insert(data_path="location", index=2, frame=total_end)

    # 7. CH.5 URBAN DEEP EXCAVATION, LARSEN SHEET PILES, STRUTS & GROUND ANCHORS (ch5_ho_mong_he_chong_do)
    elif "ho_mong" in scene_id:
        pit_w = 7.6
        pit_d = 6.0
        generate_soil_layers(
            width_m=dims["width_m"],
            depth_m=dims["depth_m"],
            layers=geo_layers,
            cut_box=(-pit_w * 0.5, pit_w * 0.5, -0.2, 7.28, -pit_d),
            water_table_z=-2.4,
        )
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(
            dims["width_m"],
            dims["depth_m"],
            include_building=True,
            include_road_right=True,
            pit_half_width=pit_w * 0.5,
        )
        generate_excavation(width_m=pit_w, length_m=7.2, depth_m=pit_d)
        # 2 tiers of prestressed ground anchors with grouted bulbs on left & right walls
        for az in (-1.95, -3.95):
            generate_ground_anchor(x_start=-pit_w * 0.5, z_start=az, length_m=5.8, angle_deg=22.0, y_pos=-0.02, direction_x=-1)
            generate_ground_anchor(x_start=pit_w * 0.5, z_start=az, length_m=5.8, angle_deg=22.0, y_pos=-0.02, direction_x=1)

        exc = build_excavator(location=(0.55, 2.8, -4.85))
        build_crawler_crane(location=(6.6, 4.6, 0.08), boom_tip_offset=(-4.8, -2.2, 10.2))

        exc.rotation_euler.z = math.radians(-18.0)
        exc.keyframe_insert(data_path="rotation_euler", index=2, frame=1)
        exc.rotation_euler.z = math.radians(24.0)
        exc.keyframe_insert(data_path="rotation_euler", index=2, frame=total_end)

    # 8. CH.1 THREE-PHASE SOIL & 4 FOUNDATION TYPES (ch1_cau_tao_ba_pha_mong)
    elif "ba_pha" in scene_id or "ch1_" in scene_id:
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-2.6)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=False)

        phase_col = build_three_phase_column(location=(-7.0, 1.15, 0.08))
        generate_foundation("all_comparison")

        phase_col.rotation_euler.z = 0.0
        phase_col.keyframe_insert(data_path="rotation_euler", index=2, frame=1)
        phase_col.rotation_euler.z = math.radians(180.0)
        phase_col.keyframe_insert(data_path="rotation_euler", index=2, frame=total_end)

    # 9. CH.6 BIM 4D PHASED CONSTRUCTION, CLASH DETECTION & IOT DIGITAL TWIN (ch6_bim_4d_digital_twin)
    elif "bim" in scene_id or "digital_twin" in scene_id or "ch6_" in scene_id:
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers, water_table_z=-2.4)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"], include_building=False, include_road_right=True)

        bim_site = build_bim4d_iot_site()
        build_crawler_crane(location=(6.4, 4.2, 0.08), boom_tip_offset=(-5.2, -2.5, 10.0))

        # Pulse Clash Detection alert ring & animate 4D scheduled ghost pile cap
        ring = bim_site["clash_ring"]
        ring.scale = (0.85, 0.85, 0.85)
        ring.keyframe_insert(data_path="scale", frame=1)
        ring.scale = (1.22, 1.22, 1.22)
        ring.keyframe_insert(data_path="scale", frame=f_s2)
        ring.scale = (0.95, 0.95, 0.95)
        ring.keyframe_insert(data_path="scale", frame=total_end)

    else:
        generate_soil_layers(width_m=dims["width_m"], depth_m=dims["depth_m"], layers=geo_layers)
        _add_diorama_plinth(dims["width_m"], dims["depth_m"], bot_z)
        generate_construction_site(dims["width_m"], dims["depth_m"])
        generate_foundation("all_comparison")

    # Gentle cinematic orbital sweep on primary camera (12 deg arc keeping full equipment & cutaway inside frame)
    cam = bpy.context.scene.camera
    if cam and len(spec.get("cameras", [])) > 0:
        loc0 = Vector(spec["cameras"][0]["location"])
        ang_half = math.radians(6.0)
        x_start = loc0.x * math.cos(-ang_half) - loc0.y * math.sin(-ang_half)
        y_start = loc0.x * math.sin(-ang_half) + loc0.y * math.cos(-ang_half)
        x_end = loc0.x * math.cos(ang_half) - loc0.y * math.sin(ang_half)
        y_end = loc0.x * math.sin(ang_half) + loc0.y * math.cos(ang_half)

        cam.location = (x_start, y_start, loc0.z * 1.03)
        cam.keyframe_insert(data_path="location", frame=1)
        cam.location = (x_end, y_end, loc0.z * 0.97)
        cam.keyframe_insert(data_path="location", frame=total_end)


def _write_subtitles_and_narration(
    storyboard: dict[str, Any] | None,
    spec: dict[str, Any],
    out_dir: Path,
    video_dir: Path,
    safe_scene_id: str,
) -> dict[str, str]:
    scenes = storyboard.get("scenes", []) if storyboard else []
    if not scenes:
        t = 0.0
        for st in spec.get("stages", []):
            dur = 2.5
            scenes.append({
                "title": st["title"],
                "start_sec": t,
                "end_sec": t + dur,
                "narration_vi": f"Giai đoạn {st['step_index']}: {st['title']}. {st['purpose']}",
                "subtitle_vi": f"Giai đoạn {st['step_index']}: {st['title']} — {st['purpose']}",
            })
            t += dur

    def _fmt_srt(sec: float) -> str:
        ms = int(round((sec - int(sec)) * 1000))
        s = int(sec) % 60
        m = (int(sec) // 60) % 60
        h = int(sec) // 3600
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    def _fmt_vtt(sec: float) -> str:
        return _fmt_srt(sec).replace(",", ".")

    srt_lines, vtt_lines, narr_lines = [], ["WEBVTT", ""], []
    for i, sc in enumerate(scenes, 1):
        st = float(sc["start_sec"])
        en = float(sc["end_sec"])
        sub = sc["subtitle_vi"].strip()
        nar = sc["narration_vi"].strip()
        srt_lines.extend([str(i), f"{_fmt_srt(st)} --> {_fmt_srt(en)}", sub, ""])
        vtt_lines.extend([f"{_fmt_vtt(st)} --> {_fmt_vtt(en)}", sub, ""])
        narr_lines.append(f"[{st:.1f}s - {en:.1f}s] {nar}")

    srt_text = "\n".join(srt_lines)
    vtt_text = "\n".join(vtt_lines)
    narr_text = "\n".join(narr_lines)

    (out_dir / "captions.srt").write_text(srt_text, encoding="utf-8")
    (out_dir / "captions.vtt").write_text(vtt_text, encoding="utf-8")
    (out_dir / "narration.txt").write_text(narr_text, encoding="utf-8")

    vtt_web_path = video_dir / f"{safe_scene_id}.vtt"
    vtt_web_path.write_text(vtt_text, encoding="utf-8")
    return {
        "captions_vtt_url": f"/storage/videos/{safe_scene_id}.vtt",
        "captions_srt": str((out_dir / "captions.srt").relative_to(ROOT_DIR)),
        "narration_txt": str((out_dir / "narration.txt").relative_to(ROOT_DIR)),
    }


def run_build_job(job_manifest_path: Path) -> None:
    job = json.loads(job_manifest_path.read_text(encoding="utf-8"))
    spec = json.loads(Path(job["scene_spec_path"]).read_text(encoding="utf-8"))
    storyboard = json.loads(Path(job["storyboard_path"]).read_text(encoding="utf-8")) if job.get("storyboard_path") else None

    profiles = json.loads(PROFILES_PATH.read_text(encoding="utf-8"))
    profile_cfg = profiles.get(job.get("profile", "draft"), profiles["draft"])

    out_dir = Path(job["output_dir"])
    video_dir = Path(job["video_dir"])
    frames_dir = Path(job["frames_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    video_dir.mkdir(parents=True, exist_ok=True)
    frames_dir.mkdir(parents=True, exist_ok=True)

    safe_scene_id = job["scene_id"]
    print(f"Building Blender scene: {safe_scene_id} ({spec['name']})")
    _clear_scene()
    _setup_lighting(spec)
    _setup_cameras(spec)
    _build_objects_and_animate(spec)

    scene = bpy.context.scene
    total_frames = max([int(s["frame_end"]) for s in spec.get("stages", [])] or [36])
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.frame_step = int(profile_cfg.get("frame_step", 1))

    # Configure render engine & EEVEE Next shadows/AO for Blender 4.5+ LTS
    engine = profile_cfg.get("engine", "BLENDER_EEVEE_NEXT")
    available_engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    if engine not in available_engines:
        engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in available_engines else "CYCLES"
    scene.render.engine = engine

    if engine == "CYCLES":
        scene.cycles.samples = int(profile_cfg.get("samples", 32))
        scene.cycles.use_denoising = True
    elif hasattr(scene, "eevee"):
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = int(profile_cfg.get("samples", 20))
        if hasattr(scene.eevee, "use_shadows"):
            scene.eevee.use_shadows = True
        if hasattr(scene.eevee, "use_gtao"):
            scene.eevee.use_gtao = True
        if hasattr(scene.eevee, "gtao_distance"):
            scene.eevee.gtao_distance = 1.2

    scene.render.resolution_x = int(profile_cfg["width"])
    scene.render.resolution_y = int(profile_cfg["height"])
    scene.render.resolution_percentage = 100
    scene.render.fps = int(profile_cfg["fps"])
    scene.render.image_settings.file_format = "PNG"

    hero_frame = max(1, min(total_frames, int(round(total_frames * 0.72))))
    scene.frame_set(hero_frame)

    # 1. Save immutable .blend source file with full procedural PBR node graphs intact
    blend_path = out_dir / "scene.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    # 2. Export optimized WebGL GLB binary with clean Principled BSDF baseColorFactor fallback
    glb_path = out_dir / "model.glb"
    saved_links = detach_procedural_links_for_gltf()
    try:
        bpy.ops.export_scene.gltf(
            filepath=str(glb_path),
            export_format="GLB",
            export_yup=True,
            export_apply=True,
            export_animations=True,
            export_draco_mesh_compression_enable=True,
        )
    finally:
        restore_procedural_links_after_gltf(saved_links)
    print("STATUS:PREVIEW_READY")

    # 3. Render PNG sequence with full procedural PBR shaders
    print("STATUS:RENDERING")
    resume = bool(job.get("resume", False))
    rendered_frames: list[Path] = []
    frame_list = list(range(scene.frame_start, scene.frame_end + 1, scene.frame_step))
    total_to_render = len(frame_list)

    if not resume:
        for stale in frames_dir.glob("frame_*.png"):
            stale.unlink(missing_ok=True)

    for idx_f, fnum in enumerate(frame_list, 1):
        frame_file = frames_dir / f"frame_{idx_f:04d}.png"
        if resume and frame_file.exists() and frame_file.stat().st_size > 1000:
            rendered_frames.append(frame_file)
            print(f"RENDER_FRAME:{idx_f}/{total_to_render} (resumed)")
            continue
        scene.frame_set(fnum)
        scene.render.filepath = str(frame_file)
        bpy.ops.render.render(write_still=True)
        rendered_frames.append(frame_file)
        print(f"RENDER_FRAME:{idx_f}/{total_to_render}")
        sys.stdout.flush()

    # Copy rich hero frame (~72%) to preview.png and mid-early active frame (~35%) to thumbnail.png
    if rendered_frames:
        prev_idx = min(len(rendered_frames) - 1, int(len(rendered_frames) * 0.70))
        thumb_idx = min(len(rendered_frames) - 1, int(len(rendered_frames) * 0.35))
        shutil.copy2(rendered_frames[prev_idx], out_dir / "preview.png")
        shutil.copy2(rendered_frames[thumb_idx], out_dir / "thumbnail.png")

    # 4. Write subtitles + narration
    sub_info = _write_subtitles_and_narration(storyboard, spec, out_dir, video_dir, safe_scene_id)

    # 5. Encode MP4 + WebP preview/thumb via FFmpeg
    print("STATUS:ENCODING")
    mp4_path = out_dir / "animation.mp4"
    mp4_web_path = video_dir / f"{safe_scene_id}.mp4"
    preview_webp = out_dir / "preview.webp"
    thumb_webp = out_dir / "thumbnail.webp"

    ffmpeg_exe = shutil.which("ffmpeg")
    if ffmpeg_exe and rendered_frames:
        subprocess.run(
            [ffmpeg_exe, "-y", "-i", str(out_dir / "preview.png"), "-q:v", "85", str(preview_webp)],
            check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        subprocess.run(
            [ffmpeg_exe, "-y", "-i", str(out_dir / "thumbnail.png"), "-vf", "scale=640:-1", "-q:v", "82", str(thumb_webp)],
            check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        src_fps = max(12, profile_cfg["fps"] // max(1, scene.frame_step))
        dur_est = len(rendered_frames) / max(1.0, float(src_fps))
        slow_mult = round(max(1.0, min(4.0, 6.5 / max(0.5, dur_est))), 2)
        vf_chain = (
            f"setpts={slow_mult}*PTS,minterpolate=fps=24:mi_mode=blend,tpad=stop_mode=clone:stop_duration=0.8"
            if slow_mult > 1.05
            else "fps=24"
        )
        enc = subprocess.run(
            [
                ffmpeg_exe,
                "-y",
                "-framerate",
                str(src_fps),
                "-i",
                str(frames_dir / "frame_%04d.png"),
                "-vf",
                vf_chain,
                "-r",
                "24",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-crf",
                str(profile_cfg.get("ffmpeg_crf", 22)),
                str(mp4_path),
            ],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if mp4_path.exists():
            shutil.copy2(mp4_path, mp4_web_path)
        else:
            print(f"FFmpeg warning: {enc.stderr.decode('utf-8', errors='replace')}", file=sys.stderr)

    print("STATUS:VALIDATING")
    manifest = {
        "scene_id": safe_scene_id,
        "profile": job.get("profile", "draft"),
        "rendered_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "frame_count": len(rendered_frames),
        "blend_path": str(blend_path.relative_to(ROOT_DIR)),
        "glb_url": f"/storage/models/{safe_scene_id}/model.glb" if glb_path.exists() else None,
        "video_url": f"/storage/videos/{safe_scene_id}.mp4" if mp4_web_path.exists() else None,
        "preview_url": f"/storage/models/{safe_scene_id}/preview.webp" if preview_webp.exists() else f"/storage/models/{safe_scene_id}/preview.png",
        "thumbnail_url": f"/storage/models/{safe_scene_id}/thumbnail.webp" if thumb_webp.exists() else f"/storage/models/{safe_scene_id}/thumbnail.png",
        **sub_info,
    }
    (out_dir / "asset_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    tech_review = {
        "scene_id": safe_scene_id,
        "simulation_level": spec.get("simulation_level", 1),
        "simplification_note": spec.get("simplification_note", "Mô hình nguyên lý 3D trực quan phục vụ giảng dạy; không thay thế hồ sơ thiết kế chi tiết."),
        "source_info": spec.get("source_info"),
        "review_status": "pending_review",
    }
    (out_dir / "technical_review.json").write_text(json.dumps(tech_review, ensure_ascii=False, indent=2), encoding="utf-8")
    print("BUILD_SCENE_COMPLETE")


def main() -> None:
    if "--" in sys.argv:
        argv = sys.argv[sys.argv.index("--") + 1 :]
    else:
        argv = sys.argv[1:]
    parser = argparse.ArgumentParser()
    parser.add_argument("--job", required=True, help="Path to job_manifest.json")
    args = parser.parse_args(argv)
    run_build_job(Path(args.job))


if __name__ == "__main__":
    main()
