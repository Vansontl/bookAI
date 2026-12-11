"""Parametric Geotechnical & Construction 3D Asset Generators for Blender 4.5+ LTS (`bpy`).

Implements rich procedural PBR materials, undulating geological cross-sections with crisp front
cutaways, bevelled structural elements, and articulated construction machinery for all 9 TLU
SmartBook textbook scenes:
- generate_soil_layers()
- generate_rebar_cage()
- generate_bored_pile()
- build_drilling_rig(), build_crawler_crane(), build_concrete_mixer_truck(), build_slurry_plant()
- build_pile_driver_rig(), build_static_pile_press()
- generate_vertical_drain_grid(), build_pvd_rig()
- generate_grout_curtain(), build_dsm_rig(), build_jet_grout_rig(), build_grout_station()
- build_dynamic_compaction_rig(), build_vibratory_roller(), build_sand_bamboo_piles()
- build_gravity_dam(), build_sleeve_pipe_detail(), build_3d_arrows()
- generate_sheet_pile_wall(), generate_excavation(), generate_ground_anchor(), build_urban_building(), build_excavator()
- generate_foundation(), build_three_phase_column()
- build_bim4d_iot_site()
- generate_construction_site()
"""
from __future__ import annotations

import math
from typing import Any

import bmesh
import bpy


class ParameterValidationError(ValueError):
    """Raised when generator parameters violate engineering domain bounds."""


def _validate_range(val: float, name: str, lo: float, hi: float, unit: str = "m") -> float:
    fval = float(val)
    if not (lo <= fval <= hi):
        raise ParameterValidationError(f"Tham số '{name}'={fval}{unit} ngoài giới hạn [{lo}, {hi}]{unit}.")
    return fval


def get_or_create_collection(name: str, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def _clamp01(v: float) -> float:
    return max(0.0, min(1.0, float(v)))


def _scale_rgb(rgba: tuple[float, float, float, float], factor: float) -> tuple[float, float, float, float]:
    return (
        _clamp01(rgba[0] * factor),
        _clamp01(rgba[1] * factor),
        _clamp01(rgba[2] * factor),
        rgba[3],
    )


def _infer_style(name: str, metallic: float, transmission: float, roughness: float) -> str:
    n = name.lower()
    if transmission > 0.25 or "water" in n or "reservoir" in n:
        return "water"
    if "slurry" in n or "bentonite" in n:
        return "slurry"
    if "glass" in n:
        return "glass"
    if "mud" in n or "bun" in n or "soft" in n or "layer_2" in n:
        return "soil_mud"
    if "sand" in n or "cat" in n or "blanket" in n or "cushion" in n or "layer_3" in n:
        return "soil_sand"
    if "rock" in n or "bearing" in n or "da" in n or "layer_4" in n:
        return "soil_rock"
    if "grass" in n or "turf" in n:
        return "grass"
    if "asphalt" in n or "road" in n or "track" in n or "rubber" in n or "tire" in n:
        return "asphalt"
    if "soil" in n or "layer" in n or "surcharge" in n or "embankment" in n or "platform" in n:
        return "soil_clay"
    if "conc" in n or "footing" in n or "dam" in n or "grout" in n or "dsm" in n or "pile_body" in n or "building" in n:
        return "concrete"
    if "sheetpile" in n or "rebar" in n or "kelly" in n or "tremie" in n or "steel" in n and metallic > 0.65:
        return "raw_steel"
    if metallic > 0.2:
        return "painted_metal"
    if roughness > 0.82:
        return "soil_clay"
    return "concrete"


# Registry of procedural links so build_scene.py can temporarily detach Base Color/Roughness
# links during glTF export (preventing io_scene_gltf2 from dropping baseColorFactor) and
# restore them immediately before EEVEE Next rendering.
_PROCEDURAL_BSDF_LINKS: list[tuple[bpy.types.NodeTree, bpy.types.NodeSocket, bpy.types.NodeSocket]] = []


def detach_procedural_links_for_gltf() -> list[tuple[bpy.types.NodeTree, bpy.types.NodeSocket, bpy.types.NodeSocket]]:
    """Temporarily unlink procedural color/roughness inputs on Principled BSDF for clean GLB baseColorFactor export."""
    saved: list[tuple[bpy.types.NodeTree, bpy.types.NodeSocket, bpy.types.NodeSocket]] = []
    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree:
            continue
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        if not bsdf:
            continue
        for sock_name in ("Base Color", "Roughness", "Metallic", "Normal"):
            inp = bsdf.inputs.get(sock_name)
            if inp and inp.is_linked:
                for lnk in list(inp.links):
                    saved.append((nt, lnk.from_socket, lnk.to_socket))
                    nt.links.remove(lnk)
    return saved


def restore_procedural_links_after_gltf(
    saved: list[tuple[bpy.types.NodeTree, bpy.types.NodeSocket, bpy.types.NodeSocket]],
) -> None:
    """Re-attach procedural PBR node links before rendering frames."""
    for nt, from_sock, to_sock in saved:
        try:
            nt.links.new(from_sock, to_sock)
        except Exception:
            pass


def make_material(
    name: str,
    base_color: tuple[float, float, float, float],
    roughness: float = 0.65,
    metallic: float = 0.0,
    transmission: float = 0.0,
    emission: tuple[float, float, float, float] | None = None,
    style: str = "auto",
    emission_strength: float = 0.8,
) -> bpy.types.Material:
    """Build a rich Blender 4.5 procedural PBR material while keeping exact glTF fallback properties."""
    if len(base_color) == 3:
        base_color = (base_color[0], base_color[1], base_color[2], 1.0)
    if name in bpy.data.materials:
        return bpy.data.materials[name]

    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.diffuse_color = base_color

    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    if not bsdf:
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")

    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if emission and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if base_color[3] < 0.99 or transmission > 0.25:
        bsdf.inputs["Alpha"].default_value = base_color[3]
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = "BLENDED"
        if hasattr(mat, "show_transparent_back"):
            mat.show_transparent_back = False
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"

    resolved = _infer_style(name, metallic, transmission, roughness) if style == "auto" else style
    if resolved == "plain" or emission is not None:
        return mat

    # Build procedural coordinate & mapping chain
    tex_coord = nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-950, 0)
    mapping = nodes.new("ShaderNodeMapping")
    mapping.location = (-760, 0)
    links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])

    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-540, 140)
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])

    voronoi = nodes.new("ShaderNodeTexVoronoi")
    voronoi.location = (-540, -140)
    links.new(mapping.outputs["Vector"], voronoi.inputs["Vector"])

    ramp_col = nodes.new("ShaderNodeValToRGB")
    ramp_col.location = (-280, 200)

    ramp_rough = nodes.new("ShaderNodeValToRGB")
    ramp_rough.location = (-280, -20)

    bump = nodes.new("ShaderNodeBump")
    bump.location = (-240, -240)
    bump.inputs["Distance"].default_value = 0.035

    dark_col = _scale_rgb(base_color, 0.72)
    mid_col = base_color
    light_col = _scale_rgb(base_color, 1.24)

    if resolved == "soil_clay":
        noise.inputs["Scale"].default_value = 2.6
        noise.inputs["Detail"].default_value = 10.0
        noise.inputs["Roughness"].default_value = 0.68
        voronoi.inputs["Scale"].default_value = 11.0
        dark_col = _scale_rgb(base_color, 0.68)
        light_col = _scale_rgb(base_color, 1.26)
        bump.inputs["Strength"].default_value = 0.34
        r_lo, r_hi = max(0.55, roughness - 0.14), min(0.98, roughness + 0.08)
        links.new(noise.outputs["Fac"], ramp_col.inputs["Fac"])
        links.new(noise.outputs["Fac"], ramp_rough.inputs["Fac"])
        links.new(noise.outputs["Fac"], bump.inputs["Height"])

    elif resolved == "soil_mud":
        noise.inputs["Scale"].default_value = 2.2
        noise.inputs["Detail"].default_value = 8.0
        noise.inputs["Distortion"].default_value = 0.45
        dark_col = _scale_rgb(base_color, 0.62)
        light_col = _scale_rgb(base_color, 1.18)
        bump.inputs["Strength"].default_value = 0.24
        # Wet mud patches with low roughness specular sheen
        r_lo, r_hi = 0.22, 0.80
        links.new(noise.outputs["Fac"], ramp_col.inputs["Fac"])
        links.new(noise.outputs["Fac"], ramp_rough.inputs["Fac"])
        links.new(noise.outputs["Fac"], bump.inputs["Height"])

    elif resolved == "soil_sand":
        noise.inputs["Scale"].default_value = 7.5
        noise.inputs["Detail"].default_value = 12.0
        voronoi.inputs["Scale"].default_value = 26.0
        dark_col = _scale_rgb(base_color, 0.74)
        light_col = _scale_rgb(base_color, 1.28)
        bump.inputs["Strength"].default_value = 0.44
        r_lo, r_hi = 0.68, 0.95
        mix_fac = nodes.new("ShaderNodeMix")
        mix_fac.data_type = "FLOAT"
        mix_fac.inputs[0].default_value = 0.45
        links.new(noise.outputs["Fac"], mix_fac.inputs[2])
        links.new(voronoi.outputs["Distance"], mix_fac.inputs[3])
        links.new(mix_fac.outputs[0], ramp_col.inputs["Fac"])
        links.new(mix_fac.outputs[0], ramp_rough.inputs["Fac"])
        links.new(mix_fac.outputs[0], bump.inputs["Height"])

    elif resolved == "soil_rock":
        if hasattr(voronoi, "feature"):
            try:
                voronoi.feature = "DISTANCE_TO_EDGE"
            except Exception:
                pass
        voronoi.inputs["Scale"].default_value = 2.4
        noise.inputs["Scale"].default_value = 4.5
        noise.inputs["Detail"].default_value = 12.0
        noise.inputs["Distortion"].default_value = 0.65
        dark_col = _scale_rgb(base_color, 0.50)
        light_col = _scale_rgb(base_color, 1.28)
        bump.inputs["Strength"].default_value = 0.56
        r_lo, r_hi = 0.48, 0.88
        mix_fac = nodes.new("ShaderNodeMix")
        mix_fac.data_type = "FLOAT"
        mix_fac.inputs[0].default_value = 0.55
        links.new(voronoi.outputs["Distance"], mix_fac.inputs[2])
        links.new(noise.outputs["Fac"], mix_fac.inputs[3])
        links.new(mix_fac.outputs[0], ramp_col.inputs["Fac"])
        links.new(noise.outputs["Fac"], ramp_rough.inputs["Fac"])
        links.new(mix_fac.outputs[0], bump.inputs["Height"])

    elif resolved == "grass":
        noise.inputs["Scale"].default_value = 5.5
        noise.inputs["Detail"].default_value = 11.0
        dark_col = _scale_rgb(base_color, 0.68)
        light_col = (
            _clamp01(base_color[0] * 1.35 + 0.03),
            _clamp01(base_color[1] * 1.25),
            _clamp01(base_color[2] * 0.95),
            1.0,
        )
        bump.inputs["Strength"].default_value = 0.30
        r_lo, r_hi = 0.65, 0.92
        links.new(noise.outputs["Fac"], ramp_col.inputs["Fac"])
        links.new(noise.outputs["Fac"], ramp_rough.inputs["Fac"])
        links.new(noise.outputs["Fac"], bump.inputs["Height"])

    elif resolved == "concrete":
        noise.inputs["Scale"].default_value = 2.4
        noise.inputs["Detail"].default_value = 9.0
        noise.inputs["Roughness"].default_value = 0.62
        voronoi.inputs["Scale"].default_value = 18.0
        dark_col = _scale_rgb(base_color, 0.80)
        light_col = _scale_rgb(base_color, 1.15)
        bump.inputs["Strength"].default_value = 0.18
        r_lo, r_hi = max(0.45, roughness - 0.12), min(0.95, roughness + 0.12)
        mix_fac = nodes.new("ShaderNodeMix")
        mix_fac.data_type = "FLOAT"
        mix_fac.inputs[0].default_value = 0.25
        links.new(noise.outputs["Fac"], mix_fac.inputs[2])
        links.new(voronoi.outputs["Distance"], mix_fac.inputs[3])
        links.new(mix_fac.outputs[0], ramp_col.inputs["Fac"])
        links.new(noise.outputs["Fac"], ramp_rough.inputs["Fac"])
        links.new(mix_fac.outputs[0], bump.inputs["Height"])

    elif resolved == "asphalt":
        voronoi.inputs["Scale"].default_value = 38.0
        noise.inputs["Scale"].default_value = 4.0
        noise.inputs["Detail"].default_value = 8.0
        dark_col = _scale_rgb(base_color, 0.75)
        light_col = _scale_rgb(base_color, 1.32)
        bump.inputs["Strength"].default_value = 0.24
        r_lo, r_hi = 0.68, 0.92
        links.new(voronoi.outputs["Distance"], ramp_col.inputs["Fac"])
        links.new(noise.outputs["Fac"], ramp_rough.inputs["Fac"])
        links.new(voronoi.outputs["Distance"], bump.inputs["Height"])

    elif resolved == "raw_steel":
        mapping.inputs["Scale"].default_value = (3.5, 3.5, 16.0)
        noise.inputs["Scale"].default_value = 4.2
        noise.inputs["Detail"].default_value = 7.0
        dark_col = _scale_rgb(base_color, 0.78)
        light_col = _scale_rgb(base_color, 1.22)
        bump.inputs["Strength"].default_value = 0.14
        r_lo, r_hi = max(0.18, roughness - 0.12), min(0.60, roughness + 0.14)
        links.new(noise.outputs["Fac"], ramp_col.inputs["Fac"])
        links.new(noise.outputs["Fac"], ramp_rough.inputs["Fac"])
        links.new(noise.outputs["Fac"], bump.inputs["Height"])

    elif resolved == "painted_metal":
        noise.inputs["Scale"].default_value = 3.2
        noise.inputs["Detail"].default_value = 6.0
        dark_col = _scale_rgb(base_color, 0.86)
        light_col = _scale_rgb(base_color, 1.12)
        bump.inputs["Strength"].default_value = 0.06
        r_lo, r_hi = max(0.16, roughness - 0.12), min(0.58, roughness + 0.16)
        links.new(noise.outputs["Fac"], ramp_col.inputs["Fac"])
        links.new(noise.outputs["Fac"], ramp_rough.inputs["Fac"])
        links.new(noise.outputs["Fac"], bump.inputs["Height"])

    elif resolved in ("water", "slurry"):
        mapping.inputs["Scale"].default_value = (1.6, 2.2, 1.0)
        noise.inputs["Scale"].default_value = 3.4
        noise.inputs["Detail"].default_value = 4.5
        noise.inputs["Roughness"].default_value = 0.45
        bump.inputs["Strength"].default_value = 0.16 if resolved == "water" else 0.10
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return mat

    elif resolved == "glass":
        return mat

    else:
        noise.inputs["Scale"].default_value = 3.0
        bump.inputs["Strength"].default_value = 0.12
        r_lo, r_hi = max(0.2, roughness - 0.1), min(0.95, roughness + 0.1)
        links.new(noise.outputs["Fac"], ramp_col.inputs["Fac"])
        links.new(noise.outputs["Fac"], ramp_rough.inputs["Fac"])
        links.new(noise.outputs["Fac"], bump.inputs["Height"])

    # Configure ColorRamp stops (dark -> mid -> light)
    elems = ramp_col.color_ramp.elements
    elems[0].position = 0.22
    elems[0].color = dark_col
    elems[1].position = 0.78
    elems[1].color = light_col
    mid_elem = elems.new(0.50)
    mid_elem.color = mid_col

    r_elems = ramp_rough.color_ramp.elements
    r_elems[0].position = 0.25
    r_elems[0].color = (r_lo, r_lo, r_lo, 1.0)
    r_elems[1].position = 0.80
    r_elems[1].color = (r_hi, r_hi, r_hi, 1.0)

    links.new(ramp_col.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(ramp_rough.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _link_obj(
    obj: bpy.types.Object,
    col: bpy.types.Collection,
    mat: bpy.types.Material | None = None,
    bevel_width: float = 0.0,
) -> bpy.types.Object:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    if mat and obj.data and hasattr(obj.data, "materials"):
        if len(obj.data.materials) == 0:
            obj.data.materials.append(mat)
        else:
            obj.data.materials[0] = mat
    if bevel_width > 0.001 and obj.type == "MESH":
        bev = obj.modifiers.new(name="EdgeBevel", type="BEVEL")
        bev.width = bevel_width
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(32.0)
    return obj


def _attach(child: bpy.types.Object, parent: bpy.types.Object) -> bpy.types.Object:
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    return child


def _add_box(
    name: str,
    location: tuple[float, float, float],
    scale_xyz: tuple[float, float, float],
    col: bpy.types.Collection,
    mat: bpy.types.Material | None,
    rotation_rad: tuple[float, float, float] = (0.0, 0.0, 0.0),
    bevel: float = 0.022,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location, rotation=rotation_rad)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale_xyz
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _link_obj(obj, col, mat, bevel_width=bevel)


def _add_cylinder(
    name: str,
    radius: float,
    depth: float,
    location: tuple[float, float, float],
    col: bpy.types.Collection,
    mat: bpy.types.Material | None,
    vertices: int = 28,
    rotation_rad: tuple[float, float, float] = (0.0, 0.0, 0.0),
    bevel: float = 0.0,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=depth,
        location=location,
        rotation=rotation_rad,
    )
    obj = bpy.context.active_object
    obj.name = name
    return _link_obj(obj, col, mat, bevel_width=bevel)


def _add_cone(
    name: str,
    radius1: float,
    radius2: float,
    depth: float,
    location: tuple[float, float, float],
    col: bpy.types.Collection,
    mat: bpy.types.Material | None,
    vertices: int = 24,
    rotation_rad: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cone_add(
        vertices=vertices,
        radius1=radius1,
        radius2=radius2,
        depth=depth,
        location=location,
        rotation=rotation_rad,
    )
    obj = bpy.context.active_object
    obj.name = name
    return _link_obj(obj, col, mat)


def _add_strut_between(
    name: str,
    p1: tuple[float, float, float],
    p2: tuple[float, float, float],
    radius: float,
    col: bpy.types.Collection,
    mat: bpy.types.Material | None,
    vertices: int = 10,
) -> bpy.types.Object:
    """Create a cylindrical bar/tube/cable connecting 3D points p1 and p2."""
    dx, dy, dz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
    dist = math.sqrt(dx * dx + dy * dy + dz * dz)
    if dist < 1e-4:
        dist = 0.05
    mid = ((p1[0] + p2[0]) * 0.5, (p1[1] + p2[1]) * 0.5, (p1[2] + p2[2]) * 0.5)
    phi = math.atan2(dy, dx)
    theta = math.acos(max(-1.0, min(1.0, dz / dist)))
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=dist,
        location=mid,
        rotation=(0.0, theta, phi),
    )
    obj = bpy.context.active_object
    obj.name = name
    return _link_obj(obj, col, mat)


def _add_trapezoid_prism(
    name: str,
    bottom_w: float,
    top_w: float,
    depth_y: float,
    height_z: float,
    location: tuple[float, float, float],
    col: bpy.types.Collection,
    mat: bpy.types.Material | None,
    bevel: float = 0.03,
) -> bpy.types.Object:
    """Build a symmetric trapezoidal embankment/footing prism centered in X & Y with base at location.z."""
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    hb = bottom_w * 0.5
    ht = top_w * 0.5
    hy = depth_y * 0.5
    v0 = bm.verts.new((-hb, -hy, 0.0))
    v1 = bm.verts.new((hb, -hy, 0.0))
    v2 = bm.verts.new((hb, hy, 0.0))
    v3 = bm.verts.new((-hb, hy, 0.0))
    v4 = bm.verts.new((-ht, -hy, height_z))
    v5 = bm.verts.new((ht, -hy, height_z))
    v6 = bm.verts.new((ht, hy, height_z))
    v7 = bm.verts.new((-ht, hy, height_z))
    bm.faces.new((v3, v2, v1, v0))
    bm.faces.new((v4, v5, v6, v7))
    bm.faces.new((v0, v1, v5, v4))
    bm.faces.new((v1, v2, v6, v5))
    bm.faces.new((v2, v3, v7, v6))
    bm.faces.new((v3, v0, v4, v7))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    return _link_obj(obj, col, mat, bevel_width=bevel)


def _add_h_beam(
    name: str,
    length: float,
    width: float,
    height: float,
    location: tuple[float, float, float],
    axis: str,
    col: bpy.types.Collection,
    mat: bpy.types.Material | None,
) -> bpy.types.Object:
    """Create a realistic flanged H-beam along 'X', 'Y', or 'Z'."""
    mesh = bpy.data.meshes.new(f"{name}_HMesh")
    bm = bmesh.new()
    hw = width * 0.5
    hh = height * 0.5
    tf = max(0.03, height * 0.16)
    tw = max(0.025, width * 0.14)
    # 12-point H cross-section in local (u, v)
    prof = [
        (-hw, -hh),
        (hw, -hh),
        (hw, -hh + tf),
        (tw * 0.5, -hh + tf),
        (tw * 0.5, hh - tf),
        (hw, hh - tf),
        (hw, hh),
        (-hw, hh),
        (-hw, hh - tf),
        (-tw * 0.5, hh - tf),
        (-tw * 0.5, -hh + tf),
        (-hw, -hh + tf),
    ]
    hl = length * 0.5

    def to_xyz(u: float, v: float, w: float) -> tuple[float, float, float]:
        if axis == "X":
            return (w, u, v)
        if axis == "Y":
            return (u, w, v)
        return (u, v, w)

    front_vs = [bm.verts.new(to_xyz(u, v, -hl)) for u, v in prof]
    back_vs = [bm.verts.new(to_xyz(u, v, hl)) for u, v in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front_vs[i], front_vs[j], back_vs[j], back_vs[i]))
    # Cap ends with clean quads (bottom flange, web, top flange)
    for vs, rev in ((front_vs, True), (back_vs, False)):
        quads = [(0, 1, 2, 11), (10, 3, 4, 9), (8, 5, 6, 7)]
        for a, b, c, d in quads:
            pts = (vs[d], vs[c], vs[b], vs[a]) if rev else (vs[a], vs[b], vs[c], vs[d])
            bm.faces.new(pts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    return _link_obj(obj, col, mat, bevel_width=0.008)


def _build_crawler_tracks(
    prefix: str,
    root: bpy.types.Object,
    origin: tuple[float, float, float],
    track_len: float,
    gauge_y: float,
    track_w: float,
    track_h: float,
    col: bpy.types.Collection,
) -> list[bpy.types.Object]:
    """Build detailed left/right crawler track assemblies with bottom/carrier rollers, grouser shoes, sprockets & slewing carbody."""
    track_mat = make_material("Mat_Crawler_SteelTrack", (0.045, 0.048, 0.052, 1.0), roughness=0.72, metallic=0.45, style="asphalt")
    frame_mat = make_material("Mat_Undercarriage_Dark", (0.08, 0.09, 0.11, 1.0), roughness=0.45, metallic=0.75, style="painted_metal")
    roller_mat = make_material("Mat_TrackRollerSteel", (0.22, 0.25, 0.29, 1.0), roughness=0.35, metallic=0.82, style="raw_steel")
    ox, oy, oz = origin
    parts: list[bpy.types.Object] = []
    r_end = track_h * 0.48
    body_len = max(0.8, track_len - track_h)

    for side_lbl, sy in (("L", -gauge_y * 0.5), ("R", gauge_y * 0.5)):
        cy = oy + sy
        cz = oz + track_h * 0.5
        # Track side-frame beam + inner stepped chassis housing
        parts.append(_attach(_add_box(f"{prefix}_TrackBelt_{side_lbl}", (ox, cy, cz), (body_len, track_w, track_h * 0.88), col, track_mat, bevel=0.025), root))
        parts.append(_attach(_add_box(f"{prefix}_TrackFrame_{side_lbl}", (ox, cy, cz + track_h * 0.04), (body_len * 0.90, track_w * 0.78, track_h * 0.52), col, frame_mat, bevel=0.02), root))
        # Individual top & bottom grouser track shoes (crisp mechanical silhouette)
        n_shoes = max(7, int(body_len / 0.34))
        for si in range(n_shoes):
            sx_pad = ox - body_len * 0.46 + (si / max(1, n_shoes - 1)) * body_len * 0.92
            parts.append(_attach(_add_box(f"{prefix}_ShoeTop_{side_lbl}_{si}", (sx_pad, cy, oz + track_h * 0.96), (0.19, track_w * 1.04, 0.05), col, track_mat, bevel=0.008), root))
            parts.append(_attach(_add_box(f"{prefix}_ShoeBot_{side_lbl}_{si}", (sx_pad, cy, oz + 0.025), (0.19, track_w * 1.04, 0.045), col, track_mat, bevel=0.008), root))
        # 5 bottom track rollers + 2 upper carrier rollers
        for ri in range(5):
            rx = ox - body_len * 0.36 + ri * (body_len * 0.72 / 4.0)
            parts.append(_attach(_add_cylinder(f"{prefix}_BotRoller_{side_lbl}_{ri}", r_end * 0.34, track_w * 0.88, (rx, cy, oz + r_end * 0.36), col, roller_mat, 14, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), root))
        for ci, cx_off in enumerate((-body_len * 0.22, body_len * 0.22)):
            parts.append(_attach(_add_cylinder(f"{prefix}_TopRoller_{side_lbl}_{ci}", r_end * 0.25, track_w * 0.84, (ox + cx_off, cy, oz + track_h * 0.78), col, roller_mat, 12, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), root))
        # Front tension idler & rear toothed drive sprocket + planetary hub
        for end_lbl, sx in (("Front", body_len * 0.5), ("Rear", -body_len * 0.5)):
            sprocket = _add_cylinder(
                f"{prefix}_Sprocket_{side_lbl}_{end_lbl}",
                r_end,
                track_w * 0.96,
                (ox + sx, cy, cz),
                col,
                track_mat,
                vertices=24,
                rotation_rad=(math.pi * 0.5, 0.0, 0.0),
            )
            parts.append(_attach(sprocket, root))
            hub = _add_cylinder(
                f"{prefix}_Hub_{side_lbl}_{end_lbl}",
                r_end * 0.54,
                track_w * 1.08,
                (ox + sx, cy, cz),
                col,
                frame_mat if end_lbl == "Front" else roller_mat,
                vertices=16,
                rotation_rad=(math.pi * 0.5, 0.0, 0.0),
            )
            parts.append(_attach(hub, root))

    # Heavy H-carbody crossbeams + machined slewing bearing ring
    parts.append(_attach(_add_box(f"{prefix}_Carbody", (ox, oy, oz + track_h * 0.62), (body_len * 0.58, gauge_y - track_w * 0.25, track_h * 0.40), col, frame_mat, bevel=0.025), root))
    slew = _add_cylinder(f"{prefix}_SlewRing", min(0.88, gauge_y * 0.36), 0.24, (ox, oy, oz + track_h + 0.08), col, roller_mat, vertices=28)
    parts.append(_attach(slew, root))
    return parts


def _build_glazed_cabin(
    prefix: str,
    root: bpy.types.Object,
    center_xyz: tuple[float, float, float],
    size_xyz: tuple[float, float, float],
    body_mat: bpy.types.Material,
    dark_mat: bpy.types.Material,
    col: bpy.types.Collection,
) -> list[bpy.types.Object]:
    """Build crisp hollow FOPS/ROPS steel-framed cab with pillars, seat, console, roof visor & amber beacon (zero noisy transmission shaders)."""
    cx, cy, cz = center_xyz
    w, d, h = size_xyz
    pane_mat = make_material("Mat_CabTintPane", (0.05, 0.14, 0.22, 0.34), roughness=0.08, metallic=0.22, transmission=0.0, style="plain")
    seat_mat = make_material("Mat_CabSeatDark", (0.07, 0.075, 0.08, 1.0), roughness=0.72, style="asphalt")
    beacon_mat = make_material("Mat_AmberBeacon", (0.95, 0.55, 0.02, 1.0), roughness=0.2, emission=(0.95, 0.52, 0.02, 1.0), emission_strength=1.5, style="plain")

    objs: list[bpy.types.Object] = []
    # Lower metal door skirt + rear steel bulkhead + roof overhang visor
    objs.append(_attach(_add_box(f"{prefix}_CabSkirt", (cx, cy, cz - h * 0.34), (w, d, h * 0.32), col, body_mat, bevel=0.02), root))
    objs.append(_attach(_add_box(f"{prefix}_CabRearWall", (cx - w * 0.44, cy, cz + h * 0.04), (w * 0.12, d, h * 0.76), col, dark_mat, bevel=0.015), root))
    objs.append(_attach(_add_box(f"{prefix}_CabRoof", (cx + 0.04, cy, cz + h * 0.47), (w + 0.14, d + 0.08, 0.10), col, dark_mat, bevel=0.02), root))
    # 4 corner steel ROPS frame pillars
    for sx in (-w * 0.44, w * 0.44):
        for sy in (-d * 0.44, d * 0.44):
            objs.append(_attach(_add_box(f"{prefix}_CabPost_{int(sx*10)}_{int(sy*10)}", (cx + sx, cy + sy, cz + h * 0.08), (0.08, 0.08, h * 0.72), col, dark_mat, bevel=0.008), root))
    # Interior operator seat + control console
    objs.append(_attach(_add_box(f"{prefix}_SeatBase", (cx - w * 0.08, cy, cz - h * 0.10), (w * 0.32, d * 0.44, h * 0.14), col, seat_mat, bevel=0.015), root))
    objs.append(_attach(_add_box(f"{prefix}_SeatBack", (cx - w * 0.22, cy, cz + h * 0.08), (w * 0.10, d * 0.42, h * 0.34), col, seat_mat, bevel=0.015), root))
    objs.append(_attach(_add_box(f"{prefix}_ControlDesk", (cx + w * 0.28, cy, cz - h * 0.12), (w * 0.16, d * 0.46, h * 0.22), col, dark_mat, bevel=0.01), root))
    # Slim recessed front & side window panes (clean specular glass look without EEVEE transmission blur)
    objs.append(_attach(_add_box(f"{prefix}_GlassFront", (cx + w * 0.44, cy, cz + h * 0.09), (0.02, d * 0.84, h * 0.58), col, pane_mat, bevel=0.0), root))
    for sy in (-d * 0.45, d * 0.45):
        objs.append(_attach(_add_box(f"{prefix}_GlassSide_{int(sy*10)}", (cx + 0.04, cy + sy, cz + h * 0.09), (w * 0.72, 0.02, h * 0.56), col, pane_mat, bevel=0.0), root))
    # Roof amber safety strobe beacon
    objs.append(_attach(_add_cylinder(f"{prefix}_Beacon", 0.065, 0.13, (cx - w * 0.22, cy, cz + h * 0.56), col, beacon_mat, 14), root))
    return objs


def _add_hydraulic_cylinder(
    name: str,
    p_base: tuple[float, float, float],
    p_tip: tuple[float, float, float],
    r_barrel: float,
    barrel_mat: bpy.types.Material,
    chrome_mat: bpy.types.Material,
    root: bpy.types.Object,
    col: bpy.types.Collection,
    rod_ratio: float = 0.46,
) -> list[bpy.types.Object]:
    """Build multi-part hydraulic actuator: barrel cylinder + seal gland collar + chrome piston rod."""
    t_mid = max(0.25, min(0.82, 1.0 - rod_ratio))
    p_mid = (
        p_base[0] + (p_tip[0] - p_base[0]) * t_mid,
        p_base[1] + (p_tip[1] - p_base[1]) * t_mid,
        p_base[2] + (p_tip[2] - p_base[2]) * t_mid,
    )
    barrel = _attach(_add_strut_between(f"{name}_Barrel", p_base, p_mid, r_barrel, col, barrel_mat, 14), root)
    gland = _attach(_add_strut_between(f"{name}_Gland", (p_mid[0] - (p_tip[0] - p_base[0]) * 0.03, p_mid[1] - (p_tip[1] - p_base[1]) * 0.03, p_mid[2] - (p_tip[2] - p_base[2]) * 0.03), p_mid, r_barrel * 1.18, col, barrel_mat, 14), root)
    rod = _attach(_add_strut_between(f"{name}_ChromeRod", p_mid, p_tip, r_barrel * 0.56, col, chrome_mat, 14), root)
    return [barrel, gland, rod]


def _add_lugged_wheel(
    name: str,
    center_xyz: tuple[float, float, float],
    radius: float,
    width: float,
    col: bpy.types.Collection,
    tire_mat: bpy.types.Material,
    rim_mat: bpy.types.Material,
    hub_mat: bpy.types.Material,
    root: bpy.types.Object,
    n_lugs: int = 12,
) -> list[bpy.types.Object]:
    """Build heavy industrial lugged tractor tire with recessed steel wheel rim, planetary center hub & circumferential treads."""
    cx, cy, cz = center_xyz
    objs: list[bpy.types.Object] = []
    objs.append(_attach(_add_cylinder(f"{name}_Tire", radius, width, (cx, cy, cz), col, tire_mat, 32, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), root))
    objs.append(_attach(_add_cylinder(f"{name}_Rim", radius * 0.58, width * 1.03, (cx, cy, cz), col, rim_mat, 24, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), root))
    objs.append(_attach(_add_cylinder(f"{name}_HubCap", radius * 0.26, width * 1.10, (cx, cy, cz), col, hub_mat, 16, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), root))
    for i in range(n_lugs):
        ang = (i / n_lugs) * math.pi * 2.0
        lx = cx + radius * 0.99 * math.cos(ang)
        lz = cz + radius * 0.99 * math.sin(ang)
        lug = _add_box(f"{name}_Lug_{i}", (lx, cy, lz), (0.055, width * 0.84, 0.09), col, tire_mat, rotation_rad=(0.0, ang, 0.0), bevel=0.008)
        objs.append(_attach(lug, root))
    return objs


def _add_forged_hook_block(
    name: str,
    hook_xyz: tuple[float, float, float],
    cheek_mat: bpy.types.Material,
    steel_mat: bpy.types.Material,
    dark_mat: bpy.types.Material,
    root: bpy.types.Object,
    col: bpy.types.Collection,
) -> bpy.types.Object:
    """Build realistic multi-sheave crane hook block with side cheek plates, pulley, swivel & forged curved C-hook."""
    hx, hy, hz = hook_xyz
    block = bpy.data.objects.new(name, None)
    block.location = (hx, hy, hz)
    col.objects.link(block)
    _attach(block, root)
    for sy in (-0.11, 0.11):
        _attach(_add_box(f"{name}_Cheek_{int(sy*100)}", (hx, hy + sy, hz), (0.42, 0.05, 0.56), col, cheek_mat, bevel=0.015), block)
    _attach(_add_cylinder(f"{name}_SheaveWheel", 0.18, 0.14, (hx, hy, hz + 0.05), col, dark_mat, 18, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), block)
    _attach(_add_cylinder(f"{name}_SwivelNeck", 0.065, 0.24, (hx, hy, hz - 0.34), col, steel_mat, 14), block)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.14,
        minor_radius=0.042,
        major_segments=18,
        minor_segments=10,
        location=(hx + 0.04, hy, hz - 0.54),
        rotation=(math.pi * 0.5, 0.0, 0.0),
    )
    hook_arc = bpy.context.active_object
    hook_arc.name = f"{name}_ForgedHook"
    _link_obj(hook_arc, col, steel_mat)
    _attach(hook_arc, block)
    return block


def _build_lattice_mast(
    prefix: str,
    root: bpy.types.Object,
    base_xyz: tuple[float, float, float],
    top_xyz: tuple[float, float, float],
    half_w: float,
    half_d: float,
    n_bays: int,
    col: bpy.types.Collection,
    chord_mat: bpy.types.Material,
    brace_mat: bpy.types.Material,
    chord_r: float = 0.055,
    brace_r: float = 0.026,
) -> list[bpy.types.Object]:
    """Construct a true 3D 4-chord open lattice boom or leader mast with diagonal X/Z-lacing."""
    bx, by, bz = base_xyz
    tx, ty, tz = top_xyz
    corners = [(-half_w, -half_d), (half_w, -half_d), (half_w, half_d), (-half_w, half_d)]
    objs: list[bpy.types.Object] = []

    def pt_at(t: float, cx: float, cy: float) -> tuple[float, float, float]:
        # Gently taper top to 80% for crane booms if inclined, keep 100% if vertical mast
        taper = 1.0 if abs(tx - bx) < 0.25 and abs(ty - by) < 0.25 else (1.0 - 0.22 * t)
        return (
            bx + (tx - bx) * t + cx * taper,
            by + (ty - by) * t + cy * taper,
            bz + (tz - bz) * t,
        )

    for ci, (cx, cy) in enumerate(corners):
        p0 = pt_at(0.0, cx, cy)
        p1 = pt_at(1.0, cx, cy)
        objs.append(_attach(_add_strut_between(f"{prefix}_Chord_{ci}", p0, p1, chord_r, col, chord_mat, 10), root))

    bays = max(4, n_bays)
    for b in range(bays):
        t0 = b / bays
        t1 = (b + 1) / bays
        for ci in range(4):
            cj = (ci + 1) % 4
            c0x, c0y = corners[ci]
            c1x, c1y = corners[cj]
            pa = pt_at(t0, c0x, c0y)
            pb = pt_at(t0, c1x, c1y)
            pc = pt_at(t1, c1x, c1y)
            pd = pt_at(t1, c0x, c0y)
            objs.append(_attach(_add_strut_between(f"{prefix}_Rung_{b}_{ci}", pa, pb, brace_r, col, brace_mat, 8), root))
            diag_start, diag_end = (pa, pc) if b % 2 == 0 else (pb, pd)
            objs.append(_attach(_add_strut_between(f"{prefix}_Diag_{b}_{ci}", diag_start, diag_end, brace_r, col, brace_mat, 8), root))
    return objs


# ---------------------------------------------------------------------------
# 1. generate_soil_layers() — Undulating Strata + Crisp Y=0.02 Front Cutaway
# ---------------------------------------------------------------------------
def _soil_color_linear(soil_type: str, fallback: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    """Convert pale legacy colors into rich, physically grounded linear-RGB geological albedos."""
    st = soil_type.lower()
    if "clay" in st or "top" in st:
        return (0.28, 0.16, 0.085, 1.0)
    if "mud" in st or "soft" in st or "organic" in st:
        return (0.11, 0.10, 0.09, 1.0)
    if "sand" in st or "gravel" in st:
        return (0.44, 0.32, 0.15, 1.0)
    if "rock" in st or "bearing" in st:
        return (0.15, 0.17, 0.20, 1.0)
    # Gamma-decode sRGB-like input if high luminance
    if fallback[0] > 0.45:
        return (fallback[0] ** 2.1, fallback[1] ** 2.1, fallback[2] ** 2.1, fallback[3])
    return fallback


def _build_undulating_stratum_mesh(
    name: str,
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
    top_z: float,
    bot_z: float,
    top_amp: float,
    bot_amp: float,
    top_phase: float,
    bot_phase: float,
    nx: int = 28,
    ny: int = 14,
) -> bpy.types.Mesh:
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()

    def wave(x: float, y: float, z0: float, amp: float, ph: float) -> float:
        if amp <= 1e-4:
            return z0
        return z0 + amp * (0.65 * math.sin(0.36 * x + ph) + 0.35 * math.cos(0.42 * y + ph * 1.4))

    top_grid: list[list[bmesh.types.BMVert]] = []
    bot_grid: list[list[bmesh.types.BMVert]] = []
    for iy in range(ny + 1):
        y = y_min + (y_max - y_min) * (iy / ny)
        t_row = []
        b_row = []
        for ix in range(nx + 1):
            x = x_min + (x_max - x_min) * (ix / nx)
            zt = wave(x, y, top_z, top_amp, top_phase)
            zb = min(zt - 0.15, wave(x, y, bot_z, bot_amp, bot_phase))
            t_row.append(bm.verts.new((x, y, zt)))
            b_row.append(bm.verts.new((x, y, zb)))
        top_grid.append(t_row)
        bot_grid.append(b_row)

    # Top and bottom surfaces
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((top_grid[iy][ix], top_grid[iy][ix + 1], top_grid[iy + 1][ix + 1], top_grid[iy + 1][ix]))
            bm.faces.new((bot_grid[iy + 1][ix], bot_grid[iy + 1][ix + 1], bot_grid[iy][ix + 1], bot_grid[iy][ix]))

    # Front (iy=0) and Back (iy=ny) cutaway walls
    for ix in range(nx):
        bm.faces.new((bot_grid[0][ix], bot_grid[0][ix + 1], top_grid[0][ix + 1], top_grid[0][ix]))
        bm.faces.new((top_grid[ny][ix], top_grid[ny][ix + 1], bot_grid[ny][ix + 1], bot_grid[ny][ix]))

    # Left (ix=0) and Right (ix=nx) walls
    for iy in range(ny):
        bm.faces.new((bot_grid[iy + 1][0], bot_grid[iy][0], top_grid[iy][0], top_grid[iy + 1][0]))
        bm.faces.new((bot_grid[iy][nx], bot_grid[iy + 1][nx], top_grid[iy + 1][nx], top_grid[iy][nx]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def generate_soil_layers(
    width_m: float = 16.0,
    depth_m: float = 14.0,
    layers: list[dict[str, Any]] | None = None,
    cut_hole_radius_m: float = 0.0,
    cut_hole_depth_m: float = 0.0,
    cut_box: tuple[float, float, float, float, float] | None = None,
    water_table_z: float = -2.2,
    undulation_amp: float = 0.18,
    collection: bpy.types.Collection | None = None,
) -> list[bpy.types.Object]:
    """Generate stratified undulating geological layers with crisp Y>=0.02 cutaway & optional pit/borehole cuts."""
    width_m = _validate_range(width_m, "width_m", 2.0, 120.0)
    depth_m = _validate_range(depth_m, "depth_m", 2.0, 120.0)
    col = collection or get_or_create_collection("Geology_Layers")

    default_layers = [
        {"id": "layer_top", "name": "Đất đắp & sét dẻo mềm", "top_z": 0.0, "bottom_z": -2.4, "soil_type": "clay_soft", "color": [0.28, 0.16, 0.085, 1.0]},
        {"id": "layer_soft", "name": "Bùn sét hữu cơ yếu", "top_z": -2.4, "bottom_z": -6.8, "soil_type": "mud_soft", "color": [0.11, 0.10, 0.09, 1.0]},
        {"id": "layer_sand", "name": "Cát hạt trung bão hòa", "top_z": -6.8, "bottom_z": -9.8, "soil_type": "sand", "color": [0.44, 0.32, 0.15, 1.0]},
        {"id": "layer_bearing", "name": "Sét cứng / Đá gốc chịu lực", "top_z": -9.8, "bottom_z": -13.4, "soil_type": "bearing_rock", "color": [0.15, 0.17, 0.20, 1.0]},
    ]
    used_layers = layers or default_layers

    cut_tools: list[bpy.types.Object] = []
    if cut_hole_radius_m > 0.05 and cut_hole_depth_m > 0.2:
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=36,
            radius=cut_hole_radius_m,
            depth=cut_hole_depth_m + 1.2,
            location=(0.0, 0.0, -cut_hole_depth_m * 0.5 + 0.3),
        )
        ct = bpy.context.active_object
        ct.name = "_Borehole_CutTool"
        cut_tools.append(ct)

    if cut_box is not None:
        bx0, bx1, by0, by1, bz_bot = cut_box
        pit_h = abs(bz_bot) + 2.0
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=((bx0 + bx1) * 0.5, (by0 + by1) * 0.5, bz_bot + pit_h * 0.5),
        )
        pt = bpy.context.active_object
        pt.name = "_Pit_CutTool"
        pt.scale = (abs(bx1 - bx0), abs(by1 - by0), pit_h)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        cut_tools.append(pt)

    y_front = 0.02
    y_back = depth_m * 0.58
    x_half = width_m * 0.5
    objs: list[bpy.types.Object] = []

    style_map = {
        "clay": "soil_clay",
        "mud": "soil_mud",
        "soft": "soil_mud",
        "sand": "soil_sand",
        "rock": "soil_rock",
        "bearing": "soil_rock",
    }

    for i, lyr in enumerate(used_layers):
        top_z = float(lyr.get("top_z", -i * 3.0))
        bot_z = float(lyr.get("bottom_z", top_z - 3.0))
        soil_type = str(lyr.get("soil_type", ""))
        raw_rgba = tuple(lyr.get("color", [0.3, 0.2, 0.12, 1.0]))
        if len(raw_rgba) == 3:
            raw_rgba = (*raw_rgba, 1.0)
        col_rgba = _soil_color_linear(soil_type or str(lyr.get("id", "")), raw_rgba)

        st_style = "soil_clay"
        for k, v in style_map.items():
            if k in soil_type.lower() or k in str(lyr.get("id", "")).lower():
                st_style = v
                break

        mat = make_material(f"Mat_{lyr.get('id', i)}_{st_style}", col_rgba, roughness=0.86, style=st_style)
        t_amp = 0.0 if i == 0 else undulation_amp
        b_amp = 0.0 if i == len(used_layers) - 1 else undulation_amp
        mesh = _build_undulating_stratum_mesh(
            f"Soil_{lyr.get('id', i)}",
            -x_half,
            x_half,
            y_front,
            y_back,
            top_z,
            bot_z,
            t_amp,
            b_amp,
            top_phase=i * 1.1,
            bot_phase=(i + 1) * 1.1,
        )
        block = bpy.data.objects.new(f"Soil_{lyr.get('id', i)}_{lyr.get('name', '')[:14]}", mesh)
        _link_obj(block, col, mat)

        for ct in cut_tools:
            mod = block.modifiers.new(name=f"Cut_{ct.name}", type="BOOLEAN")
            mod.operation = "DIFFERENCE"
            mod.object = ct
            if hasattr(mod, "solver"):
                mod.solver = "FAST"
            bpy.context.view_layer.objects.active = block
            bpy.ops.object.modifier_apply(modifier=mod.name)
        objs.append(block)

    # Thin lush grass/verge strip at rear/edges of ground block for natural horizon transition
    grass_mat = make_material("Mat_Surface_GrassVerge", (0.075, 0.165, 0.045, 1.0), roughness=0.88, style="grass")
    verge = _add_box(
        "Ground_Grass_Verge",
        (0.0, y_back - 1.1, 0.04),
        (width_m + 0.06, 2.2, 0.08),
        col,
        grass_mat,
        bevel=0.02,
    )
    objs.append(verge)

    for ct in cut_tools:
        bpy.data.objects.remove(ct, do_unlink=True)

    # Translucent rippled groundwater table + bright front water-level marker bar
    gw_mat = make_material(
        "Mat_Groundwater",
        (0.04, 0.34, 0.68, 0.42),
        roughness=0.08,
        transmission=0.72,
        style="water",
    )
    gw = _add_box(
        "Groundwater_Table",
        (0.0, (y_front + y_back) * 0.5, water_table_z),
        (width_m + 0.12, (y_back - y_front) + 0.08, 0.06),
        col,
        gw_mat,
        bevel=0.0,
    )
    gw_line_mat = make_material(
        "Mat_GW_Line",
        (0.08, 0.55, 0.95, 1.0),
        roughness=0.25,
        emission=(0.05, 0.42, 0.85, 1.0),
        emission_strength=0.45,
    )
    gw_line = _add_box(
        "Groundwater_FrontLine",
        (0.0, y_front - 0.015, water_table_z),
        (width_m + 0.14, 0.03, 0.045),
        col,
        gw_line_mat,
        bevel=0.0,
    )
    objs.extend([gw, gw_line])
    return objs


# ---------------------------------------------------------------------------
# 2. generate_rebar_cage() — Longitudinal Bars + Dense Spiral Hoops + Sonic CSL Tubes
# ---------------------------------------------------------------------------
def generate_rebar_cage(
    pile_diameter_m: float = 1.0,
    cage_length_m: float = 11.5,
    n_main_bars: int = 14,
    cover_m: float = 0.07,
    center_xy: tuple[float, float] = (0.0, 0.0),
    top_z: float = 0.0,
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Create detailed rebar cage with longitudinal bars, dense hoops, stiffener rings, spacers & 3 CSL sonic tubes."""
    pile_diameter_m = _validate_range(pile_diameter_m, "pile_diameter_m", 0.4, 3.0)
    cage_length_m = _validate_range(cage_length_m, "cage_length_m", 2.0, 60.0)
    col = collection or get_or_create_collection("Structural_Elements")
    steel_mat = make_material("Mat_Rebar_Steel", (0.14, 0.16, 0.19, 1.0), roughness=0.36, metallic=0.88, style="raw_steel")
    sonic_mat = make_material("Mat_Sonic_Tube", (0.55, 0.58, 0.62, 1.0), roughness=0.28, metallic=0.90, style="raw_steel")
    spacer_mat = make_material("Mat_Concrete_Spacer", (0.28, 0.29, 0.30, 1.0), roughness=0.82, style="concrete")

    parent = bpy.data.objects.new("RebarCage_Assembly", None)
    parent.location = (center_xy[0], center_xy[1], top_z)
    col.objects.link(parent)

    r_cage = max(0.12, pile_diameter_m * 0.5 - cover_m)
    bar_radius = 0.017
    nb = max(8, min(n_main_bars, 24))

    for k in range(nb):
        ang = (2.0 * math.pi * k) / nb
        bx = r_cage * math.cos(ang)
        by = r_cage * math.sin(ang)
        bar = _add_cylinder(
            f"Rebar_Long_{k+1}",
            radius=bar_radius,
            depth=cage_length_m,
            location=(center_xy[0] + bx, center_xy[1] + by, top_z - cage_length_m * 0.5),
            col=col,
            mat=steel_mat,
            vertices=10,
        )
        _attach(bar, parent)

    # 3 CSL Sonic Logging Tubes (Ống siêu âm D60 nhô cao hơn đầu cọc 0.35m)
    for s_idx in range(3):
        ang = (2.0 * math.pi * s_idx) / 3.0 + 0.25
        sx = (r_cage - 0.032) * math.cos(ang)
        sy = (r_cage - 0.032) * math.sin(ang)
        stube = _add_cylinder(
            f"Sonic_CSL_Tube_{s_idx+1}",
            radius=0.028,
            depth=cage_length_m + 0.4,
            location=(center_xy[0] + sx, center_xy[1] + sy, top_z - cage_length_m * 0.5 + 0.2),
            col=col,
            mat=sonic_mat,
            vertices=12,
        )
        _attach(stube, parent)

    # Dense spiral/hoop rings every 0.32 m + thicker stiffener rings every 5th hoop
    n_hoops = max(6, int(cage_length_m / 0.32))
    for h in range(n_hoops):
        hz = top_z - 0.12 - h * (cage_length_m - 0.24) / max(1, n_hoops - 1)
        is_stiff = (h % 5 == 0)
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r_cage + (0.015 if not is_stiff else -0.022),
            minor_radius=0.010 if not is_stiff else 0.018,
            major_segments=22,
            minor_segments=6,
            location=(center_xy[0], center_xy[1], hz),
        )
        hoop = bpy.context.active_object
        hoop.name = f"Rebar_Hoop_{h+1}"
        _link_obj(hoop, col, steel_mat)
        _attach(hoop, parent)

        # Concrete wheel spacers (con kê định tâm) every 6th hoop
        if h % 6 == 2:
            for sp_a in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):
                spx = r_cage * math.cos(sp_a)
                spy = r_cage * math.sin(sp_a)
                sp = _add_cylinder(
                    f"Cage_Spacer_{h}_{int(sp_a*10)}",
                    0.065,
                    0.035,
                    (center_xy[0] + spx, center_xy[1] + spy, hz),
                    col,
                    spacer_mat,
                    vertices=14,
                    rotation_rad=(math.pi * 0.5, 0.0, sp_a),
                )
                _attach(sp, parent)

    return parent


# ---------------------------------------------------------------------------
# 3. generate_bored_pile() — Flanged Casing + Bentonite Slurry + Rebar Cage + Tremie + Concrete
# ---------------------------------------------------------------------------
def generate_bored_pile(
    diameter_m: float = 1.0,
    length_m: float = 12.0,
    casing_length_m: float = 3.2,
    center_xy: tuple[float, float] = (0.0, 0.0),
    collection: bpy.types.Collection | None = None,
) -> dict[str, bpy.types.Object]:
    """Generate flanged steel casing, translucent bentonite column, sectioned tremie + hopper, cage, and concrete."""
    diameter_m = _validate_range(diameter_m, "diameter_m", 0.5, 3.0)
    length_m = _validate_range(length_m, "length_m", 3.0, 70.0)
    casing_length_m = _validate_range(casing_length_m, "casing_length_m", 1.0, min(length_m, 20.0))
    col = collection or get_or_create_collection("Bored_Pile")

    r = diameter_m * 0.5
    casing_mat = make_material("Mat_Steel_Casing", (0.58, 0.16, 0.03, 1.0), roughness=0.38, metallic=0.72, style="painted_metal")
    tremie_mat = make_material("Mat_Tremie_Pipe", (0.48, 0.52, 0.56, 1.0), roughness=0.28, metallic=0.88, style="raw_steel")
    hopper_mat = make_material("Mat_Tremie_Hopper", (0.76, 0.34, 0.02, 1.0), roughness=0.34, metallic=0.35, style="painted_metal")
    conc_mat = make_material("Mat_Concrete_Pile", (0.27, 0.29, 0.31, 1.0), roughness=0.80, metallic=0.0, style="concrete")
    slurry_mat = make_material(
        "Mat_Bentonite_Slurry",
        (0.28, 0.36, 0.22, 0.36),
        roughness=0.14,
        transmission=0.48,
        style="slurry",
    )

    # Half-open or full flanged steel casing (cutaway front slot so cage inside casing is visible!)
    casing_root = bpy.data.objects.new("Steel_Casing_OngVach", None)
    casing_root.location = (center_xy[0], center_xy[1], -casing_length_m * 0.5 + 0.55)
    col.objects.link(casing_root)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=36,
        radius=r + 0.06,
        depth=casing_length_m,
        end_fill_type="NOTHING",
        location=casing_root.location,
    )
    casing_shell = bpy.context.active_object
    casing_shell.name = "Steel_Casing_Shell"
    sol = casing_shell.modifiers.new("Wall", "SOLIDIFY")
    sol.thickness = 0.038
    _link_obj(casing_shell, col, casing_mat)
    _attach(casing_shell, casing_root)

    # Top collar flange + 15cm elevated guide sleeve collar (ống dẫn hướng miệng hố khoan) + lifting lugs
    bpy.ops.mesh.primitive_torus_add(
        major_radius=r + 0.09,
        minor_radius=0.045,
        major_segments=32,
        minor_segments=10,
        location=(center_xy[0], center_xy[1], 0.55),
    )
    flange = bpy.context.active_object
    flange.name = "Casing_Top_Flange"
    _link_obj(flange, col, casing_mat)
    _attach(flange, casing_root)

    collar_sleeve = _add_cylinder(
        "Casing_Guide_Sleeve",
        radius=r + 0.14,
        depth=0.18,
        location=(center_xy[0], center_xy[1], 0.09),
        col=col,
        mat=make_material("Mat_GuideCollar", (0.42, 0.44, 0.46, 1.0), roughness=0.78, style="concrete"),
        vertices=32,
    )
    _attach(collar_sleeve, casing_root)

    # Rubber / mortar Tremie stopper plug (independent object descending inside Tremie before concrete)
    plug_mat = make_material("Mat_TremieStopperPlug", (0.78, 0.14, 0.08, 1.0), roughness=0.45, metallic=0.1, style="painted_metal")
    stopper_plug = _add_cylinder(
        "Tremie_Stopper_Plug",
        radius=0.11,
        depth=0.28,
        location=(center_xy[0], center_xy[1], 2.05),
        col=col,
        mat=plug_mat,
        vertices=18,
    )

    # Translucent bentonite slurry column inside borehole
    slurry = _add_cylinder(
        "Bentonite_Slurry_Column",
        radius=r - 0.025,
        depth=length_m - 0.4,
        location=(center_xy[0], center_xy[1], -length_m * 0.5 + 0.2),
        col=col,
        mat=slurry_mat,
        vertices=28,
    )

    # Sectioned Tremie pipe assembly with flanged couplings + support table + cone hopper
    tremie_parent = bpy.data.objects.new("Tremie_Pipe_Assembly", None)
    tremie_parent.location = (center_xy[0], center_xy[1], 0.0)
    col.objects.link(tremie_parent)

    pipe_len = length_m + 1.8
    pipe = _add_cylinder(
        "Tremie_Shaft",
        0.125,
        pipe_len,
        (center_xy[0], center_xy[1], -length_m * 0.5 + 1.05),
        col,
        tremie_mat,
        20,
    )
    _attach(pipe, tremie_parent)

    # Flanged joints every 2.2m along Tremie pipe
    for jz in range(-10, 2, 2):
        joint = _add_cylinder(
            f"Tremie_Coupling_{jz+12}",
            0.165,
            0.12,
            (center_xy[0], center_xy[1], float(jz) + 0.4),
            col,
            tremie_mat,
            20,
        )
        _attach(joint, tremie_parent)

    hopper = _add_cone(
        "Tremie_Hopper",
        radius1=0.15,
        radius2=0.62,
        depth=0.92,
        location=(center_xy[0], center_xy[1], 2.38),
        col=col,
        mat=hopper_mat,
        vertices=28,
    )
    _attach(hopper, tremie_parent)
    hopper_rim = _add_cylinder("Tremie_Hopper_Rim", 0.64, 0.14, (center_xy[0], center_xy[1], 2.88), col, hopper_mat, 28)
    _attach(hopper_rim, tremie_parent)

    cage = generate_rebar_cage(
        pile_diameter_m=diameter_m,
        cage_length_m=length_m - 0.35,
        center_xy=center_xy,
        top_z=0.25,
        collection=col,
    )

    concrete = _add_cylinder(
        "Concrete_Pile_Body",
        radius=r - 0.008,
        depth=length_m,
        location=(center_xy[0], center_xy[1], -length_m * 0.5),
        col=col,
        mat=conc_mat,
        vertices=36,
    )

    return {
        "casing": casing_root,
        "slurry": slurry,
        "rebar_cage": cage,
        "tremie": tremie_parent,
        "stopper_plug": stopper_plug,
        "concrete": concrete,
    }


# ---------------------------------------------------------------------------
# 4. Rich Construction Machinery Builders (Rotary Rig, Crane, Mixer Truck, Slurry Plant)
# ---------------------------------------------------------------------------
def build_drilling_rig(
    location: tuple[float, float, float] = (-3.5, 0.4, 0.0),
    collection: bpy.types.Collection | None = None,
    showcase_mode: bool = False,
) -> dict[str, bpy.types.Object]:
    """Build realistic crawler rotary drilling rig (Bauer BG / Sany SR style) with glazed FOPS cab, hydraulic luffing jacks, telescopic Kelly bar & helical toothed auger."""
    col = collection or get_or_create_collection("Construction_Equipment")
    rig_root = bpy.data.objects.new("Rotary_Drilling_Rig", None)
    rig_root.location = location
    col.objects.link(rig_root)

    yellow_mat = make_material("Mat_RigYellow", (0.78, 0.44, 0.02, 1.0), roughness=0.32, metallic=0.28, style="painted_metal")
    blue_mat = make_material("Mat_TLUBlue", (0.018, 0.11, 0.30, 1.0), roughness=0.35, metallic=0.34, style="painted_metal")
    dark_mat = make_material("Mat_RigDarkFrame", (0.06, 0.07, 0.08, 1.0), roughness=0.45, metallic=0.72, style="painted_metal")
    steel_mat = make_material("Mat_KellySteel", (0.44, 0.48, 0.53, 1.0), roughness=0.24, metallic=0.90, style="raw_steel")
    chrome_mat = make_material("Mat_HydraulicChrome", (0.74, 0.77, 0.80, 1.0), roughness=0.12, metallic=0.96, style="raw_steel")

    lx, ly, lz = location
    _build_crawler_tracks("DrillRig", rig_root, (lx - 0.3, ly, lz), track_len=4.6, gauge_y=2.35, track_w=0.68, track_h=0.78, col=col)

    # Upper revolving deck, louvered engine bay, radiator fan cowling, exhaust & cast counterweight
    _attach(_add_box("Rig_UpperDeck", (lx - 0.5, ly, lz + 1.02), (3.75, 2.30, 0.24), col, dark_mat, bevel=0.025), rig_root)
    _attach(_add_box("Rig_EngineHouse", (lx - 0.88, ly + 0.20, lz + 1.72), (2.75, 1.44, 1.18), col, yellow_mat, bevel=0.04), rig_root)
    for vi in range(4):
        _attach(_add_box(f"Rig_VentLouver_{vi}", (lx - 0.4 - vi * 0.48, ly + 0.94, lz + 1.76), (0.32, 0.04, 0.62), col, dark_mat, bevel=0.005), rig_root)
    _attach(_add_box("Rig_EngineHoodTop", (lx - 1.02, ly + 0.20, lz + 2.36), (1.95, 1.18, 0.18), col, dark_mat, bevel=0.025), rig_root)
    _attach(_add_cylinder("Rig_AirCleaner", 0.18, 0.48, (lx - 0.95, ly + 0.45, lz + 2.58), col, dark_mat, 16), rig_root)
    _attach(_add_cylinder("Rig_ExhaustStack", 0.08, 0.95, (lx - 1.55, ly + 0.55, lz + 2.82), col, steel_mat, 14), rig_root)
    _attach(_add_box("Rig_Counterweight", (lx - 2.38, ly, lz + 1.66), (0.86, 2.38, 1.30), col, blue_mat, bevel=0.06), rig_root)
    _attach(_add_box("Rig_CounterweightTrim", (lx - 2.82, ly, lz + 1.42), (0.04, 2.22, 0.16), col, yellow_mat, bevel=0.005), rig_root)

    # Detailed FOPS steel-framed glazed cab (zero transmission blur)
    _build_glazed_cabin("DrillRig", rig_root, (lx + 0.62, ly - 0.68, lz + 1.88), (1.46, 0.92, 1.56), yellow_mat, dark_mat, col)

    # Mast over X = lx + 3.5
    mast_x = lx + 3.5
    mast_col_x = mast_x - 0.54
    _attach(_add_box("Rig_Mast_Spine", (mast_col_x, ly, lz + 6.45), (0.38, 0.48, 11.7), col, yellow_mat, bevel=0.025), rig_root)
    _attach(_add_box("Rig_Mast_BaseYoke", (mast_col_x, ly, lz + 0.72), (0.62, 0.78, 0.52), col, dark_mat, bevel=0.02), rig_root)
    _build_lattice_mast(
        "Rig_MastLattice",
        rig_root,
        (mast_col_x - 0.24, ly, lz + 0.8),
        (mast_col_x - 0.24, ly, lz + 12.15),
        half_w=0.22,
        half_d=0.26,
        n_bays=12,
        col=col,
        chord_mat=yellow_mat,
        brace_mat=dark_mat,
        chord_r=0.042,
        brace_r=0.02,
    )
    # Cathead crown assembly + grooved crown pulleys
    _attach(_add_box("Rig_Cathead", (mast_col_x + 0.30, ly, lz + 12.40), (1.12, 0.58, 0.48), col, blue_mat, bevel=0.025), rig_root)
    for py_off in (-0.16, 0.16):
        pulley = _add_cylinder(f"Rig_CrownSheave_{int(py_off*100)}", 0.30, 0.09, (mast_x, ly + py_off, lz + 12.50), col, dark_mat, 22, rotation_rad=(math.pi * 0.5, 0.0, 0.0))
        _attach(pulley, rig_root)

    # Twin chrome hydraulic luffing cylinders & rear backstay tubes
    for sy_off in (-0.42, 0.42):
        _add_hydraulic_cylinder(
            f"Rig_Luff_{int(sy_off*100)}",
            (lx + 0.82, ly + sy_off, lz + 1.25),
            (mast_col_x - 0.08, ly + sy_off * 0.72, lz + 5.25),
            0.09,
            yellow_mat,
            chrome_mat,
            rig_root,
            col,
            rod_ratio=0.42,
        )
        _attach(_add_strut_between(f"Rig_Backstay_{int(sy_off*100)}", (lx - 0.65, ly + sy_off, lz + 2.25), (mast_col_x - 0.15, ly + sy_off * 0.45, lz + 9.4), 0.05, col, dark_mat, 10), rig_root)

    # Twin-motor hydraulic rotary drive gearbox + guide sledge
    rotary_head = _attach(_add_box("Rig_RotaryGearbox", (mast_x - 0.14, 0.0, lz + 5.15), (0.98, 0.96, 0.98), col, blue_mat, bevel=0.03), rig_root)
    _attach(_add_cylinder("Rig_RotaryDriveCollar", 0.36, 1.32, (mast_x, 0.0, lz + 5.15), col, yellow_mat, 24), rotary_head)
    for my_off in (-0.34, 0.34):
        _attach(_add_cylinder(f"Rig_TorqueMotor_{int(my_off*100)}", 0.18, 0.56, (mast_x - 0.25, my_off, lz + 5.95), col, dark_mat, 16), rotary_head)

    # Stepped 3-section telescopic Kelly bar + wire rope + swivel
    kelly_z_off = 0.35 if showcase_mode else 0.0
    kelly_bar = _attach(_add_cylinder("Rig_Kelly_Outer", 0.16, 6.2, (mast_x, 0.0, lz + 6.9 + kelly_z_off), col, steel_mat, 18), rig_root)
    _attach(_add_cylinder("Rig_Kelly_MidFlange", 0.21, 0.22, (mast_x, 0.0, lz + 3.85 + kelly_z_off), col, dark_mat, 18), kelly_bar)
    _attach(_add_cylinder("Rig_Kelly_Inner", 0.12, 4.4, (mast_x, 0.0, lz + 2.4 + kelly_z_off), col, chrome_mat, 16), kelly_bar)
    _attach(_add_strut_between("Rig_HoistCable", (mast_x, 0.0, lz + 12.45), (mast_x, 0.0, lz + 10.0 + kelly_z_off), 0.024, col, dark_mat, 8), rig_root)

    # Detailed Spiral Auger Bucket + staggered helix blades + 6 carbide teeth + showcase casing pad
    auger_z = lz + (0.78 if showcase_mode else 0.55)
    auger = _add_cylinder("Rig_Auger_Bucket", 0.44, 1.48, (mast_x, 0.0, auger_z), col, yellow_mat, 24)
    _attach(auger, kelly_bar)
    for f_idx in range(4):
        fz = auger_z - 0.42 + f_idx * 0.28
        fin = _add_cylinder(f"Rig_AugerFin_{f_idx}", 0.49, 0.055, (mast_x, 0.0, fz), col, dark_mat, 24)
        fin.rotation_euler = (0.20, 0.0, f_idx * 0.95)
        _attach(fin, auger)
    for t_idx in range(6):
        ang = t_idx * math.pi / 3.0
        tooth = _add_cone(
            f"Rig_BucketTooth_{t_idx}",
            0.055,
            0.01,
            0.20,
            (mast_x + 0.36 * math.cos(ang), 0.36 * math.sin(ang), auger_z - 0.80),
            col,
            chrome_mat,
            8,
            rotation_rad=(math.pi - 0.18, 0.0, ang),
        )
        _attach(tooth, auger)
    if showcase_mode:
        _attach(_add_cylinder("DrillRig_ShowcaseCollar", 0.58, 0.26, (mast_x, 0.0, lz + 0.13), col, blue_mat, 28), rig_root)

    return {"root": rig_root, "rotary_head": rotary_head, "kelly_bar": kelly_bar, "auger": auger}


def build_crawler_crane(
    location: tuple[float, float, float] = (5.2, 2.8, 0.0),
    boom_tip_offset: tuple[float, float, float] = (-4.6, -2.4, 11.2),
    collection: bpy.types.Collection | None = None,
    showcase_mode: bool = False,
) -> dict[str, bpy.types.Object]:
    """Build articulated crawler lattice-boom crane with glazed cabin, stacked counterweights, A-frame gantry sheaves, 4-part hoist ropes & forged hook block."""
    col = collection or get_or_create_collection("Construction_Equipment")
    root = bpy.data.objects.new("Service_Crawler_Crane", None)
    root.location = location
    col.objects.link(root)

    red_mat = make_material("Mat_CraneOrangeRed", (0.74, 0.16, 0.025, 1.0), roughness=0.32, metallic=0.25, style="painted_metal")
    white_mat = make_material("Mat_CraneWhite", (0.72, 0.73, 0.74, 1.0), roughness=0.36, metallic=0.18, style="painted_metal")
    dark_mat = make_material("Mat_CraneDark", (0.06, 0.07, 0.08, 1.0), roughness=0.45, metallic=0.72, style="painted_metal")
    steel_mat = make_material("Mat_KellySteel", (0.46, 0.50, 0.55, 1.0), roughness=0.25, metallic=0.90, style="raw_steel")

    lx, ly, lz = location
    _build_crawler_tracks("Crane", root, (lx, ly, lz), track_len=4.3, gauge_y=2.45, track_w=0.68, track_h=0.74, col=col)
    _attach(_add_box("Crane_Deck", (lx + 0.25, ly, lz + 0.96), (3.3, 2.25, 0.22), col, dark_mat, bevel=0.02), root)
    _attach(_add_box("Crane_House", (lx + 0.32, ly + 0.14, lz + 1.62), (3.0, 1.65, 1.15), col, red_mat, bevel=0.04), root)
    _attach(_add_box("Crane_Stripe", (lx + 0.32, ly + 0.14, lz + 1.62), (3.04, 1.69, 0.24), col, white_mat, bevel=0.01), root)
    _attach(_add_cylinder("Crane_Exhaust", 0.075, 0.75, (lx + 1.25, ly + 0.55, lz + 2.48), col, steel_mat, 12), root)
    # Tiered heavy rear counterweight plates
    for cw_i in range(3):
        _attach(_add_box(f"Crane_CW_{cw_i}", (lx + 1.88, ly, lz + 1.22 + cw_i * 0.34), (0.86, 2.28, 0.30), col, dark_mat, bevel=0.03), root)

    # Clean steel-pillared glazed operator cabin (faces boom -X)
    _build_glazed_cabin("Crane", root, (lx - 0.92, ly - 0.68, lz + 1.76), (1.32, 0.86, 1.48), red_mat, dark_mat, col)
    for part in root.children:
        if "Crane_GlassFront" in part.name:
            part.location.x = lx - 0.92 - 1.32 * 0.44
        if "Crane_CabRearWall" in part.name:
            part.location.x = lx - 0.92 + 1.32 * 0.44

    boom_base = (lx - 0.95, ly, lz + 1.65)
    boom_tip = (lx + boom_tip_offset[0], ly + boom_tip_offset[1], lz + boom_tip_offset[2])
    _build_lattice_mast(
        "Crane_Boom",
        root,
        boom_base,
        boom_tip,
        half_w=0.40,
        half_d=0.40,
        n_bays=12,
        col=col,
        chord_mat=red_mat,
        brace_mat=white_mat,
        chord_r=0.048,
        brace_r=0.022,
    )
    # Boom tip crown sheave assembly
    for dy_s in (-0.14, 0.14):
        _attach(_add_cylinder(f"Crane_TipSheave_{int(dy_s*100)}", 0.26, 0.08, (boom_tip[0], boom_tip[1] + dy_s, boom_tip[2]), col, dark_mat, 20, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), root)

    # A-frame gantry + twin equalizer sheaves + pendant cables
    gantry_top = (lx + 0.85, ly, lz + 3.95)
    _attach(_add_strut_between("Crane_Gantry_L", (lx + 0.2, ly - 0.7, lz + 2.15), gantry_top, 0.06, col, dark_mat, 8), root)
    _attach(_add_strut_between("Crane_Gantry_R", (lx + 0.2, ly + 0.7, lz + 2.15), gantry_top, 0.06, col, dark_mat, 8), root)
    _attach(_add_cylinder("Crane_GantrySheave", 0.20, 0.24, gantry_top, col, steel_mat, 16, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), root)
    _attach(_add_strut_between("Crane_PendantL", (gantry_top[0], gantry_top[1] - 0.12, gantry_top[2]), (boom_tip[0], boom_tip[1] - 0.18, boom_tip[2]), 0.022, col, steel_mat, 8), root)
    _attach(_add_strut_between("Crane_PendantR", (gantry_top[0], gantry_top[1] + 0.12, gantry_top[2]), (boom_tip[0], boom_tip[1] + 0.18, boom_tip[2]), 0.022, col, steel_mat, 8), root)

    # 2-part hoist wire cables & forged C-hook block
    hook_z = max(lz + (2.6 if showcase_mode else 3.4), boom_tip[2] - 4.4)
    for dy_r in (-0.09, 0.09):
        _attach(_add_strut_between(f"Crane_HoistLine_{int(dy_r*100)}", (boom_tip[0], boom_tip[1] + dy_r, boom_tip[2]), (boom_tip[0], boom_tip[1] + dy_r, hook_z + 0.15), 0.018, col, steel_mat, 8), root)
    hook = _add_forged_hook_block("Crane_HookBlock", (boom_tip[0], boom_tip[1], hook_z - 0.15), red_mat, steel_mat, dark_mat, root, col)
    return {"root": root, "hook": hook}


def build_concrete_mixer_truck(
    location: tuple[float, float, float] = (4.2, -0.35, 0.0),
    yaw_deg: float = 172.0,
    collection: bpy.types.Collection | None = None,
) -> dict[str, bpy.types.Object]:
    """Build 3-axle concrete transit mixer truck with cab, chassis, rotating drum & rear discharge chute aimed toward borehole."""
    col = collection or get_or_create_collection("Construction_Equipment")
    root = bpy.data.objects.new("Concrete_Mixer_Truck", None)
    root.location = location
    col.objects.link(root)

    cab_mat = make_material("Mat_MixerCabWhite", (0.72, 0.74, 0.76, 1.0), roughness=0.30, metallic=0.22, style="painted_metal")
    drum_mat = make_material("Mat_MixerDrumYellow", (0.78, 0.46, 0.03, 1.0), roughness=0.34, metallic=0.26, style="painted_metal")
    blue_stripe = make_material("Mat_TLUBlue", (0.018, 0.11, 0.30, 1.0), roughness=0.36, metallic=0.32, style="painted_metal")
    chassis_mat = make_material("Mat_TruckChassis", (0.06, 0.07, 0.08, 1.0), roughness=0.50, metallic=0.70, style="painted_metal")
    tire_mat = make_material("Mat_RubberTire", (0.03, 0.032, 0.035, 1.0), roughness=0.82, metallic=0.05, style="asphalt")
    glass_mat = make_material("Mat_CabGlass", (0.09, 0.22, 0.32, 0.58), roughness=0.06, metallic=0.1, transmission=0.65, style="glass")

    # Build at origin facing +X (rear discharge at -X), then rotate root by yaw_deg!
    # Wait: if rear is at -X, when yaw_deg=0 and truck is at X=+4.2, rear (-X) ALREADY faces X=0!
    lx, ly, lz = location
    _attach(_add_box("Mixer_Chassis", (lx + 0.3, ly, lz + 0.78), (5.8, 1.15, 0.28), col, chassis_mat, bevel=0.02), root)
    _attach(_add_box("Mixer_Bumper", (lx + 3.25, ly, lz + 0.68), (0.28, 2.25, 0.36), col, chassis_mat, bevel=0.02), root)

    # 3 axles (front steering at +2.4, tandem rear at -1.2 and -2.1)
    for ax_i, ax_x in enumerate((2.35, -1.05, -2.05)):
        for sy in (-0.98, 0.98):
            wheel = _add_cylinder(
                f"Mixer_Tire_{ax_i}_{int(sy*10)}",
                0.50,
                0.34 if ax_i == 0 else 0.52,
                (lx + ax_x, ly + sy, lz + 0.50),
                col,
                tire_mat,
                22,
                rotation_rad=(math.pi * 0.5, 0.0, 0.0),
            )
            _attach(wheel, root)
            rim = _add_cylinder(
                f"Mixer_Rim_{ax_i}_{int(sy*10)}",
                0.26,
                0.36 if ax_i == 0 else 0.55,
                (lx + ax_x, ly + sy, lz + 0.50),
                col,
                cab_mat,
                16,
                rotation_rad=(math.pi * 0.5, 0.0, 0.0),
            )
            _attach(rim, root)

    # Truck forward cab at +X
    _attach(_add_box("Mixer_CabBody", (lx + 2.35, ly, lz + 1.62), (1.75, 2.22, 1.52), col, cab_mat, bevel=0.045), root)
    _attach(_add_box("Mixer_Windshield", (lx + 3.20, ly, lz + 1.90), (0.14, 1.96, 0.75), col, glass_mat, bevel=0.01), root)
    _attach(_add_box("Mixer_Grille", (lx + 3.23, ly, lz + 1.22), (0.12, 1.75, 0.45), col, chassis_mat, bevel=0.01), root)
    _attach(_add_cylinder("Mixer_WaterTank", 0.34, 1.5, (lx + 1.18, ly, lz + 1.55), col, blue_stripe, 18, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), root)

    # Inclined teardrop mixer drum (tilted 14 deg up towards rear -X discharge!)
    drum_root = bpy.data.objects.new("Mixer_Drum_Assembly", None)
    drum_root.location = (lx - 0.75, ly, lz + 2.05)
    drum_root.rotation_euler = (0.0, math.radians(-14.0), 0.0)
    col.objects.link(drum_root)
    _attach(drum_root, root)

    dlx, dly, dlz = drum_root.location
    mid_drum = _add_cylinder("Mixer_DrumBelly", 1.08, 1.85, (dlx, dly, dlz), col, drum_mat, 26, rotation_rad=(0.0, math.pi * 0.5, 0.0))
    _attach(mid_drum, drum_root)
    stripe = _add_cylinder("Mixer_DrumStripe", 1.10, 0.45, (dlx, dly, dlz), col, blue_stripe, 26, rotation_rad=(0.0, math.pi * 0.5, 0.0))
    _attach(stripe, drum_root)
    rear_cone = _add_cone("Mixer_DrumRearCone", 1.08, 0.48, 1.35, (dlx - 1.58, dly, dlz), col, drum_mat, 26, rotation_rad=(0.0, -math.pi * 0.5, 0.0))
    _attach(rear_cone, drum_root)
    front_cone = _add_cone("Mixer_DrumFrontCone", 1.08, 0.62, 0.95, (dlx + 1.38, dly, dlz), col, drum_mat, 26, rotation_rad=(0.0, math.pi * 0.5, 0.0))
    _attach(front_cone, drum_root)

    # Rear charge hopper & angled discharge chute reaching accurately into borehole Tremie hopper rim
    _attach(_add_cone("Mixer_ChargeFunnel", 0.30, 0.56, 0.55, (lx - 2.48, ly, lz + 2.75), col, chassis_mat, 20), root)
    chute = _add_strut_between("Mixer_Chute", (lx - 2.38, ly, lz + 2.42), (lx - 4.05, ly + 0.32, lz + 2.86), 0.16, col, drum_mat, 14)
    _attach(chute, root)

    if abs(yaw_deg - 180.0) > 1.0 and abs(yaw_deg) > 1.0:
        root.rotation_euler.z = math.radians(yaw_deg - 180.0)
    return {"root": root, "drum": drum_root}


def build_slurry_plant(
    location: tuple[float, float, float] = (-6.2, 4.6, 0.0),
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Build bentonite slurry mixing & desanding tank unit with supply/return circulation pipes."""
    col = collection or get_or_create_collection("Construction_Equipment")
    root = bpy.data.objects.new("Bentonite_Slurry_Station", None)
    root.location = location
    col.objects.link(root)

    tank_mat = make_material("Mat_SlurryTankTeal", (0.04, 0.26, 0.28, 1.0), roughness=0.38, metallic=0.35, style="painted_metal")
    pipe_mat = make_material("Mat_SlurryPipe", (0.35, 0.38, 0.42, 1.0), roughness=0.35, metallic=0.80, style="raw_steel")
    lx, ly, lz = location
    for idx, dx in enumerate((-1.15, 1.15)):
        _attach(_add_cylinder(f"Bentonite_Tank_{idx+1}", 0.92, 3.2, (lx + dx, ly, lz + 1.6), col, tank_mat, 24, bevel=0.02), root)
        _attach(_add_cylinder(f"Bentonite_Cap_{idx+1}", 0.96, 0.14, (lx + dx, ly, lz + 3.25), col, pipe_mat, 24), root)
    _attach(_add_box("Desander_Unit", (lx, ly - 1.35, lz + 0.95), (2.2, 1.1, 1.7), col, tank_mat, bevel=0.03), root)
    _attach(_add_strut_between("Slurry_SupplyPipe", (lx + 0.8, ly - 1.5, lz + 0.45), (0.35, 0.45, lz + 0.38), 0.065, col, pipe_mat, 10), root)
    _attach(_add_strut_between("Slurry_ReturnPipe", (0.45, -0.35, lz + 0.32), (lx + 0.2, ly - 1.5, lz + 0.32), 0.055, col, tank_mat, 10), root)
    return root


# ---------------------------------------------------------------------------
# 5. Precast Driven & Static Pressed Piles (Ch.4: ch4_coc_duc_san_ep_dong)
# ---------------------------------------------------------------------------
def build_pile_driver_rig(
    location: tuple[float, float, float] = (-4.5, 0.4, 0.0),
    collection: bpy.types.Collection | None = None,
    showcase_mode: bool = False,
) -> dict[str, bpy.types.Object]:
    """Build diesel pile hammer rig with tall leader mast, ribbed diesel hammer ram, pile helmet & RC pile."""
    col = collection or get_or_create_collection("Driven_Pile_System")
    root = bpy.data.objects.new("Diesel_Pile_Driver_Rig", None)
    root.location = location
    col.objects.link(root)

    yellow_mat = make_material("Mat_RigYellow", (0.76, 0.42, 0.02, 1.0), roughness=0.34, metallic=0.28, style="painted_metal")
    red_mat = make_material("Mat_CraneOrangeRed", (0.74, 0.16, 0.025, 1.0), roughness=0.32, metallic=0.25, style="painted_metal")
    dark_mat = make_material("Mat_RigDarkFrame", (0.06, 0.07, 0.08, 1.0), roughness=0.45, metallic=0.72, style="painted_metal")
    conc_mat = make_material("Mat_PrecastConcrete", (0.36, 0.37, 0.39, 1.0), roughness=0.74, style="concrete")
    steel_mat = make_material("Mat_SpliceSteel", (0.34, 0.38, 0.42, 1.0), roughness=0.28, metallic=0.88, style="raw_steel")

    lx, ly, lz = location
    _build_crawler_tracks("PileDriver", root, (lx - 1.6, ly, lz), track_len=4.1, gauge_y=2.25, track_w=0.65, track_h=0.74, col=col)
    _attach(_add_box("Driver_House", (lx - 1.85, ly + 0.15, lz + 1.55), (2.9, 1.68, 1.18), col, yellow_mat, bevel=0.04), root)
    _attach(_add_box("Driver_Counterweight", (lx - 3.35, ly, lz + 1.52), (0.80, 2.20, 1.15), col, dark_mat, bevel=0.04), root)
    _build_glazed_cabin("PileDriver", root, (lx - 0.85, ly - 0.68, lz + 1.78), (1.22, 0.84, 1.44), yellow_mat, dark_mat, col)

    pile_x = lx + 1.1
    _build_lattice_mast(
        "Driver_LeaderMast",
        root,
        (pile_x - 0.54, ly, lz + 0.35),
        (pile_x - 0.54, ly, lz + 12.6),
        half_w=0.28,
        half_d=0.30,
        n_bays=13,
        col=col,
        chord_mat=red_mat,
        brace_mat=yellow_mat,
        chord_r=0.045,
        brace_r=0.022,
    )
    for sy in (-0.45, 0.45):
        _attach(_add_strut_between(f"Driver_Stay_{int(sy*100)}", (lx - 1.55, ly + sy, lz + 2.15), (pile_x - 0.55, ly + sy * 0.5, lz + 9.8), 0.052, col, dark_mat, 10), root)

    hammer = _attach(_add_cylinder("Diesel_Hammer_Body", 0.31, 2.35, (pile_x, 0.0, lz + 5.8), col, dark_mat, 22), root)
    for rib_z in (-0.7, -0.35, 0.0, 0.35, 0.7):
        _attach(_add_cylinder(f"Diesel_CoolingFin_{int(rib_z*100)}", 0.34, 0.08, (pile_x, 0.0, lz + 5.8 + rib_z), col, steel_mat, 22), hammer)
    _attach(_add_cylinder("Diesel_Hammer_Piston", 0.21, 1.15, (pile_x, 0.0, lz + 7.25), col, steel_mat, 18), hammer)
    _attach(_add_cylinder("Pile_Helmet_Cap", 0.38, 0.52, (pile_x, 0.0, lz + 4.35), col, red_mat, 22), hammer)

    pile_parent = bpy.data.objects.new("Driven_Square_RC_Pile", None)
    pile_parent.location = (pile_x, 0.0, 0.0)
    col.objects.link(pile_parent)
    if showcase_mode:
        _attach(_add_box("Driver_GroundCollar", (pile_x, 0.0, lz + 0.14), (1.15, 1.15, 0.28), col, dark_mat, bevel=0.015), root)
        _attach(_add_box("RC_Pile_UpperSeg", (pile_x, 0.0, lz + 2.10), (0.42, 0.42, 3.85), col, conc_mat, bevel=0.015), pile_parent)
        _attach(_add_box("RC_Pile_SpliceCollar_BanMa", (pile_x, 0.0, lz + 1.85), (0.46, 0.46, 0.32), col, steel_mat, bevel=0.01), pile_parent)
    else:
        _attach(_add_box("RC_Pile_LowerSeg", (pile_x, 0.0, -5.2), (0.42, 0.42, 6.0), col, conc_mat, bevel=0.015), pile_parent)
        _attach(_add_box("RC_Pile_SpliceCollar_BanMa", (pile_x, 0.0, -2.15), (0.46, 0.46, 0.36), col, steel_mat, bevel=0.01), pile_parent)
        _attach(_add_box("RC_Pile_UpperSeg", (pile_x, 0.0, 1.0), (0.42, 0.42, 6.0), col, conc_mat, bevel=0.015), pile_parent)
        _attach(_add_cone("RC_Pile_SteelShoe", 0.28, 0.03, 0.55, (pile_x, 0.0, -8.48), col, steel_mat, 4, rotation_rad=(math.pi, 0.0, math.pi * 0.25)), pile_parent)

    return {"root": root, "hammer": hammer, "pile": pile_parent}


def build_static_pile_press(
    location: tuple[float, float, float] = (2.0, 0.5, 0.0),
    collection: bpy.types.Collection | None = None,
    showcase_mode: bool = False,
) -> dict[str, bpy.types.Object]:
    """Build ZYJ self-walking hydraulic static pile press grounded cleanly on walking boat shoes, counterweight wings, glazed cabin & twin clamping cylinders."""
    col = collection or get_or_create_collection("Static_Press_System")
    root = bpy.data.objects.new("Hydraulic_Static_Pile_Press", None)
    root.location = location
    col.objects.link(root)

    blue_mat = make_material("Mat_TLUBlue", (0.018, 0.11, 0.30, 1.0), roughness=0.34, metallic=0.35, style="painted_metal")
    orange_mat = make_material("Mat_PressOrange", (0.78, 0.28, 0.02, 1.0), roughness=0.34, metallic=0.28, style="painted_metal")
    cw_grey = make_material("Mat_CounterweightConc", (0.28, 0.30, 0.33, 1.0), roughness=0.74, style="concrete")
    dark_mat = make_material("Mat_RigDarkFrame", (0.06, 0.07, 0.08, 1.0), roughness=0.45, metallic=0.72, style="painted_metal")
    steel_mat = make_material("Mat_SpliceSteel", (0.34, 0.38, 0.42, 1.0), roughness=0.28, metallic=0.88, style="raw_steel")
    chrome_mat = make_material("Mat_HydraulicChrome", (0.76, 0.79, 0.82, 1.0), roughness=0.12, metallic=0.96, style="raw_steel")
    phc_mat = make_material("Mat_SpunPileConcrete", (0.40, 0.41, 0.43, 1.0), roughness=0.66, style="concrete")

    lx, ly, lz = location
    for sy in (-1.42, 1.42):
        _attach(_add_box(f"Press_WalkBoat_{int(sy*10)}", (lx, ly + sy, lz + 0.18), (5.8, 0.62, 0.36), col, dark_mat, bevel=0.025), root)
    for sx in (-2.25, 2.25):
        for sy in (-1.42, 1.42):
            _attach(_add_cylinder(f"Press_WalkLeg_{int(sx*10)}_{int(sy*10)}", 0.14, 0.56, (lx + sx, ly + sy, lz + 0.54), col, chrome_mat, 14), root)
    _attach(_add_box("Press_MainDeck", (lx, ly, lz + 0.84), (5.1, 3.45, 0.42), col, blue_mat, bevel=0.03), root)

    for side_i, sx in enumerate((-1.68, 1.68)):
        _attach(_add_box(f"Press_CWTray_{side_i}", (lx + sx, ly, lz + 1.08), (1.62, 3.15, 0.12), col, dark_mat, bevel=0.015), root)
        for tier in range(4):
            for row_y in (-0.78, 0.78):
                cmat = orange_mat if (tier + side_i) % 2 == 0 else cw_grey
                blk = _add_box(
                    f"Press_CW_{side_i}_{tier}_{int(row_y*10)}",
                    (lx + sx, ly + row_y, lz + 1.42 + tier * 0.54),
                    (1.48, 1.38, 0.50),
                    col,
                    cmat,
                    bevel=0.03,
                )
                _attach(blk, root)

    cy_press = ly - 0.10 if showcase_mode else 0.05
    _attach(_add_box("Press_TopCrossBeam", (lx, cy_press + 0.10, lz + 4.25), (2.25, 1.25, 0.48), col, blue_mat, bevel=0.03), root)
    for sx in (-0.82, 0.82):
        _attach(_add_box(f"Press_GuideCol_{int(sx*100)}", (lx + sx, cy_press + 0.10, lz + 2.55), (0.24, 0.30, 3.25), col, steel_mat, bevel=0.015), root)
        _attach(_add_cylinder(f"Press_JackCyl_{int(sx*100)}", 0.17, 1.55, (lx + sx * 0.65, cy_press, lz + 3.35), col, orange_mat, 18), root)

    clamp_box = _attach(_add_box("Press_ClampingBox", (lx, cy_press, lz + 2.15), (1.18, 1.02, 0.76), col, orange_mat, bevel=0.03), root)
    for sx in (-0.53, 0.53):
        _attach(_add_cylinder(f"Press_JackRod_{int(sx*100)}", 0.10, 1.25, (lx + sx, cy_press, lz + 2.68), col, chrome_mat, 16), clamp_box)

    _build_glazed_cabin("Press", root, (lx + 1.55, ly - 1.15, lz + 4.05), (1.18, 0.92, 1.38), blue_mat, dark_mat, col)
    _attach(_add_cylinder("Press_JibPost", 0.14, 2.2, (lx - 2.0, ly + 1.2, lz + 4.2), col, orange_mat, 14), root)
    _attach(_add_strut_between("Press_JibBoom", (lx - 2.0, ly + 1.2, lz + 5.15), (lx - 0.4, ly + 0.1, lz + 6.45), 0.11, col, orange_mat, 8), root)

    if showcase_mode:
        _attach(_add_cylinder("Press_ShowcasePileGuide", 0.48, 0.24, (lx, cy_press, lz + 0.12), col, dark_mat, 24), root)
        spun_pile = _add_cylinder("Pressed_Spun_PHC_Pile", 0.26, 4.6, (lx, cy_press, lz + 2.35), col, phc_mat, 28)
        _attach(_add_cylinder("PHC_EndPlate_Flange", 0.28, 0.16, (lx, cy_press, lz + 4.55), col, steel_mat, 28), spun_pile)
        return {"root": root, "clamp_box": clamp_box, "spun_pile": spun_pile}

    spun_pile = _add_cylinder("Pressed_Spun_PHC_Pile", 0.26, 11.8, (lx, 0.0, -3.2), col, phc_mat, 28)
    _attach(_add_cylinder("PHC_EndPlate_Flange", 0.275, 0.16, (lx, 0.0, -0.4), col, steel_mat, 28), spun_pile)
    hpile = _add_h_beam("Driven_Steel_HPile_H350", 10.8, 0.36, 0.36, (lx + 3.9, 0.05, -4.6), "Z", col, steel_mat)
    return {"root": root, "clamp_box": clamp_box, "spun_pile": spun_pile, "steel_hpile": hpile}


# ---------------------------------------------------------------------------
# 6. PVD + Sand Blanket + Terraced Surcharge + Mandrel Rig (Ch.2: ch2_bac_tham_gia_tai)
# ---------------------------------------------------------------------------
def build_pvd_rig(
    location: tuple[float, float, float] = (-5.5, 1.1, 0.55),
    collection: bpy.types.Collection | None = None,
    showcase_mode: bool = False,
) -> dict[str, bpy.types.Object]:
    """Build crawler PVD stitcher rig with glazed cabin, vertical box-truss guide mast, sliding mandrel carriage & PVD roll reel feeding drain band."""
    col = collection or get_or_create_collection("PVD_System")
    root = bpy.data.objects.new("PVD_Mandrel_Rig", None)
    root.location = location
    col.objects.link(root)

    yellow_mat = make_material("Mat_RigYellow", (0.78, 0.44, 0.02, 1.0), roughness=0.34, metallic=0.28, style="painted_metal")
    blue_mat = make_material("Mat_TLUBlue", (0.018, 0.11, 0.30, 1.0), roughness=0.36, metallic=0.32, style="painted_metal")
    dark_mat = make_material("Mat_RigDarkFrame", (0.06, 0.07, 0.08, 1.0), roughness=0.45, metallic=0.72, style="painted_metal")
    pvd_tape_mat = make_material("Mat_PVD_Band", (0.05, 0.42, 0.84, 1.0), roughness=0.38, style="painted_metal")
    steel_mat = make_material("Mat_KellySteel", (0.44, 0.48, 0.53, 1.0), roughness=0.26, metallic=0.90, style="raw_steel")

    lx, ly, lz = location
    _build_crawler_tracks("PVDRig", root, (lx - 1.3, ly, lz), track_len=3.8, gauge_y=2.2, track_w=0.62, track_h=0.68, col=col)
    _attach(_add_box("PVDRig_Body", (lx - 1.5, ly + 0.12, lz + 1.35), (2.65, 1.62, 1.08), col, yellow_mat, bevel=0.035), root)
    _attach(_add_box("PVDRig_CW", (lx - 2.85, ly, lz + 1.32), (0.62, 1.98, 0.98), col, dark_mat, bevel=0.035), root)
    _build_glazed_cabin("PVDRig", root, (lx - 0.65, ly - 0.64, lz + 1.65), (1.16, 0.80, 1.36), yellow_mat, dark_mat, col)

    mast_x = lx + 1.1
    mast_y = ly if showcase_mode else ly * 0.2
    _build_lattice_mast(
        "PVDRig_Mast",
        root,
        (mast_x - 0.30, mast_y, lz + 0.25),
        (mast_x - 0.30, mast_y, lz + 11.4),
        half_w=0.22,
        half_d=0.24,
        n_bays=12,
        col=col,
        chord_mat=blue_mat,
        brace_mat=yellow_mat,
        chord_r=0.038,
        brace_r=0.018,
    )
    _attach(_add_strut_between("PVDRig_BoomArm", (lx - 0.55, ly, lz + 1.85), (mast_x - 0.30, mast_y, lz + 6.6), 0.085, col, yellow_mat, 10), root)
    _attach(_add_cylinder("PVD_TopPulley", 0.24, 0.16, (mast_x, mast_y, lz + 11.45), col, dark_mat, 18, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), root)

    reel_xyz = (mast_x - 0.85, mast_y - 0.38, lz + 1.85)
    _attach(_add_cylinder("PVD_Drain_Roll_Reel", 0.62, 0.28, reel_xyz, col, pvd_tape_mat, 28, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), root)
    _attach(_add_cylinder("PVD_Reel_Hub", 0.22, 0.34, reel_xyz, col, steel_mat, 16, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), root)
    _attach(_add_strut_between("PVD_FeedRibbonUp", (reel_xyz[0], reel_xyz[1], reel_xyz[2] + 0.5), (mast_x - 0.15, mast_y, lz + 11.45), 0.045, col, pvd_tape_mat, 6), root)

    mandrel_y = mast_y if showcase_mode else 0.06
    mandrel_z = lz + (5.2 if showcase_mode else 2.8)
    mandrel = _attach(_add_box("PVD_Steel_Mandrel", (mast_x, mandrel_y, mandrel_z), (0.14, 0.08, 10.2), col, steel_mat, bevel=0.008), root)
    _attach(_add_box("PVD_DriveSledge", (mast_x - 0.14, mandrel_y, lz + 7.2), (0.58, 0.56, 0.85), col, blue_mat, bevel=0.02), root)
    if showcase_mode:
        _attach(_add_box("PVD_AnchorPlateShoe", (mast_x, mandrel_y, lz + 0.04), (0.28, 0.22, 0.08), col, dark_mat, bevel=0.01), root)
    return {"root": root, "mandrel": mandrel}


def generate_vertical_drain_grid(
    rows: int = 3,
    cols: int = 6,
    spacing_m: float = 1.45,
    drain_length_m: float = 8.2,
    collection: bpy.types.Collection | None = None,
) -> list[bpy.types.Object]:
    """Generate PVD vertical drain grid, geotextile separator, sand blanket, collector pipes, terraced surcharge & settlement plates."""
    col = collection or get_or_create_collection("PVD_System")
    pvd_mat = make_material("Mat_PVD_Band", (0.05, 0.38, 0.78, 1.0), roughness=0.42, style="painted_metal")
    geo_mat = make_material("Mat_Geotextile_White", (0.62, 0.64, 0.66, 1.0), roughness=0.88, style="concrete")
    sand_mat = make_material("Mat_Sand_Blanket", (0.48, 0.36, 0.16, 1.0), roughness=0.90, style="soil_sand")
    surcharge_mat = make_material("Mat_Surcharge_Embankment", (0.30, 0.18, 0.09, 1.0), roughness=0.88, style="soil_clay")
    pipe_mat = make_material("Mat_Collector_Pipe", (0.04, 0.28, 0.55, 1.0), roughness=0.35, style="painted_metal")
    plate_mat = make_material("Mat_Settlement_Gauge", (0.78, 0.16, 0.04, 1.0), roughness=0.35, metallic=0.4, style="painted_metal")

    objs: list[bpy.types.Object] = []
    start_x = -((cols - 1) * spacing_m) * 0.5 + 0.8
    start_y = 0.00  # Flush with/proud of front cutaway plane Y=0.02 so front PVD strips remain visible
    for r in range(rows):
        for c in range(cols):
            px = start_x + c * spacing_m
            py = start_y + r * spacing_m
            strip = _add_box(
                f"PVD_{r}_{c}",
                (px, py, -drain_length_m * 0.5 + 0.42),
                (0.16, 0.08 if r == 0 else 0.045, drain_length_m),
                col,
                pvd_mat,
                bevel=0.004,
            )
            objs.append(strip)

    span_w = cols * spacing_m + 3.0
    span_d = rows * spacing_m + 3.2
    cy_mid = 2.4

    # Geotextile sheet + Sand drainage blanket + Perforated collector drain pipes
    geotex = _add_box("PVD_Geotextile_Sheet", (0.8, cy_mid, 0.03), (span_w + 0.4, span_d + 0.2, 0.05), col, geo_mat, bevel=0.0)
    objs.append(geotex)

    for px_p in (-1.2, 1.6, 4.2):
        cpipe = _add_cylinder("PVD_Collector_Pipe", 0.09, span_d - 0.4, (px_p, cy_mid, 0.32), col, pipe_mat, 16, rotation_rad=(math.pi * 0.5, 0.0, 0.0))
        objs.append(cpipe)

    # Settlement plates & standpipes on top of embankment
    surcharge_root = bpy.data.objects.new("PVD_Surcharge_Assembly", None)
    surcharge_root.location = (0.8, cy_mid, 0.58)
    col.objects.link(surcharge_root)

    tier1 = _add_trapezoid_prism("Surcharge_Tier1", span_w - 0.8, span_w - 3.2, span_d - 0.6, 1.25, (0.8, cy_mid, 0.58), col, surcharge_mat)
    tier2 = _add_trapezoid_prism("Surcharge_Tier2", span_w - 3.6, span_w - 5.8, span_d - 1.6, 1.15, (0.8, cy_mid, 1.83), col, surcharge_mat)
    _attach(tier1, surcharge_root)
    _attach(tier2, surcharge_root)

    for sp_x in (-1.0, 2.4):
        rod = _add_cylinder(f"Settlement_Rod_{int(sp_x*10)}", 0.035, 3.2, (sp_x, 0.45, 2.1), col, plate_mat, 12)
        plate = _add_box(f"Settlement_BasePlate_{int(sp_x*10)}", (sp_x, 0.45, 0.62), (0.55, 0.55, 0.05), col, plate_mat, bevel=0.005)
        target = _add_box(f"Settlement_Target_{int(sp_x*10)}", (sp_x, 0.45, 3.65), (0.26, 0.06, 0.26), col, plate_mat, bevel=0.005)
        _attach(rod, surcharge_root)
        _attach(plate, surcharge_root)
        _attach(target, surcharge_root)

    blanket = _add_trapezoid_prism("PVD_Sand_Drainage_Blanket", span_w + 0.6, span_w - 0.4, span_d, 0.56, (0.8, cy_mid, 0.04), col, sand_mat)

    # Keep return order [pvd_strips..., blanket, surcharge_root] 100% compatible with build_scene.py!
    objs.extend([blanket, surcharge_root])
    return objs


# ---------------------------------------------------------------------------
# 7. Grout Curtain, DSM vs Jet Grouting, & Dam Seepage (Ch.2 & Ch.3)
# ---------------------------------------------------------------------------
def generate_grout_curtain(
    n_columns: int = 8,
    diameter_m: float = 0.85,
    spacing_m: float = 0.66,
    length_m: float = 10.5,
    mode: str = "grout",
    center_x: float = 0.0,
    top_z: float = 0.0,
    collection: bpy.types.Collection | None = None,
) -> list[bpy.types.Object]:
    """Generate overlapping primary & secondary grout curtain or soil-cement DSM columns."""
    col = collection or get_or_create_collection("Grout_Or_DSM_Columns")
    pri_color = (0.14, 0.36, 0.28, 1.0) if mode == "grout" else (0.28, 0.32, 0.30, 1.0)
    sec_color = (0.20, 0.44, 0.34, 1.0) if mode == "grout" else (0.34, 0.37, 0.35, 1.0)
    mat_pri = make_material(f"Mat_{mode}_Col_Primary", pri_color, roughness=0.74, style="concrete")
    mat_sec = make_material(f"Mat_{mode}_Col_Secondary", sec_color, roughness=0.72, style="concrete")

    objs: list[bpy.types.Object] = []
    start_x = center_x - ((n_columns - 1) * spacing_m) * 0.5
    for i in range(n_columns):
        cx = start_x + i * spacing_m
        cmat = mat_pri if i % 2 == 0 else mat_sec
        col_len = length_m if i % 2 == 0 else length_m * 0.94
        cyl = _add_cylinder(
            f"Column_{mode}_{i+1}",
            diameter_m * 0.5,
            col_len,
            (cx, 0.06, top_z - col_len * 0.5),
            col,
            cmat,
            24,
        )
        objs.append(cyl)
    return objs


def build_grout_station(
    location: tuple[float, float, float] = (0.0, 4.2, 0.0),
    hose_targets: list[tuple[float, float, float]] | None = None,
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Build cement silo, twin high-shear grout mixer tanks, high-pressure pump skid & delivery hoses."""
    col = collection or get_or_create_collection("Grout_Station")
    root = bpy.data.objects.new("Grout_Mixing_Pump_Station", None)
    root.location = location
    col.objects.link(root)

    silo_mat = make_material("Mat_CementSilo", (0.52, 0.55, 0.58, 1.0), roughness=0.38, metallic=0.45, style="painted_metal")
    blue_mat = make_material("Mat_TLUBlue", (0.018, 0.11, 0.30, 1.0), roughness=0.36, metallic=0.32, style="painted_metal")
    orange_mat = make_material("Mat_PumpOrange", (0.76, 0.26, 0.02, 1.0), roughness=0.36, metallic=0.30, style="painted_metal")
    dark_mat = make_material("Mat_RigDarkFrame", (0.06, 0.07, 0.08, 1.0), roughness=0.50, metallic=0.70, style="painted_metal")

    lx, ly, lz = location
    # Vertical cement silo on 4 legs
    sx = lx - 1.8
    _attach(_add_cylinder("Grout_CementSilo_Body", 0.95, 3.8, (sx, ly, lz + 3.6), col, silo_mat, 24), root)
    _attach(_add_cone("Grout_CementSilo_Cone", 0.95, 0.22, 1.1, (sx, ly, lz + 1.15), col, silo_mat, 24, rotation_rad=(math.pi, 0.0, 0.0)), root)
    for ang in (0.4, 1.9, 3.5, 5.1):
        leg_x = sx + 0.78 * math.cos(ang)
        leg_y = ly + 0.78 * math.sin(ang)
        _attach(_add_strut_between(f"Silo_Leg_{int(ang*10)}", (leg_x, leg_y, lz), (leg_x, leg_y, lz + 1.8), 0.055, col, dark_mat, 8), root)

    # Twin mixer/agitator tanks + high-pressure pump skid
    _attach(_add_box("Grout_SkidFrame", (lx + 0.85, ly - 0.3, lz + 0.12), (3.2, 1.8, 0.22), col, dark_mat, bevel=0.02), root)
    for ti, tx in enumerate((0.1, 1.25)):
        _attach(_add_cylinder(f"Grout_MixerTank_{ti+1}", 0.52, 1.45, (lx + tx, ly - 0.25, lz + 0.95), col, blue_mat, 20), root)
        _attach(_add_box(f"Grout_AgitatorMotor_{ti+1}", (lx + tx, ly - 0.25, lz + 1.78), (0.35, 0.35, 0.28), col, orange_mat, bevel=0.015), root)
    _attach(_add_box("Grout_HighPressurePump", (lx + 2.05, ly - 0.35, lz + 0.65), (0.95, 0.85, 0.85), col, orange_mat, bevel=0.025), root)

    for hi, h_tgt in enumerate(hose_targets or []):
        _attach(_add_strut_between(f"Grout_Hose_{hi+1}", (lx + 2.1, ly - 0.7, lz + 0.45), h_tgt, 0.042, col, orange_mat, 8), root)
    return root


def build_dsm_rig(
    location: tuple[float, float, float] = (-3.6, 0.4, 0.0),
    collection: bpy.types.Collection | None = None,
    showcase_mode: bool = False,
) -> dict[str, bpy.types.Object]:
    """Build twin-shaft Deep Soil Mixing (CDM) rig with glazed cabin, dual-motor planetary gearbox & helical staggered mixing paddles."""
    col = collection or get_or_create_collection("DSM_Jet_Equipment")
    root = bpy.data.objects.new("Twin_Shaft_DSM_Rig", None)
    root.location = location
    col.objects.link(root)

    yellow_mat = make_material("Mat_RigYellow", (0.78, 0.44, 0.02, 1.0), roughness=0.34, metallic=0.28, style="painted_metal")
    blue_mat = make_material("Mat_TLUBlue", (0.018, 0.11, 0.30, 1.0), roughness=0.36, metallic=0.32, style="painted_metal")
    dark_mat = make_material("Mat_RigDarkFrame", (0.06, 0.07, 0.08, 1.0), roughness=0.45, metallic=0.72, style="painted_metal")
    steel_mat = make_material("Mat_KellySteel", (0.44, 0.48, 0.53, 1.0), roughness=0.26, metallic=0.90, style="raw_steel")

    lx, ly, lz = location
    _build_crawler_tracks("DSMRig", root, (lx - 1.5, ly, lz), track_len=4.0, gauge_y=2.25, track_w=0.64, track_h=0.70, col=col)
    _attach(_add_box("DSM_Body", (lx - 1.72, ly + 0.14, lz + 1.46), (2.75, 1.65, 1.15), col, yellow_mat, bevel=0.035), root)
    _attach(_add_box("DSM_CW", (lx - 3.12, ly, lz + 1.44), (0.68, 2.08, 1.05), col, dark_mat, bevel=0.04), root)
    _build_glazed_cabin("DSMRig", root, (lx - 0.80, ly - 0.64, lz + 1.72), (1.16, 0.82, 1.38), yellow_mat, dark_mat, col)

    mast_x = lx + 1.1
    mast_y = ly if showcase_mode else ly * 0.25
    _build_lattice_mast(
        "DSM_LeaderMast",
        root,
        (mast_x - 0.48, mast_y, lz + 0.2),
        (mast_x - 0.48, mast_y, lz + 11.4),
        half_w=0.26,
        half_d=0.28,
        n_bays=12,
        col=col,
        chord_mat=yellow_mat,
        brace_mat=blue_mat,
        chord_r=0.042,
        brace_r=0.02,
    )
    _attach(_add_strut_between("DSM_StayL", (lx - 1.5, ly - 0.4, lz + 2.05), (mast_x - 0.5, mast_y - 0.15, lz + 9.0), 0.048, col, steel_mat, 8), root)
    _attach(_add_strut_between("DSM_StayR", (lx - 1.5, ly + 0.4, lz + 2.05), (mast_x - 0.5, mast_y + 0.15, lz + 9.0), 0.048, col, steel_mat, 8), root)

    # Dual-motor planetary gearbox + 2 counter-rotating shafts + pitched mixing paddles + slurry swivel hoses
    mix_y = mast_y if showcase_mode else 0.04
    head_z = lz + (6.8 if showcase_mode else 5.4)
    shaft_head = _attach(_add_box("DSM_TwinGearHead", (mast_x, mix_y, head_z), (1.38, 0.72, 0.86), col, blue_mat, bevel=0.03), root)
    for si, sx_off in enumerate((-0.34, 0.34)):
        _attach(_add_cylinder(f"DSM_DriveMotor_{si+1}", 0.20, 0.58, (mast_x + sx_off, mix_y, head_z + 0.65), col, yellow_mat, 16), shaft_head)
        sh_len = 6.2 if showcase_mode else 10.6
        sh_cz = lz + 3.4 if showcase_mode else lz + 0.2
        sh = _add_cylinder(f"DSM_Shaft_{si+1}", 0.09, sh_len, (mast_x + sx_off, mix_y, sh_cz), col, steel_mat, 14)
        _attach(sh, shaft_head)
        _attach(_add_strut_between(f"DSM_SlurryHose_{si+1}", (lx - 1.0, ly + (si - 0.5) * 0.4, lz + 2.0), (mast_x + sx_off, mix_y, head_z + 0.55), 0.038, col, dark_mat, 8), root)
        for p_tier in range(6):
            pz = (lz + 0.38 if showcase_mode else lz - 4.8) + p_tier * 0.42
            paddle = _add_box(
                f"DSM_MixingPaddle_{si}_{p_tier}",
                (mast_x + sx_off, mix_y, pz),
                (0.76, 0.12, 0.065),
                col,
                yellow_mat,
                rotation_rad=(0.24, 0.0, p_tier * 0.65 + si * 0.8),
                bevel=0.006,
            )
            _attach(paddle, sh)
    if showcase_mode:
        _attach(_add_box("DSM_GuidePadShoe", (mast_x, mix_y, lz + 0.12), (1.6, 0.95, 0.24), col, dark_mat, bevel=0.015), root)

    return {"root": root, "shaft_head": shaft_head}


def build_jet_grout_rig(
    location: tuple[float, float, float] = (3.4, 0.4, 0.0),
    collection: bpy.types.Collection | None = None,
    showcase_mode: bool = False,
) -> dict[str, bpy.types.Object]:
    """Build compact tracked hydraulic Jet Grouting drill rig with glazed control console, outrigger jacks, triple-fluid rotary swivel & soilcrete columns."""
    col = collection or get_or_create_collection("DSM_Jet_Equipment")
    root = bpy.data.objects.new("Jet_Grouting_Rig", None)
    root.location = location
    col.objects.link(root)

    orange_mat = make_material("Mat_JetOrange", (0.78, 0.26, 0.02, 1.0), roughness=0.34, metallic=0.28, style="painted_metal")
    blue_mat = make_material("Mat_TLUBlue", (0.018, 0.11, 0.30, 1.0), roughness=0.36, metallic=0.32, style="painted_metal")
    dark_mat = make_material("Mat_RigDarkFrame", (0.06, 0.07, 0.08, 1.0), roughness=0.45, metallic=0.72, style="painted_metal")
    steel_mat = make_material("Mat_KellySteel", (0.44, 0.48, 0.53, 1.0), roughness=0.24, metallic=0.90, style="raw_steel")
    chrome_mat = make_material("Mat_HydraulicChrome", (0.76, 0.79, 0.82, 1.0), roughness=0.12, metallic=0.96, style="raw_steel")
    jet_spray_mat = make_material(
        "Mat_HighPressure_JetSpray",
        (0.75, 0.92, 0.98, 0.72),
        roughness=0.15,
        emission=(0.35, 0.82, 0.98, 1.0),
        emission_strength=1.4,
        style="plain",
    )
    jet_col_mat = make_material("Mat_JetSoilcrete", (0.24, 0.34, 0.36, 1.0), roughness=0.74, style="concrete")

    lx, ly, lz = location
    _build_crawler_tracks("JetRig", root, (lx + 1.15, ly, lz), track_len=3.2, gauge_y=1.85, track_w=0.52, track_h=0.58, col=col)
    _attach(_add_box("JetRig_Deck", (lx + 1.15, ly, lz + 0.72), (2.5, 1.72, 0.18), col, dark_mat, bevel=0.02), root)
    _attach(_add_box("JetRig_PowerPack", (lx + 1.32, ly + 0.10, lz + 1.24), (2.05, 1.42, 0.96), col, orange_mat, bevel=0.035), root)
    _attach(_add_cylinder("JetRig_Exhaust", 0.065, 0.65, (lx + 1.85, ly + 0.45, lz + 1.95), col, steel_mat, 12), root)
    _attach(_add_box("JetRig_ControlConsole", (lx + 0.45, ly - 0.78, lz + 1.28), (0.68, 0.48, 0.92), col, dark_mat, bevel=0.02), root)
    # 4 vertical hydraulic leveling outrigger jacks grounded firmly at lz!
    for jx in (lx + 0.15, lx + 2.15):
        for jy in (ly - 0.75, ly + 0.75):
            _attach(_add_cylinder(f"JetRig_Outrigger_{int(jx*10)}_{int(jy*10)}", 0.075, 0.72, (jx, jy, lz + 0.40), col, chrome_mat, 12), root)
            _attach(_add_cylinder(f"JetRig_Pad_{int(jx*10)}_{int(jy*10)}", 0.16, 0.08, (jx, jy, lz + 0.04), col, dark_mat, 14), root)

    hole_x = lx - 0.65
    hole_y = ly if showcase_mode else 0.0
    # Box/truss feed mast + knuckle boom + dual luffing cylinder
    _build_lattice_mast("JetRig_Mast", root, (hole_x + 0.28, hole_y, lz + 0.15), (hole_x + 0.28, hole_y, lz + 8.6), half_w=0.18, half_d=0.18, n_bays=10, col=col, chord_mat=orange_mat, brace_mat=dark_mat, chord_r=0.032, brace_r=0.016)
    _attach(_add_strut_between("JetRig_BoomArm", (lx + 0.65, ly, lz + 1.45), (hole_x + 0.28, hole_y, lz + 3.6), 0.11, col, dark_mat, 10), root)
    _add_hydraulic_cylinder("JetRig_MastLift", (lx + 0.45, ly, lz + 0.95), (hole_x + 0.28, hole_y, lz + 2.8), 0.07, orange_mat, chrome_mat, root, col)

    # Top-drive rotary head + triple-fluid high-pressure swivel + braided delivery hoses
    _attach(_add_box("JetRig_TopDriveHead", (hole_x + 0.05, hole_y, lz + 4.4), (0.62, 0.56, 0.68), col, blue_mat, bevel=0.025), root)
    _attach(_add_cylinder("JetRig_TripleSwivel", 0.14, 0.45, (hole_x, hole_y, lz + 5.15), col, chrome_mat, 16), root)
    _attach(_add_strut_between("JetRig_GroutHose", (lx + 1.4, ly, lz + 1.7), (hole_x, hole_y, lz + 5.25), 0.04, col, orange_mat, 8), root)
    _attach(_add_strut_between("JetRig_AirWaterHose", (lx + 1.6, ly + 0.25, lz + 1.7), (hole_x, hole_y, lz + 5.05), 0.035, col, blue_mat, 8), root)

    if showcase_mode:
        # Cleanly grounded on studio pedestal (lz=0): drill monitor + triple nozzle + cutaway sample core!
        drill_rod = _attach(_add_cylinder("Jet_DrillString", 0.075, 5.2, (hole_x, hole_y, lz + 2.65), col, steel_mat, 16), root)
        _attach(_add_cylinder("Jet_GroundBoreGuide", 0.34, 0.18, (hole_x, hole_y, lz + 0.09), col, dark_mat, 22), root)
        for side_s, ang_y in ((-1, -math.pi * 0.5), (1, math.pi * 0.5)):
            spray = _add_cone(f"Jet_RadialSpray_{side_s}", 0.22, 0.025, 0.72, (hole_x + side_s * 0.40, hole_y, lz + 0.72), col, jet_spray_mat, 18, rotation_rad=(0.0, ang_y, 0.0))
            _attach(spray, drill_rod)
        sample_core = _add_cylinder("JetCol_CoreSample_TripleFluid", 0.55, 1.35, (hole_x - 1.55, hole_y, lz + 0.675), col, jet_col_mat, 28)
        return {"root": root, "drill_rod": drill_rod, "columns": [sample_core]}

    drill_rod = _attach(_add_cylinder("Jet_DrillString", 0.075, 11.2, (hole_x, 0.00, lz - 0.4), col, steel_mat, 14), root)
    for side_s, ang_y in ((-1, -math.pi * 0.5), (1, math.pi * 0.5)):
        spray = _add_cone(
            f"Jet_RadialSpray_{side_s}",
            0.34,
            0.03,
            0.95,
            (hole_x + side_s * 0.52, 0.02, -5.6),
            col,
            jet_spray_mat,
            18,
            rotation_rad=(0.0, ang_y, 0.0),
        )
        _attach(spray, drill_rod)

    jet_cols = [
        _add_cylinder("JetCol_SingleFluid_S", 0.42, 8.5, (hole_x - 1.35, 0.06, -4.6), col, jet_col_mat, 24),
        _add_cylinder("JetCol_DoubleFluid_D", 0.68, 5.2, (hole_x, 0.06, -7.2), col, jet_col_mat, 26),
        _add_cylinder("JetCol_TripleFluid_T", 0.92, 8.5, (hole_x + 1.65, 0.06, -4.6), col, jet_col_mat, 28),
    ]
    return {"root": root, "drill_rod": drill_rod, "columns": jet_cols}


# ---------------------------------------------------------------------------
# 8. Dam Seepage, Sleeve Pipe (Ống măng séc) & Flow Arrows (Ch.3: ch3_khoan_phut_man_chong_tham)
# ---------------------------------------------------------------------------
def build_gravity_dam(
    center_x: float = -0.4,
    collection: bpy.types.Collection | None = None,
) -> list[bpy.types.Object]:
    """Build concrete gravity dam cross-section with upstream reservoir water, spillway face, internal grouting gallery & reaction cap."""
    col = collection or get_or_create_collection("Hydraulic_Dam_Structure")
    dam_mat = make_material("Mat_DamConcrete", (0.32, 0.34, 0.36, 1.0), roughness=0.76, style="concrete")
    cap_mat = make_material("Mat_ReactionSlab", (0.24, 0.26, 0.28, 1.0), roughness=0.80, style="concrete")
    rail_mat = make_material("Mat_DamRailing", (0.72, 0.42, 0.04, 1.0), roughness=0.35, metallic=0.6, style="painted_metal")
    water_mat = make_material(
        "Mat_ReservoirWater",
        (0.02, 0.28, 0.54, 0.56),
        roughness=0.06,
        transmission=0.76,
        style="water",
    )
    gallery_mat = make_material("Mat_GalleryInterior", (0.08, 0.09, 0.11, 1.0), roughness=0.85, style="concrete")

    # Build extruded 2D concrete gravity dam profile in X-Z across Y in [0.12, 6.8]
    mesh = bpy.data.meshes.new("Concrete_Gravity_Dam_Mesh")
    bm = bmesh.new()
    prof_xz = [
        (center_x - 1.6, 0.0),    # Upstream heel
        (center_x - 1.6, 4.6),    # Upstream vertical face to crest
        (center_x + 0.1, 4.6),    # Crest road width
        (center_x + 0.8, 4.1),    # Spillway ogee upper curve
        (center_x + 3.8, 0.85),   # Downstream chute slope
        (center_x + 5.6, 0.55),   # Downstream toe apron
        (center_x + 5.6, 0.0),    # Toe base
    ]
    y0, y1 = 0.12, 6.8
    front_v = [bm.verts.new((x, y0, z)) for x, z in prof_xz]
    back_v = [bm.verts.new((x, y1, z)) for x, z in prof_xz]
    n = len(prof_xz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front_v[i], front_v[j], back_v[j], back_v[i]))
    bm.faces.new(tuple(reversed(front_v)))
    bm.faces.new(tuple(back_v))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    dam_obj = bpy.data.objects.new("Concrete_Gravity_Dam", mesh)
    _link_obj(dam_obj, col, dam_mat, bevel_width=0.035)

    # Internal Inspection & Grouting Gallery recess on front cutaway face + Concrete Reaction Cap Slab
    gallery = _add_box("Dam_Grouting_Gallery", (center_x - 0.75, 0.22, 0.95), (1.05, 0.32, 1.45), col, gallery_mat, bevel=0.02)
    cap_slab = _add_box("Concrete_Reaction_Cap_TangPhanAp", (center_x - 0.75, 2.8, -0.32), (3.6, 5.5, 0.65), col, cap_mat, bevel=0.02)

    # Crest parapet handrail posts
    objs = [dam_obj, gallery, cap_slab]
    for ry in (0.3, 2.2, 4.1, 6.0):
        objs.append(_add_box(f"Dam_CrestPost_{int(ry*10)}", (center_x - 1.5, ry, 4.95), (0.10, 0.10, 0.7), col, rail_mat, bevel=0.005))
    objs.append(_add_box("Dam_CrestRail", (center_x - 1.5, 3.3, 5.28), (0.08, 6.4, 0.08), col, rail_mat, bevel=0.005))

    # Upstream impounded reservoir water body
    res_w = abs(-8.0 - (center_x - 1.62))
    res_cx = (-8.0 + (center_x - 1.62)) * 0.5
    reservoir = _add_box("Upstream_Reservoir_Water", (res_cx, 3.45, 1.92), (res_w, 6.65, 3.84), col, water_mat, bevel=0.0)
    objs.append(reservoir)
    return objs


def build_sleeve_pipe_detail(
    x_pos: float = 3.8,
    top_z: float = 0.0,
    length_m: float = 8.4,
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Build cutaway Tube-à-manchette (Ống măng séc), brittle sheath grout (vữa áo), rubber sleeves & Double Packer (Tampon kép)."""
    col = collection or get_or_create_collection("Sleeve_Pipe_Assembly")
    root = bpy.data.objects.new("SleevePipe_OngMangSec_Detail", None)
    root.location = (x_pos, 0.03, top_z)
    col.objects.link(root)

    sheath_mat = make_material("Mat_SheathGrout_VuaAo", (0.42, 0.36, 0.24, 0.48), roughness=0.75, transmission=0.35, style="slurry")
    pipe_mat = make_material("Mat_SleeveSteelPipe", (0.12, 0.34, 0.68, 1.0), roughness=0.30, metallic=0.78, style="painted_metal")
    rubber_mat = make_material("Mat_RubberManchette", (0.03, 0.03, 0.035, 1.0), roughness=0.75, style="asphalt")
    packer_mat = make_material("Mat_DoublePacker_Red", (0.78, 0.12, 0.04, 1.0), roughness=0.32, metallic=0.45, style="painted_metal")
    plume_mat = make_material("Mat_InjectedGrout_Plume", (0.14, 0.46, 0.34, 0.88), roughness=0.65, style="concrete")

    # Outer sheath grout cylinder + steel sleeve pipe + rubber manchette rings every 0.75m
    _attach(_add_cylinder("Sleeve_SheathGrout", 0.24, length_m, (x_pos, 0.03, top_z - length_m * 0.5), col, sheath_mat, 22), root)
    _attach(_add_cylinder("Sleeve_SteelTube", 0.095, length_m + 0.7, (x_pos, 0.03, top_z - length_m * 0.5 + 0.35), col, pipe_mat, 18), root)

    n_rings = int(length_m / 0.75)
    for ri in range(1, n_rings):
        rz = top_z - ri * 0.75
        _attach(_add_cylinder(f"Manchette_RubberValve_{ri}", 0.118, 0.14, (x_pos, 0.03, rz), col, rubber_mat, 18), root)

    # Double Packer (Tampon kép) isolating stage at Z = -4.5m + expanding grout bulb!
    for pz_off in (-0.36, 0.36):
        _attach(_add_cylinder(f"DoublePacker_Seal_{int(pz_off*100)}", 0.145, 0.20, (x_pos, 0.01, -4.5 + pz_off), col, packer_mat, 18), root)
    for b_idx, bz in enumerate((-4.5, -5.25, -6.0)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.58 - b_idx * 0.06, location=(x_pos, 0.04, bz))
        bulb = bpy.context.active_object
        bulb.name = f"Sleeve_GroutBulb_{b_idx+1}"
        bulb.scale = (1.25, 0.65, 0.58)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        _link_obj(bulb, col, plume_mat)
        _attach(bulb, root)

    return root


def build_3d_arrows(
    arrow_specs: list[tuple[tuple[float, float, float], tuple[float, float, float]]],
    color: tuple[float, float, float, float] = (0.05, 0.62, 0.96, 1.0),
    shaft_radius: float = 0.065,
    prefix: str = "FlowArrow",
    collection: bpy.types.Collection | None = None,
) -> list[bpy.types.Object]:
    """Create crisp 3D engineering vector arrows (seepage streamlines or load transfer arrows)."""
    col = collection or get_or_create_collection("Engineering_Vectors")
    mat = make_material(
        f"Mat_{prefix}",
        color,
        roughness=0.28,
        emission=(color[0] * 0.6, color[1] * 0.6, color[2] * 0.6, 1.0),
        emission_strength=0.45,
        style="plain",
    )
    objs: list[bpy.types.Object] = []
    for idx, (p1, p2) in enumerate(arrow_specs):
        dx, dy, dz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        if dist < 0.12:
            continue
        ux, uy, uz = dx / dist, dy / dist, dz / dist
        head_len = min(0.42, dist * 0.34)
        p_neck = (p2[0] - ux * head_len, p2[1] - uy * head_len, p2[2] - uz * head_len)
        shaft = _add_strut_between(f"{prefix}_Shaft_{idx+1}", p1, p_neck, shaft_radius, col, mat, 12)
        phi = math.atan2(dy, dx)
        theta = math.acos(max(-1.0, min(1.0, uz)))
        head_mid = (p_neck[0] + ux * head_len * 0.5, p_neck[1] + uy * head_len * 0.5, p_neck[2] + uz * head_len * 0.5)
        head = _add_cone(
            f"{prefix}_Head_{idx+1}",
            shaft_radius * 2.4,
            0.005,
            head_len,
            head_mid,
            col,
            mat,
            14,
            rotation_rad=(0.0, theta, phi),
        )
        objs.extend([shaft, head])
    return objs


# ---------------------------------------------------------------------------
# 9. Compaction, Soil Cushion & Sand/Bamboo Piles (Ch.2: ch2_dam_nen_coc_cat_tre)
# ---------------------------------------------------------------------------
def build_dynamic_compaction_rig(
    location: tuple[float, float, float] = (-5.4, 1.2, 0.0),
    collection: bpy.types.Collection | None = None,
    showcase_mode: bool = False,
) -> dict[str, bpy.types.Object]:
    """Build heavy dynamic compaction crane dropping a multi-ton faceted steel tamper block + compaction rings."""
    col = collection or get_or_create_collection("Compaction_Methods")
    crane = build_crawler_crane(location=(location[0] - 1.4, location[1] + 1.8, location[2]), boom_tip_offset=(1.6, -1.65, 9.8), collection=col, showcase_mode=showcase_mode)
    steel_mat = make_material("Mat_TamperSteel", (0.20, 0.22, 0.26, 1.0), roughness=0.35, metallic=0.88, style="raw_steel")
    yellow_mat = make_material("Mat_RigYellow", (0.78, 0.44, 0.02, 1.0), roughness=0.34, metallic=0.28, style="painted_metal")
    wave_mat = make_material("Mat_CompactionBulb", (0.88, 0.44, 0.04, 1.0), roughness=0.35, emission=(0.75, 0.35, 0.02, 1.0), emission_strength=0.5, style="plain")
    crater_mat = make_material("Mat_CompactedCrater", (0.20, 0.12, 0.06, 1.0), roughness=0.88, style="soil_clay")

    drop_x = location[0] + 0.2
    drop_y = location[1] + 0.15 if showcase_mode else 0.15
    lz = location[2]
    t_z = lz + (0.65 if showcase_mode else 4.2)
    tamper = _add_cylinder("Dynamic_Tamper_15T", 0.84, 0.98, (drop_x, drop_y, t_z), col, steel_mat, vertices=8, bevel=0.05)
    _attach(_add_cylinder("Dynamic_Tamper_Band", 0.87, 0.18, (drop_x, drop_y, t_z), col, yellow_mat, vertices=8), tamper)
    _attach(_add_cylinder("Dynamic_Tamper_Shackle", 0.16, 0.32, (drop_x, drop_y, t_z + 0.62), col, steel_mat, vertices=12), tamper)

    if showcase_mode:
        pad = _add_cylinder("Compaction_ImpactPad", 1.15, 0.14, (drop_x, drop_y, lz + 0.07), col, crater_mat, vertices=20)
        return {"crane": crane["root"], "tamper": tamper, "crater": pad, "waves": []}

    crater = _add_cylinder("Impact_Crater_Print", 0.95, 0.35, (drop_x, 0.15, -0.12), col, crater_mat, vertices=16)
    waves: list[bpy.types.Object] = []
    for wi, (wr, wz) in enumerate(((1.25, -1.5), (1.85, -3.1), (2.35, -4.8))):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=wr,
            minor_radius=0.045,
            major_segments=28,
            minor_segments=8,
            location=(drop_x, 0.03, wz),
            rotation=(math.pi * 0.5, 0.0, 0.0),
        )
        ring = bpy.context.active_object
        ring.name = f"Compaction_WaveBulb_{wi+1}"
        _link_obj(ring, col, wave_mat)
        waves.append(ring)

    return {"crane": crane["root"], "tamper": tamper, "crater": crater, "waves": waves}


def build_vibratory_roller(
    location: tuple[float, float, float] = (0.0, 0.9, 0.0),
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Build articulated single-drum vibratory soil compactor (Hamm/Bomag style) with lugged wheels, central articulated steering rams, sculpted hood & glazed ROPS cab flush at lz."""
    col = collection or get_or_create_collection("Compaction_Methods")
    root = bpy.data.objects.new("Vibratory_Drum_Roller", None)
    root.location = location
    col.objects.link(root)

    yellow_mat = make_material("Mat_RigYellow", (0.78, 0.44, 0.02, 1.0), roughness=0.32, metallic=0.28, style="painted_metal")
    drum_mat = make_material("Mat_RollerDrumSteel", (0.48, 0.52, 0.56, 1.0), roughness=0.24, metallic=0.90, style="raw_steel")
    dark_mat = make_material("Mat_RigDarkFrame", (0.06, 0.07, 0.08, 1.0), roughness=0.45, metallic=0.72, style="painted_metal")
    tire_mat = make_material("Mat_RubberTire", (0.03, 0.032, 0.035, 1.0), roughness=0.82, style="asphalt")
    chrome_mat = make_material("Mat_HydraulicChrome", (0.76, 0.79, 0.82, 1.0), roughness=0.12, metallic=0.96, style="raw_steel")

    lx, ly, lz = location
    drum_r = 0.72
    tire_r = 0.68

    # 1. Heavy steel smooth vibratory front drum + bolted eccentric hubs + articulated C-yoke + front/rear scrapers
    _attach(_add_cylinder("Roller_SteelDrum", drum_r, 2.02, (lx - 1.25, ly, lz + drum_r), col, drum_mat, 36, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), root)
    _attach(_add_cylinder("Roller_DrumRimStripL", drum_r * 0.72, 2.08, (lx - 1.25, ly, lz + drum_r), col, yellow_mat, 24, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), root)
    _attach(_add_cylinder("Roller_EccentricCap", 0.28, 2.18, (lx - 1.25, ly, lz + drum_r), col, dark_mat, 18, rotation_rad=(math.pi * 0.5, 0.0, 0.0)), root)
    for sy in (-1.08, 1.08):
        _attach(_add_box(f"Roller_ForkSide_{int(sy*10)}", (lx - 0.92, ly + sy, lz + drum_r + 0.04), (1.35, 0.14, 0.42), col, yellow_mat, bevel=0.02), root)
    _attach(_add_box("Roller_FrontCrossYoke", (lx - 0.34, ly, lz + drum_r + 0.14), (0.42, 2.28, 0.36), col, yellow_mat, bevel=0.025), root)
    for sx_sc in (-2.02, -0.48):
        _attach(_add_box(f"Roller_Scraper_{int(sx_sc*10)}", (lx + sx_sc, ly, lz + 0.48), (0.10, 2.06, 0.16), col, dark_mat, bevel=0.01), root)

    # 2. Central articulated steering hinge + twin hydraulic steering rams
    _attach(_add_cylinder("Roller_ArticPivot", 0.20, 0.62, (lx - 0.02, ly, lz + 0.88), col, dark_mat, 18), root)
    for sy in (-0.36, 0.36):
        _add_hydraulic_cylinder(f"Roller_SteerCyl_{int(sy*10)}", (lx - 0.36, ly + sy, lz + 0.82), (lx + 0.34, ly + sy * 0.85, lz + 0.82), 0.055, dark_mat, chrome_mat, root, col)

    # 3. Rear tractor chassis, sculpted sloped engine hood, grille, exhaust & lugged tractor wheels
    _attach(_add_box("Roller_RearChassis", (lx + 0.95, ly, lz + 0.82), (1.88, 1.18, 0.44), col, dark_mat, bevel=0.025), root)
    _attach(_add_box("Roller_EngineBay", (lx + 1.18, ly, lz + 1.38), (1.42, 1.44, 0.86), col, yellow_mat, bevel=0.06), root)
    _attach(_add_box("Roller_SlopedHoodCap", (lx + 1.24, ly, lz + 1.84), (1.28, 1.32, 0.18), col, dark_mat, rotation_rad=(0.0, 0.12, 0.0), bevel=0.02), root)
    _attach(_add_box("Roller_RearGrille", (lx + 1.90, ly, lz + 1.38), (0.06, 1.15, 0.65), col, dark_mat, bevel=0.01), root)
    _attach(_add_cylinder("Roller_ExhaustStack", 0.065, 0.72, (lx + 1.05, ly + 0.48, lz + 2.15), col, drum_mat, 12), root)
    for sy in (-0.82, 0.82):
        _add_lugged_wheel(f"Roller_Wheel_{int(sy*10)}", (lx + 1.15, ly + sy, lz + tire_r), tire_r, 0.48, col, tire_mat, yellow_mat, dark_mat, root, n_lugs=12)
        _attach(_add_box(f"Roller_Mudguard_{int(sy*10)}", (lx + 1.15, ly + sy, lz + 1.42), (0.95, 0.50, 0.08), col, dark_mat, bevel=0.01), root)

    # 4. Glazed ROPS cabin + operator seat + steering wheel (faces front drum -X)
    _build_glazed_cabin("Roller", root, (lx + 0.24, ly, lz + 2.15), (1.08, 1.36, 1.38), yellow_mat, dark_mat, col)
    return root


def build_sand_bamboo_piles(
    center_x: float = 5.2,
    water_table_z: float = -2.0,
    include_sand: bool = True,
    include_bamboo: bool = True,
    collection: bpy.types.Collection | None = None,
) -> list[bpy.types.Object]:
    """Build compacted Sand Piles (Cọc cát) + submerged Bamboo/Melaleuca Pile grid (Cọc tre/tràm) strictly below water table."""
    col = collection or get_or_create_collection("Compaction_Methods")
    sand_pile_mat = make_material("Mat_Compacted_SandPile", (0.54, 0.40, 0.17, 1.0), roughness=0.88, style="soil_sand")
    bamboo_mat = make_material("Mat_Submerged_BambooPile", (0.26, 0.24, 0.09, 1.0), roughness=0.72, style="soil_clay")
    conc_mat = make_material("Mat_FootingConcrete", (0.30, 0.32, 0.34, 1.0), roughness=0.76, style="concrete")
    steel_mat = make_material("Mat_SandCasingSteel", (0.68, 0.28, 0.04, 1.0), roughness=0.35, metallic=0.82, style="painted_metal")

    objs: list[bpy.types.Object] = []
    if include_sand:
        n_sand = 5 if not include_bamboo else 3
        x_start = center_x - (n_sand - 1) * 0.55 if not include_bamboo else center_x - 1.5
        step = 1.1 if not include_bamboo else 0.95
        for i in range(n_sand):
            sx = x_start + i * step
            objs.append(_add_cylinder(f"Compacted_Sand_Pile_{i+1}", 0.32 if not include_bamboo else 0.28, 8.0, (sx, 0.04, -4.05), col, sand_pile_mat, 20))
        if not include_bamboo:
            # Show sand cushion & steel casing driving hopper above center pile
            objs.append(_add_box("Sand_Cushion_Blanket", (center_x, 1.5, 0.18), (6.5, 3.2, 0.34), col, sand_pile_mat, bevel=0.02))
            objs.append(_add_cylinder("SandPile_SteelCasingPipe", 0.36, 6.2, (center_x + 1.1, 0.04, 1.8), col, steel_mat, 20))

    if include_bamboo:
        bx_center = center_x if not include_sand else center_x + 1.85
        cap_bot = water_table_z - 0.15
        span_x = 3.6 if not include_sand else 2.2
        objs.append(_add_box("Bamboo_Sand_Cushion", (bx_center, 0.8, cap_bot - 0.18), (span_x, 2.0, 0.36), col, sand_pile_mat, bevel=0.015))
        objs.append(_add_box("Bamboo_Supported_Footing", (bx_center, 0.8, cap_bot + 0.28), (span_x * 0.82, 1.6, 0.56), col, conc_mat, bevel=0.02))
        objs.append(_add_box("Bamboo_Footing_Wall", (bx_center, 0.8, 0.05), (0.48, 1.4, abs(cap_bot) + 0.5), col, conc_mat, bevel=0.015))

        b_len = 3.8
        cols_b = 7 if not include_sand else 5
        for r in range(3):
            for c in range(cols_b):
                px = bx_center - (cols_b - 1) * 0.20 + c * 0.40
                py = -0.02 + r * 0.48
                bp = _add_cone(
                    f"Bamboo_Pile_{r}_{c}",
                    0.045,
                    0.075,
                    b_len,
                    (px, py, cap_bot - 0.35 - b_len * 0.5),
                    col,
                    bamboo_mat,
                    10,
                )
                objs.append(bp)
    return objs


# ---------------------------------------------------------------------------
# 10. Urban Deep Excavation, Corrugated Larsen Sheet Piles, Bracing, Anchors & Building (Ch.5)
# ---------------------------------------------------------------------------
def _add_corrugated_larsen_sheet(
    name: str,
    x_pos: float,
    y_pos: float,
    width_y: float,
    depth_x: float,
    height_z: float,
    flip_x: int,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
) -> bpy.types.Object:
    """Extrude a true U-profile corrugated Larsen steel sheet pile along Z."""
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm = bmesh.new()
    hy = width_y * 0.5
    hx = depth_x * 0.5 * flip_x
    t = 0.035
    # U-channel outer & inner contour in X-Y
    pts = [
        (-hx, -hy),
        (hx, -hy + hy * 0.28),
        (hx, hy - hy * 0.28),
        (-hx, hy),
        (-hx, hy - t),
        (hx - t * flip_x, hy - hy * 0.28 - t * 0.5),
        (hx - t * flip_x, -hy + hy * 0.28 + t * 0.5),
        (-hx, -hy + t),
    ]
    hz = height_z * 0.5
    bot_v = [bm.verts.new((x, y, -hz)) for x, y in pts]
    top_v = [bm.verts.new((x, y, hz)) for x, y in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot_v[i], bot_v[j], top_v[j], top_v[i]))
    for a, b, c, d in ((0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)):
        bm.faces.new((bot_v[d], bot_v[c], bot_v[b], bot_v[a]))
        bm.faces.new((top_v[a], top_v[b], top_v[c], top_v[d]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (x_pos, y_pos, 0.0)
    return _link_obj(obj, col, mat)


def generate_sheet_pile_wall(
    wall_length_m: float = 7.2,
    depth_m: float = 9.6,
    x_pos: float = -3.8,
    y_start: float = 0.05,
    collection: bpy.types.Collection | None = None,
) -> list[bpy.types.Object]:
    """Generate interlocking corrugated U-profile Larsen steel sheet-pile wall for Y >= 0.05 cutaway."""
    col = collection or get_or_create_collection("Excavation_Support")
    steel_mat = make_material("Mat_SheetPile", (0.18, 0.22, 0.27, 1.0), roughness=0.38, metallic=0.86, style="raw_steel")
    objs: list[bpy.types.Object] = []
    step = 0.55
    count = max(3, int(wall_length_m / step))
    for i in range(count):
        py = y_start + (i + 0.5) * step
        flip = 1 if i % 2 == 0 else -1
        sh = _add_corrugated_larsen_sheet(
            f"SheetPile_{int(x_pos*10)}_{i}",
            x_pos,
            py,
            step * 1.02,
            0.26,
            depth_m,
            flip,
            col,
            steel_mat,
        )
        sh.location.z = -depth_m * 0.5 + 0.55
        objs.append(sh)
    return objs


def generate_excavation(
    width_m: float = 7.6,
    length_m: float = 7.2,
    depth_m: float = 6.0,
    collection: bpy.types.Collection | None = None,
) -> list[bpy.types.Object]:
    """Generate urban deep excavation retaining walls, 2 tiers of H-beam wales & struts, corner knee-braces, kingposts & bottom concrete seal plug."""
    col = collection or get_or_create_collection("Excavation_Support")
    y_start = 0.04
    y_end = y_start + length_m
    y_mid = (y_start + y_end) * 0.5

    objs = (
        generate_sheet_pile_wall(length_m, depth_m + 3.6, -width_m * 0.5, y_start=y_start, collection=col)
        + generate_sheet_pile_wall(length_m, depth_m + 3.6, width_m * 0.5, y_start=y_start, collection=col)
    )
    # Rear sheet-pile cutoff wall closing the back of the pit
    steel_mat = make_material("Mat_SheetPile", (0.18, 0.22, 0.27, 1.0), roughness=0.38, metallic=0.86, style="raw_steel")
    rear_wall = _add_box("SheetPile_RearWall", (0.0, y_end, -(depth_m + 3.6) * 0.5 + 0.55), (width_m, 0.24, depth_m + 3.6), col, steel_mat, bevel=0.015)
    objs.append(rear_wall)

    # Underwater Tremie Concrete Bottom Seal Plug (Bê tông bịt đáy dày 1.15m - Mục 5.7)
    seal_mat = make_material("Mat_Concrete_SealPlug", (0.28, 0.30, 0.32, 1.0), roughness=0.78, style="concrete")
    seal_plug = _add_box("Bottom_Concrete_SealPlug", (0.0, y_mid, -depth_m + 0.55), (width_m - 0.15, length_m - 0.1, 1.15), col, seal_mat, bevel=0.02)
    objs.append(seal_plug)

    strut_mat = make_material("Mat_HStrut_Orange", (0.76, 0.30, 0.03, 1.0), roughness=0.34, metallic=0.72, style="painted_metal")
    king_mat = make_material("Mat_Kingpost_Steel", (0.22, 0.25, 0.29, 1.0), roughness=0.36, metallic=0.86, style="raw_steel")

    # Central Kingpost columns supporting struts
    for y_s in (y_start + 1.2, y_start + 3.6, y_start + 6.0):
        kp = _add_h_beam(f"Kingpost_{int(y_s*10)}", depth_m + 2.8, 0.28, 0.28, (0.0, y_s, -depth_m * 0.5 - 0.6), "Z", col, king_mat)
        objs.append(kp)

    for z_level in (-1.25, -3.35):
        objs.append(_add_h_beam(f"Wale_L_{abs(z_level):.1f}", length_m, 0.36, 0.36, (-width_m * 0.5 + 0.28, y_mid, z_level), "Y", col, strut_mat))
        objs.append(_add_h_beam(f"Wale_R_{abs(z_level):.1f}", length_m, 0.36, 0.36, (width_m * 0.5 - 0.28, y_mid, z_level), "Y", col, strut_mat))
        objs.append(_add_h_beam(f"Wale_Back_{abs(z_level):.1f}", width_m - 0.5, 0.36, 0.36, (0.0, y_end - 0.25, z_level), "X", col, strut_mat))
        for y_s in (y_start + 1.2, y_start + 3.6, y_start + 6.0):
            objs.append(_add_h_beam(f"Strut_{abs(z_level):.1f}_{int(y_s*10)}", width_m - 0.65, 0.34, 0.34, (0.0, y_s, z_level), "X", col, strut_mat))
        # Diagonal corner knee-braces at rear corners
        for sx in (-1, 1):
            p_side = (sx * (width_m * 0.5 - 0.32), y_end - 1.6, z_level)
            p_back = (sx * (width_m * 0.5 - 1.6), y_end - 0.32, z_level)
            objs.append(_add_strut_between(f"CornerBrace_{sx}_{abs(z_level):.1f}", p_side, p_back, 0.13, col, strut_mat, 10))

    # Dewatering wellpoint header pipe along right crest
    pipe_mat = make_material("Mat_DewaterPipe", (0.04, 0.32, 0.65, 1.0), roughness=0.32, metallic=0.45, style="painted_metal")
    objs.append(_add_cylinder("Dewatering_HeaderPipe", 0.11, length_m, (width_m * 0.5 + 0.65, y_mid, 0.35), col, pipe_mat, 16, rotation_rad=(math.pi * 0.5, 0.0, 0.0)))
    return objs


def generate_ground_anchor(
    x_start: float = -3.8,
    z_start: float = -2.3,
    length_m: float = 7.2,
    angle_deg: float = 22.0,
    y_pos: float = 0.35,
    direction_x: int = -1,
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Generate 3-part prestressed ground anchor: bearing head plate, free tendon sheath, and ribbed grouted anchor bulb (bầu neo)."""
    col = collection or get_or_create_collection("Ground_Anchors")
    tendon_mat = make_material("Mat_GroundAnchor_Tendon", (0.62, 0.12, 0.08, 1.0), roughness=0.35, metallic=0.68, style="painted_metal")
    bulb_mat = make_material("Mat_AnchorGroutBulb", (0.34, 0.38, 0.34, 1.0), roughness=0.78, style="concrete")
    head_mat = make_material("Mat_AnchorHeadSteel", (0.20, 0.22, 0.25, 1.0), roughness=0.32, metallic=0.88, style="raw_steel")

    root = bpy.data.objects.new(f"Ground_Anchor_{int(x_start*10)}_{int(abs(z_start)*10)}", None)
    root.location = (x_start, y_pos, z_start)
    col.objects.link(root)

    ang = math.radians(angle_deg)
    end_x = x_start + direction_x * length_m * math.cos(ang)
    end_z = z_start - length_m * math.sin(ang)
    mid_x = x_start + direction_x * (length_m * 0.48) * math.cos(ang)
    mid_z = z_start - (length_m * 0.48) * math.sin(ang)

    # Anchor bearing plate & locking wedge head
    _attach(_add_box("Anchor_BearingPlate", (x_start - direction_x * 0.08, y_pos, z_start), (0.14, 0.36, 0.36), col, head_mat, bevel=0.01), root)
    _attach(_add_strut_between("Anchor_FreeTendon", (x_start, y_pos, z_start), (end_x, y_pos, end_z), 0.055, col, tendon_mat, 12), root)
    _attach(_add_strut_between("Anchor_GroutedBulb_BauNeo", (mid_x, y_pos, mid_z), (end_x, y_pos, end_z), 0.19, col, bulb_mat, 16), root)
    return root


def build_urban_building(
    location: tuple[float, float, float] = (-7.1, 3.6, 0.0),
    floors: int = 4,
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Build detailed multi-storey adjacent urban building with floor bands, recessed windows, balconies, cornice & shallow footings."""
    col = collection or get_or_create_collection("Site_Environment")
    root = bpy.data.objects.new("Adjacent_Urban_Building", None)
    root.location = location
    col.objects.link(root)

    wall_mat = make_material("Mat_BuildingFacade", (0.48, 0.43, 0.35, 1.0), roughness=0.72, style="concrete")
    trim_mat = make_material("Mat_BuildingTrim", (0.26, 0.27, 0.29, 1.0), roughness=0.68, style="concrete")
    foot_mat = make_material("Mat_FootingConcrete", (0.24, 0.26, 0.28, 1.0), roughness=0.80, style="concrete")
    win_glass = make_material("Mat_WindowGlass", (0.04, 0.13, 0.22, 0.85), roughness=0.06, metallic=0.25, style="glass")
    rail_mat = make_material("Mat_BalconyRail", (0.10, 0.11, 0.13, 1.0), roughness=0.35, metallic=0.82, style="raw_steel")

    lx, ly, lz = location
    bw, bd, fh = 4.2, 6.2, 2.55
    total_h = floors * fh

    # Main building mass
    _attach(_add_box("Bldg_MainCore", (lx, ly, lz + total_h * 0.5), (bw, bd, total_h), col, wall_mat, bevel=0.03), root)

    # Shallow strip/pad footings exposed right at the front cutaway plane under the building!
    for fx_off in (-1.45, 0.0, 1.45):
        _attach(_add_box(f"Bldg_ShallowFooting_{int(fx_off*10)}", (lx + fx_off, ly, lz - 1.15), (1.05, bd + 0.2, 0.55), col, foot_mat, bevel=0.02), root)
        _attach(_add_box(f"Bldg_FootingNeck_{int(fx_off*10)}", (lx + fx_off, ly, lz - 0.45), (0.45, bd, 0.85), col, foot_mat, bevel=0.015), root)

    # Floor slab bands, roof parapet cornice, windows on front (-Y) and pit-facing (+X) facades, plus balconies
    for fl in range(floors):
        fz_base = lz + fl * fh
        _attach(_add_box(f"Bldg_SlabBand_{fl+1}", (lx, ly, fz_base + fh), (bw + 0.16, bd + 0.16, 0.18), col, trim_mat, bevel=0.015), root)

        # Front (-Y) windows & balconies
        for wx in (-1.15, 0.0, 1.15):
            wz = fz_base + 1.35
            _attach(_add_box(f"Bldg_FrontWinFrame_{fl}_{int(wx*10)}", (lx + wx, ly - bd * 0.5 - 0.02, wz), (0.82, 0.10, 1.25), col, trim_mat, bevel=0.01), root)
            _attach(_add_box(f"Bldg_FrontWinGlass_{fl}_{int(wx*10)}", (lx + wx, ly - bd * 0.5 - 0.05, wz), (0.68, 0.08, 1.08), col, win_glass, bevel=0.005), root)
        if fl >= 1:
            _attach(_add_box(f"Bldg_BalconySlab_{fl}", (lx, ly - bd * 0.5 - 0.35, fz_base + 0.08), (3.4, 0.72, 0.14), col, trim_mat, bevel=0.015), root)
            _attach(_add_box(f"Bldg_BalconyRail_{fl}", (lx, ly - bd * 0.5 - 0.66, fz_base + 0.52), (3.35, 0.05, 0.78), col, rail_mat, bevel=0.008), root)

        # Pit-facing (+X) windows
        for wy in (-1.8, 0.0, 1.8):
            wz = fz_base + 1.35
            _attach(_add_box(f"Bldg_SideWinFrame_{fl}_{int(wy*10)}", (lx + bw * 0.5 + 0.02, ly + wy, wz), (0.10, 0.92, 1.20), col, trim_mat, bevel=0.01), root)
            _attach(_add_box(f"Bldg_SideWinGlass_{fl}_{int(wy*10)}", (lx + bw * 0.5 + 0.05, ly + wy, wz), (0.08, 0.78, 1.04), col, win_glass, bevel=0.005), root)

    # Roof parapet & elevator penthouse
    _attach(_add_box("Bldg_RoofParapet", (lx, ly, lz + total_h + 0.32), (bw + 0.24, bd + 0.24, 0.48), col, trim_mat, bevel=0.02), root)
    _attach(_add_box("Bldg_RoofPenthouse", (lx - 0.6, ly + 0.8, lz + total_h + 1.05), (1.8, 2.0, 1.25), col, wall_mat, bevel=0.025), root)
    return root


def build_excavator(
    location: tuple[float, float, float] = (0.4, 2.6, -5.42),
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Build articulated tracked hydraulic excavator with glazed FOPS cabin, gooseneck boom, chrome hoist/stick/bucket cylinders & hollow toothed bucket."""
    col = collection or get_or_create_collection("Construction_Equipment")
    root = bpy.data.objects.new("Pit_Hydraulic_Excavator", None)
    root.location = location
    col.objects.link(root)

    yellow_mat = make_material("Mat_RigYellow", (0.78, 0.44, 0.02, 1.0), roughness=0.32, metallic=0.28, style="painted_metal")
    dark_mat = make_material("Mat_RigDarkFrame", (0.06, 0.07, 0.08, 1.0), roughness=0.45, metallic=0.72, style="painted_metal")
    steel_mat = make_material("Mat_KellySteel", (0.36, 0.40, 0.45, 1.0), roughness=0.28, metallic=0.88, style="raw_steel")
    chrome_mat = make_material("Mat_HydraulicChrome", (0.76, 0.79, 0.82, 1.0), roughness=0.12, metallic=0.96, style="raw_steel")

    lx, ly, lz = location
    _build_crawler_tracks("Excavator", root, (lx, ly, lz), track_len=2.85, gauge_y=1.78, track_w=0.46, track_h=0.54, col=col)
    _attach(_add_box("Exc_House", (lx + 0.18, ly + 0.18, lz + 1.02), (2.15, 1.48, 0.88), col, yellow_mat, bevel=0.045), root)
    _attach(_add_box("Exc_Counterweight", (lx + 1.24, ly, lz + 1.00), (0.48, 1.82, 0.82), col, dark_mat, bevel=0.06), root)
    _attach(_add_cylinder("Exc_Exhaust", 0.055, 0.55, (lx + 0.65, ly + 0.35, lz + 1.65), col, steel_mat, 12), root)
    _build_glazed_cabin("Excavator", root, (lx - 0.35, ly - 0.52, lz + 1.42), (1.02, 0.72, 1.18), yellow_mat, dark_mat, col)
    # Flip glass window to face digging arm (-X)
    for part in root.children:
        if "Excavator_GlassFront" in part.name:
            part.location.x = lx - 0.35 - 1.02 * 0.44
        if "Excavator_CabRearWall" in part.name:
            part.location.x = lx - 0.35 + 1.02 * 0.44

    # Articulated gooseneck boom + dual hoist cylinders + dipper stick + stick cylinder + hollow curved toothed bucket
    p_base = (lx - 0.58, ly + 0.15, lz + 1.15)
    p_elbow = (lx - 1.55, ly + 0.15, lz + 2.55)
    p_knee = (lx - 2.35, ly + 0.15, lz + 2.85)
    p_tip = (lx - 3.05, ly + 0.15, lz + 0.92)
    _attach(_add_strut_between("Exc_BoomLow", p_base, p_elbow, 0.16, col, yellow_mat, 10), root)
    _attach(_add_strut_between("Exc_BoomUp", p_elbow, p_knee, 0.14, col, yellow_mat, 10), root)
    _add_hydraulic_cylinder("Exc_BoomCylL", (lx - 0.45, ly + 0.02, lz + 0.92), (lx - 1.48, ly + 0.02, lz + 2.38), 0.075, yellow_mat, chrome_mat, root, col)
    _add_hydraulic_cylinder("Exc_BoomCylR", (lx - 0.45, ly + 0.28, lz + 0.92), (lx - 1.48, ly + 0.28, lz + 2.38), 0.075, yellow_mat, chrome_mat, root, col)
    _attach(_add_strut_between("Exc_Stick", p_knee, p_tip, 0.115, col, yellow_mat, 10), root)
    _add_hydraulic_cylinder("Exc_StickCyl", (lx - 1.52, ly + 0.15, lz + 2.58), (lx - 2.42, ly + 0.15, lz + 2.86), 0.07, dark_mat, chrome_mat, root, col)
    _add_hydraulic_cylinder("Exc_BucketCyl", (lx - 2.45, ly + 0.15, lz + 2.70), (lx - 2.95, ly + 0.15, lz + 1.25), 0.06, dark_mat, chrome_mat, root, col)

    # Hollow open curved excavator bucket (`gầu đào có răng`)
    bx, by, bz = p_tip[0] - 0.18, p_tip[1], p_tip[2] - 0.26
    _attach(_add_box("Exc_Bucket_Back", (bx + 0.22, by, bz), (0.08, 0.68, 0.56), col, dark_mat, rotation_rad=(0.0, 0.35, 0.0), bevel=0.01), root)
    _attach(_add_box("Exc_Bucket_Floor", (bx - 0.12, by, bz - 0.24), (0.62, 0.68, 0.08), col, dark_mat, rotation_rad=(0.0, 0.15, 0.0), bevel=0.01), root)
    for sy in (-0.31, 0.31):
        _attach(_add_box(f"Exc_Bucket_Cheek_{int(sy*100)}", (bx - 0.04, by + sy, bz - 0.04), (0.56, 0.07, 0.50), col, dark_mat, bevel=0.01), root)
    for ti, ty in enumerate((-0.24, -0.12, 0.0, 0.12, 0.24)):
        _attach(_add_cone(f"Exc_Bucket_Tooth_{ti}", 0.032, 0.008, 0.16, (bx - 0.45, by + ty, bz - 0.26), col, steel_mat, 8, rotation_rad=(0.0, -math.pi * 0.45, 0.0)), root)
    return root


# ---------------------------------------------------------------------------
# 11. Foundations Comparison & 3-Phase Soil Display (Ch.1: ch1_cau_tao_ba_pha_mong)
# ---------------------------------------------------------------------------
def generate_foundation(
    foundation_type: str = "single",
    collection: bpy.types.Collection | None = None,
) -> list[bpy.types.Object]:
    """Generate single, strip, raft, or full 'all_comparison' (pad + strip + raft with rebar + 4-pile deep cap + load arrows)."""
    col = collection or get_or_create_collection("Foundations")
    conc_mat = make_material("Mat_FootingConcrete", (0.30, 0.32, 0.34, 1.0), roughness=0.76, style="concrete")
    blind_mat = make_material("Mat_BlindingConcrete", (0.20, 0.21, 0.22, 1.0), roughness=0.86, style="concrete")
    rebar_mat = make_material("Mat_Rebar_Steel", (0.14, 0.16, 0.19, 1.0), roughness=0.36, metallic=0.88, style="raw_steel")

    objs: list[bpy.types.Object] = []
    if foundation_type == "strip":
        objs.append(_add_trapezoid_prism("Strip_Footing", 2.3, 0.9, 6.2, 0.62, (0.0, 3.2, -1.55), col, conc_mat))
        objs.append(_add_box("Strip_Wall", (0.0, 3.2, -0.15), (0.45, 6.1, 1.65), col, conc_mat, bevel=0.02))
        return objs
    if foundation_type == "raft":
        objs.append(_add_box("Raft_Mat_Slab", (0.0, 2.8, -1.45), (5.2, 5.2, 0.85), col, conc_mat, bevel=0.025))
        return objs
    if foundation_type != "all_comparison":
        objs.append(_add_box("Pad_Footing_Step1", (0.0, 0.9, -1.65), (2.4, 2.4, 0.45), col, conc_mat, bevel=0.02))
        objs.append(_add_box("Pad_Footing_Step2", (0.0, 0.9, -1.22), (1.55, 1.55, 0.40), col, conc_mat, bevel=0.02))
        objs.append(_add_box("Column_Neck", (0.0, 0.9, 0.15), (0.62, 0.62, 2.4), col, conc_mat, bevel=0.02))
        return objs

    # Full 4-Type Foundation Textbook Comparison along X cutaway (front faces proud of Y=0.02 cutaway plane!):
    # 1. Stepped Pad Footing (Móng đơn dưới cột, X = -4.0)
    px1 = -4.0
    objs.append(_add_box("Pad_Blinding", (px1, 1.02, -1.86), (2.5, 2.20, 0.12), col, blind_mat, bevel=0.01))
    objs.append(_add_box("Pad_Footing_Base", (px1, 1.02, -1.58), (2.3, 2.12, 0.46), col, conc_mat, bevel=0.02))
    objs.append(_add_box("Pad_Footing_Step", (px1, 1.02, -1.16), (1.45, 2.08, 0.38), col, conc_mat, bevel=0.02))
    objs.append(_add_box("Pad_Column", (px1, 1.02, 0.35), (0.58, 0.58, 2.65), col, conc_mat, bevel=0.02))

    # 2. Continuous Strip Footing (Móng băng, X = -1.1)
    px2 = -1.1
    objs.append(_add_trapezoid_prism("Strip_Footing_Base", 2.1, 0.72, 5.45, 0.65, (px2, 2.65, -1.75), col, conc_mat))
    objs.append(_add_box("Strip_StemWall", (px2, 2.65, -0.05), (0.44, 5.40, 2.15), col, conc_mat, bevel=0.02))

    # 3. Mat / Raft Foundation with exposed orthogonal Rebar Grid (Móng bè BTCT, X = +2.2)
    px3 = 2.2
    objs.append(_add_box("Raft_Blinding", (px3, 2.02, -1.82), (3.4, 4.18, 0.12), col, blind_mat, bevel=0.01))
    objs.append(_add_box("Raft_Concrete_Slab", (px3, 2.02, -1.35), (3.2, 4.12, 0.82), col, conc_mat, bevel=0.025))
    # Exposed top/front rebar grid window protruding cleanly on front cutaway face
    for rx_i in range(7):
        rx = px3 - 1.35 + rx_i * 0.45
        objs.append(_add_cylinder(f"Raft_RebarY_{rx_i}", 0.024, 1.4, (rx, 0.52, -0.90), col, rebar_mat, 10, rotation_rad=(math.pi * 0.5, 0.0, 0.0)))
    for ry_i in range(4):
        ry = -0.02 + ry_i * 0.32
        objs.append(_add_cylinder(f"Raft_RebarX_{ry_i}", 0.024, 3.05, (px3, ry, -0.94), col, rebar_mat, 10, rotation_rad=(0.0, math.pi * 0.5, 0.0)))
    for cx_off, cy_off in ((-0.95, 1.0), (0.95, 1.0), (-0.95, 3.0), (0.95, 3.0)):
        objs.append(_add_box(f"Raft_Col_{int(cx_off*10)}_{int(cy_off*10)}", (px3 + cx_off, cy_off, 0.35), (0.50, 0.50, 2.6), col, conc_mat, bevel=0.02))

    # 4. Deep Pile-Cap Foundation with 4 Piles Socketed into Bedrock (Móng cọc đài thấp, X = +5.7)
    px4 = 5.7
    objs.append(_add_box("PileCap_Slab", (px4, 0.92, -1.25), (2.45, 2.10, 1.05), col, conc_mat, bevel=0.025))
    objs.append(_add_box("PileCap_PierColumn", (px4, 0.92, 0.55), (0.76, 0.76, 2.55), col, conc_mat, bevel=0.025))
    for dx_p in (-0.75, 0.75):
        for dy_p in (0.01, 1.68):
            p_len = 9.4  # Reaches down to -11.1m into bearing bedrock (-9.8m..-13.4m), front piles exposed on cutaway!
            objs.append(_add_cylinder(f"Deep_Pile_{int(dx_p*10)}_{int(dy_p*10)}", 0.27, p_len, (px4 + dx_p, dy_p, -1.75 - p_len * 0.5), col, conc_mat, 22))

    # 3D Load Transfer & Bearing Arrows (Red/Orange column loads, shallow bearing reactions, deep end-bearing & shaft friction)
    load_arrows = [
        ((px1, 0.2, 2.5), (px1, 0.2, 1.4)),
        ((px1 - 0.55, 0.05, -1.85), (px1 - 0.85, 0.05, -3.1)),
        ((px1 + 0.55, 0.05, -1.85), (px1 + 0.85, 0.05, -3.1)),
        ((px2, 0.2, 1.9), (px2, 0.2, 0.9)),
        ((px2, 0.05, -1.8), (px2, 0.05, -3.0)),
        ((px3 - 0.95, 0.3, 2.5), (px3 - 0.95, 0.3, 1.4)),
        ((px3 + 0.95, 0.3, 2.5), (px3 + 0.95, 0.3, 1.4)),
        ((px4, 0.3, 2.8), (px4, 0.3, 1.6)),
        # End bearing reactions in bedrock at Z = -11.1 -> -12.3
        ((px4 - 0.75, 0.15, -11.1), (px4 - 0.75, 0.15, -12.3)),
        ((px4 + 0.75, 0.15, -11.1), (px4 + 0.75, 0.15, -12.3)),
        # Shaft skin friction arrows along deep piles
        ((px4 - 1.12, 0.15, -6.2), (px4 - 1.12, 0.15, -4.9)),
        ((px4 + 1.12, 0.15, -6.2), (px4 + 1.12, 0.15, -4.9)),
    ]
    objs.extend(build_3d_arrows(load_arrows, color=(0.88, 0.22, 0.04, 1.0), shaft_radius=0.058, prefix="LoadVector", collection=col))
    return objs


def build_three_phase_column(
    location: tuple[float, float, float] = (-6.8, 0.95, 0.0),
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Build 3-Phase Soil Element Column (Solid mineral grains + Liquid pore water + Gas air void) on display pedestal."""
    col = collection or get_or_create_collection("Three_Phase_Soil_Model")
    root = bpy.data.objects.new("ThreePhase_Soil_Specimen", None)
    root.location = location
    col.objects.link(root)

    ped_mat = make_material("Mat_PedestalSteel", (0.14, 0.16, 0.19, 1.0), roughness=0.40, metallic=0.75, style="painted_metal")
    solid_mat = make_material("Mat_Phase1_SolidGrains", (0.42, 0.26, 0.11, 1.0), roughness=0.82, style="soil_sand")
    water_mat = make_material("Mat_Phase2_PoreWater", (0.04, 0.42, 0.85, 0.62), roughness=0.08, transmission=0.68, style="water")
    air_mat = make_material("Mat_Phase3_PoreAir", (0.78, 0.88, 0.96, 0.28), roughness=0.10, transmission=0.82, style="glass")

    lx, ly, lz = location
    _attach(_add_cylinder("Phase_PedestalBase", 0.88, 0.28, (lx, ly, lz + 0.14), col, ped_mat, 28, bevel=0.02), root)
    # Phase 1: Solid mineral skeleton (Z = 0.28..1.68) + packed mineral pebbles
    _attach(_add_cylinder("Phase_1_SolidSkeleton", 0.72, 1.36, (lx, ly, lz + 0.96), col, solid_mat, 28), root)
    for gi in range(10):
        ang = gi * 0.628
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.17, location=(lx + 0.56 * math.cos(ang), ly + 0.56 * math.sin(ang), lz + 0.65 + (gi % 3) * 0.34))
        gr = bpy.context.active_object
        gr.name = f"Mineral_Grain_{gi+1}"
        _link_obj(gr, col, solid_mat)
        _attach(gr, root)

    # Phase 2: Liquid pore water (Z = 1.64..2.54)
    _attach(_add_cylinder("Phase_2_PoreWater", 0.72, 0.90, (lx, ly, lz + 2.09), col, water_mat, 28), root)
    # Phase 3: Gas / Pore air + glass cylinder frame (Z = 2.54..3.18)
    _attach(_add_cylinder("Phase_3_PoreAir", 0.72, 0.64, (lx, ly, lz + 2.86), col, air_mat, 28), root)
    _attach(_add_cylinder("Phase_CapRing", 0.80, 0.14, (lx, ly, lz + 3.25), col, ped_mat, 28), root)
    return root


# ---------------------------------------------------------------------------
# 12. BIM 4D Phased Foundation Site, Clash Detection & IoT Digital Twin (Ch.6)
# ---------------------------------------------------------------------------
def build_bim4d_iot_site(collection: bpy.types.Collection | None = None) -> dict[str, Any]:
    """Build 4D phased pile-cap site, Clash Detection utility pipe ring, inclinometers, piezometers, prism targets & solar LoRaWAN IoT mast."""
    col = collection or get_or_create_collection("BIM4D_DigitalTwin")

    conc_mat = make_material("Mat_FootingConcrete", (0.30, 0.32, 0.34, 1.0), roughness=0.76, style="concrete")
    rebar_mat = make_material("Mat_Rebar_Steel", (0.14, 0.16, 0.19, 1.0), roughness=0.36, metallic=0.88, style="raw_steel")
    form_mat = make_material("Mat_FormworkYellow", (0.72, 0.44, 0.04, 1.0), roughness=0.45, metallic=0.25, style="painted_metal")
    bim_ghost_mat = make_material(
        "Mat_BIM4D_PlannedGhost",
        (0.06, 0.58, 0.92, 0.44),
        roughness=0.18,
        transmission=0.55,
        emission=(0.04, 0.45, 0.85, 1.0),
        emission_strength=0.35,
        style="plain",
    )
    util_pipe_mat = make_material("Mat_BuriedUtilityPipe", (0.48, 0.46, 0.42, 1.0), roughness=0.70, style="concrete")
    clash_mat = make_material(
        "Mat_ClashDetection_Alert",
        (0.95, 0.12, 0.05, 1.0),
        roughness=0.25,
        emission=(0.95, 0.10, 0.02, 1.0),
        emission_strength=1.6,
        style="plain",
    )
    inc_mat = make_material("Mat_InclinometerBlue", (0.04, 0.34, 0.72, 1.0), roughness=0.32, metallic=0.45, style="painted_metal")
    piezo_mat = make_material("Mat_PiezometerOrange", (0.85, 0.35, 0.02, 1.0), roughness=0.30, metallic=0.65, style="painted_metal")
    solar_mat = make_material("Mat_SolarPanelBlue", (0.015, 0.05, 0.18, 1.0), roughness=0.14, metallic=0.55, style="painted_metal")
    steel_mat = make_material("Mat_GalvSteel", (0.52, 0.56, 0.60, 1.0), roughness=0.30, metallic=0.88, style="raw_steel")
    beacon_green = make_material("Mat_IoT_BeaconGreen", (0.08, 0.92, 0.32, 1.0), roughness=0.2, emission=(0.05, 0.9, 0.28, 1.0), emission_strength=1.5, style="plain")

    # Phase 1 (Left, X = -4.2): Completed 4-pile group + poured RC Pile Cap + Pier Column
    phase1_objs: list[bpy.types.Object] = []
    for dx in (-0.8, 0.8):
        for dy in (0.01, 1.65):
            phase1_objs.append(_add_cylinder(f"BIM_P1_Pile_{int(dx*10)}_{int(dy*10)}", 0.30, 8.8, (-4.2 + dx, dy, -5.8), col, conc_mat, 22))
    phase1_objs.append(_add_box("BIM_P1_PileCap", (-4.2, 0.88, -0.85), (2.6, 2.25, 1.1), col, conc_mat, bevel=0.025))
    phase1_objs.append(_add_box("BIM_P1_Column", (-4.2, 0.88, 0.95), (0.78, 0.78, 2.5), col, conc_mat, bevel=0.025))

    # Phase 2 (Center, X = 0.0): Active Rebar Cage & Formwork Assembly on stripped pile heads
    phase2_objs: list[bpy.types.Object] = []
    for dx in (-0.8, 0.8):
        for dy in (0.01, 1.65):
            phase2_objs.append(_add_cylinder(f"BIM_P2_Pile_{int(dx*10)}_{int(dy*10)}", 0.30, 8.8, (dx, dy, -5.8), col, conc_mat, 22))
            phase2_objs.append(generate_rebar_cage(pile_diameter_m=0.56, cage_length_m=2.4, n_main_bars=8, center_xy=(dx, dy), top_z=-0.1, collection=col))
    # Orthogonal Pile-Cap Rebar Cage + side formwork shuttering panels
    for i in range(6):
        off = -1.05 + i * 0.42
        phase2_objs.append(_add_cylinder(f"BIM_P2_CapBarX_{i}", 0.02, 2.3, (0.0, 0.88 + off * 0.85, -1.18), col, rebar_mat, 10, rotation_rad=(0.0, math.pi * 0.5, 0.0)))
        phase2_objs.append(_add_cylinder(f"BIM_P2_CapBarY_{i}", 0.02, 2.3, (off, 0.88, -0.52), col, rebar_mat, 10, rotation_rad=(math.pi * 0.5, 0.0, 0.0)))
    phase2_objs.append(_add_box("BIM_P2_Formwork_L", (-1.36, 0.88, -0.85), (0.10, 2.35, 1.15), col, form_mat, bevel=0.01))
    phase2_objs.append(_add_box("BIM_P2_Formwork_Back", (0.0, 2.08, -0.85), (2.75, 0.10, 1.15), col, form_mat, bevel=0.01))

    # Phase 3 (Right, X = +4.2): BIM 4D Planned Translucent Ghost Model + Clash Detection Alert!
    phase3_objs: list[bpy.types.Object] = []
    for dx in (-0.8, 0.8):
        for dy in (0.01, 1.65):
            phase3_objs.append(_add_cylinder(f"BIM_P3_GhostPile_{int(dx*10)}_{int(dy*10)}", 0.30, 8.8, (4.2 + dx, dy, -5.8), col, bim_ghost_mat, 22))
    phase3_objs.append(_add_box("BIM_P3_GhostCap", (4.2, 0.88, -0.85), (2.6, 2.25, 1.1), col, bim_ghost_mat, bevel=0.02))

    # Buried Utility Pipeline crossing at Z = -2.9m causing Clash Detection alert at (3.4, 0.02, -2.9)!
    util_pipe = _add_cylinder("Buried_Municipal_UtilityPipe", 0.32, 6.2, (4.4, 0.04, -2.9), col, util_pipe_mat, 22, rotation_rad=(0.0, math.pi * 0.5, 0.15))
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.68,
        minor_radius=0.075,
        major_segments=28,
        minor_segments=10,
        location=(3.4, -0.04, -2.9),
        rotation=(math.pi * 0.45, 0.0, 0.0),
    )
    clash_ring = bpy.context.active_object
    clash_ring.name = "BIM_ClashDetection_HighlightRing"
    _link_obj(clash_ring, col, clash_mat)

    # Geotechnical IoT Sensor Network: Inclinometer casings, Piezometers, Survey Prisms & Solar LoRaWAN Mast
    sensors: list[bpy.types.Object] = []
    for ix_pos in (-6.2, 1.9):
        sensors.append(_add_cylinder(f"IoT_Inclinometer_Casing_{int(ix_pos*10)}", 0.085, 11.4, (ix_pos, -0.01, -5.2), col, inc_mat, 16))
        sensors.append(_add_box(f"IoT_Inclinometer_Logger_{int(ix_pos*10)}", (ix_pos, -0.01, 0.65), (0.28, 0.24, 0.32), col, piezo_mat, bevel=0.01))

    for pz_i, (px_p, pz_d) in enumerate(((-2.1, -4.8), (2.0, -7.8))):
        sensors.append(_add_cylinder(f"IoT_Piezometer_Sensor_{pz_i+1}", 0.10, 0.48, (px_p, -0.02, pz_d), col, piezo_mat, 16))
        sensors.append(_add_strut_between(f"IoT_Piezometer_Cable_{pz_i+1}", (px_p, -0.02, pz_d + 0.24), (px_p, -0.02, 0.35), 0.028, col, steel_mat, 8))
        sensors.append(_add_box(f"IoT_NodeBox_{pz_i+1}", (px_p, 0.0, 0.45), (0.26, 0.20, 0.28), col, piezo_mat, bevel=0.01))

    # Optical Survey Prisms on Phase 1 pile cap
    sensors.append(_add_cylinder("Survey_Prism_Pole", 0.025, 0.85, (-3.1, 0.22, 0.12), col, steel_mat, 10))
    sensors.append(_add_box("Survey_Prism_Target", (-3.1, 0.22, 0.60), (0.20, 0.12, 0.20), col, piezo_mat, bevel=0.008))

    # Solar LoRaWAN Telemetry Gateway Mast at (-6.8, 2.2, 0.0)
    tx, ty = -6.5, 2.4
    mast = _add_cylinder("IoT_Telemetry_Mast", 0.09, 5.2, (tx, ty, 2.6), col, steel_mat, 16)
    cabinet = _add_box("IoT_Gateway_Cabinet", (tx + 0.22, ty - 0.12, 1.55), (0.48, 0.36, 0.65), col, inc_mat, bevel=0.015)
    solar = _add_box("IoT_Solar_Panel", (tx + 0.15, ty - 0.38, 3.35), (1.15, 0.82, 0.06), col, solar_mat, rotation_rad=(math.radians(32.0), 0.0, 0.0), bevel=0.008)
    antenna = _add_cylinder("IoT_LoRaWAN_Antenna", 0.028, 1.25, (tx, ty, 5.65), col, steel_mat, 12)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.14, location=(tx, ty, 5.15))
    beacon = bpy.context.active_object
    beacon.name = "IoT_Status_Beacon"
    _link_obj(beacon, col, beacon_green)
    sensors.extend([mast, cabinet, solar, antenna, beacon])

    return {
        "phase1": phase1_objs,
        "phase2": phase2_objs,
        "phase3": phase3_objs,
        "utility_pipe": util_pipe,
        "clash_ring": clash_ring,
        "sensors": sensors,
    }


# ---------------------------------------------------------------------------
# 13. generate_construction_site() — Work Pad, Roadway, Safety Barriers & Urban Context
# ---------------------------------------------------------------------------
def generate_construction_site(
    width_m: float = 20.0,
    depth_m: float = 16.0,
    include_building: bool = False,
    include_road_right: bool = True,
    pit_half_width: float = 0.0,
    collection: bpy.types.Collection | None = None,
) -> list[bpy.types.Object]:
    """Generate realistic compacted gravel/concrete work platform, asphalt access lane, road markings & safety barriers."""
    col = collection or get_or_create_collection("Site_Environment")
    pad_mat = make_material("Mat_CompactedWorkPad", (0.20, 0.18, 0.15, 1.0), roughness=0.90, style="concrete")
    road_mat = make_material("Mat_AsphaltRoad", (0.042, 0.044, 0.048, 1.0), roughness=0.80, style="asphalt")
    stripe_mat = make_material("Mat_RoadMarkingWhite", (0.76, 0.76, 0.74, 1.0), roughness=0.55, style="plain")
    jersey_red = make_material("Mat_BarrierRed", (0.72, 0.08, 0.04, 1.0), roughness=0.42, style="painted_metal")
    jersey_white = make_material("Mat_BarrierWhite", (0.72, 0.73, 0.75, 1.0), roughness=0.42, style="painted_metal")

    objs: list[bpy.types.Object] = []
    y_back = depth_m * 0.58
    y_mid = (0.25 + y_back) * 0.5
    pad_d = max(4.0, y_back - 0.35)

    if pit_half_width > 0.5:
        # Split work pads on left and right banks outside the excavated pit!
        bank_w = max(2.0, width_m * 0.5 - pit_half_width - 0.1)
        objs.append(_add_box("WorkPad_LeftBank", (-pit_half_width - bank_w * 0.5, y_mid, 0.05), (bank_w, pad_d, 0.10), col, pad_mat, bevel=0.015))
        objs.append(_add_box("WorkPad_RightBank", (pit_half_width + bank_w * 0.5, y_mid, 0.05), (bank_w, pad_d, 0.10), col, pad_mat, bevel=0.015))
    else:
        objs.append(_add_box("Working_Platform_Pad", (0.0, y_mid + 0.5, 0.04), (width_m - 0.2, pad_d - 0.6, 0.08), col, pad_mat, bevel=0.015))

    if include_road_right:
        rx = width_m * 0.5 - 1.85
        objs.append(_add_box("Site_Access_AsphaltRoad", (rx, y_mid, 0.08), (3.4, pad_d, 0.10), col, road_mat, bevel=0.015))
        for dash_i in range(4):
            dy = 1.0 + dash_i * 1.8
            if dy < y_back - 0.8:
                objs.append(_add_box(f"Road_Dash_{dash_i}", (rx, dy, 0.135), (0.14, 0.95, 0.015), col, stripe_mat, bevel=0.0))
        # Red/white Jersey safety barriers along road edge
        bx = rx - 1.82
        for bi in range(5):
            by = 0.8 + bi * 1.45
            if by < y_back - 0.8:
                bmat = jersey_red if bi % 2 == 0 else jersey_white
                objs.append(_add_trapezoid_prism(f"Safety_Barrier_{bi}", 0.42, 0.18, 1.32, 0.68, (bx, by, 0.08), col, bmat, bevel=0.015))

    if include_building:
        objs.append(build_urban_building(location=(-width_m * 0.5 + 2.8, 3.6, 0.0), floors=4, collection=col))

    return objs


# ---------------------------------------------------------------------------
# 14. Dedicated Technical Scene Builders for All 22 Additional Book Techniques
# ---------------------------------------------------------------------------
def build_surface_compaction_site(collection: bpy.types.Collection | None = None) -> dict[str, Any]:
    """Ch.2 (2.1.4.1): Surface multi-lift embankment layers + heavy vibratory compactor roller."""
    col = collection or get_or_create_collection("Surface_Compaction")
    lift_a = make_material("Mat_LiftSand", (0.50, 0.38, 0.18, 1.0), roughness=0.88, style="soil_sand")
    lift_b = make_material("Mat_LiftClay", (0.36, 0.24, 0.14, 1.0), roughness=0.86, style="soil_clay")
    check_mat = make_material("Mat_QC_Green", (0.08, 0.72, 0.32, 1.0), roughness=0.35, style="painted_metal")

    objs: list[bpy.types.Object] = []
    for li in range(3):
        lmat = lift_a if li % 2 == 0 else lift_b
        objs.append(_add_box(f"Compaction_Lift_{li+1}", (0.0, 2.2, 0.16 + li * 0.28), (9.2 - li * 0.8, 4.6 - li * 0.4, 0.26), col, lmat, bevel=0.015))
    objs.append(_add_cylinder("QC_DensityRing_Sample", 0.22, 0.42, (3.2, 1.2, 0.92), col, check_mat, 18))
    roller = build_vibratory_roller(location=(-0.4, 1.5, 0.85), collection=col)
    return {"roller": roller, "lifts": objs}


def build_vibroflot_rig(collection: bpy.types.Collection | None = None, showcase_mode: bool = False) -> dict[str, Any]:
    """Ch.2 (2.1.4.3): Crane suspending torpedo Vibroflot poker with water jetting & densified sand zone."""
    col = collection or get_or_create_collection("Vibroflot_System")
    crane = build_crawler_crane(location=(-3.8, 2.0, 0.0), boom_tip_offset=(3.6, -1.9, 10.6), collection=col, showcase_mode=showcase_mode)
    yellow_mat = make_material("Mat_VibroYellow", (0.78, 0.46, 0.02, 1.0), roughness=0.34, metallic=0.3, style="painted_metal")
    steel_mat = make_material("Mat_VibroSteel", (0.32, 0.36, 0.40, 1.0), roughness=0.28, metallic=0.88, style="raw_steel")
    jet_mat = make_material("Mat_WaterJetBlue", (0.12, 0.68, 0.96, 0.72), roughness=0.12, emission=(0.15, 0.65, 0.95, 1.0), emission_strength=1.2, style="plain")
    dense_mat = make_material("Mat_DenseSandBulb", (0.52, 0.40, 0.18, 1.0), roughness=0.86, style="soil_sand")

    probe_root = bpy.data.objects.new("Vibroflot_Poker_Assembly", None)
    probe_root.location = (0.0, 0.02, 0.0)
    col.objects.link(probe_root)
    if showcase_mode:
        _attach(_add_cylinder("Vibro_FollowerTube", 0.18, 4.6, (0.0, 0.02, 5.8), col, steel_mat, 16), probe_root)
        _attach(_add_cylinder("Vibro_TorpedoBody", 0.30, 3.0, (0.0, 0.02, 2.2), col, yellow_mat, 22), probe_root)
        _attach(_add_cone("Vibro_NoseCone", 0.28, 0.04, 0.60, (0.0, 0.02, 0.40), col, steel_mat, 16, rotation_rad=(math.pi, 0.0, 0.0)), probe_root)
        pad = _add_cylinder("Vibro_GroundGuide", 0.85, 0.16, (0.0, 0.02, 0.08), col, dense_mat, 24)
        return {"crane": crane["root"], "probe": probe_root, "columns": [pad], "cone": pad}

    _attach(_add_cylinder("Vibro_FollowerTube", 0.18, 6.2, (0.0, 0.02, 0.6), col, steel_mat, 16), probe_root)
    _attach(_add_cylinder("Vibro_TorpedoBody", 0.30, 3.2, (0.0, 0.02, -4.1), col, yellow_mat, 22), probe_root)
    _attach(_add_cone("Vibro_NoseCone", 0.28, 0.04, 0.65, (0.0, 0.02, -6.0), col, steel_mat, 16), probe_root)
    _attach(_add_cylinder("Vibro_RadialWaterJetFan", 1.15, 0.45, (0.0, 0.02, -5.8), col, jet_mat, 22), probe_root)

    cols = []
    for cx in (-2.4, 0.0, 2.4):
        cols.append(_add_cylinder(f"Vibro_DensifiedSand_{int(cx*10)}", 0.78, 8.6, (cx, 0.06, -4.4), col, dense_mat, 24))
    cone = _add_cone("Backfill_Sand_Cone", 1.25, 0.35, 0.65, (0.0, 0.05, 0.3), col, dense_mat, 20)
    return {"crane": crane["root"], "probe": probe_root, "columns": cols, "cone": cone}


def build_soil_replacement_site(collection: bpy.types.Collection | None = None) -> dict[str, Any]:
    """Ch.2 (2.2): Geotextile liner + multi-layer compacted cushion + pad footing + load dispersion arrows."""
    col = collection or get_or_create_collection("Soil_Replacement")
    geo_mat = make_material("Mat_GeoWhite", (0.76, 0.78, 0.80, 1.0), roughness=0.85, style="concrete")
    sand_mat = make_material("Mat_CushionGravel", (0.56, 0.44, 0.22, 1.0), roughness=0.88, style="soil_sand")
    conc_mat = make_material("Mat_PadConcrete", (0.32, 0.34, 0.36, 1.0), roughness=0.76, style="concrete")

    geo = _add_box("Geotextile_Separator", (0.0, 2.0, -2.65), (6.5, 3.8, 0.06), col, geo_mat, bevel=0.0)
    cushion = _add_trapezoid_prism("Compacted_SandGravel_Cushion", 5.8, 6.72, 3.7, 2.62, (0.0, 2.0, -2.62), col, sand_mat)
    pad = _add_box("Pad_Base_Over_Cushion", (1.2, 1.8, 0.25), (2.2, 2.2, 0.48), col, conc_mat, bevel=0.02)
    colm = _add_box("Pad_Column_Over_Cushion", (1.2, 1.8, 1.45), (0.62, 0.62, 2.0), col, conc_mat, bevel=0.02)
    roller = build_vibratory_roller(location=(-3.8, 1.8, 0.0), collection=col)
    arrows = build_3d_arrows([((0.6, 0.02, 0.05), (-0.3, 0.02, -2.35)), ((1.8, 0.02, 0.05), (2.7, 0.02, -2.35))], (0.90, 0.22, 0.05, 1.0), 0.06, "StressDispersion", col)
    return {"roller": roller, "cushion": cushion, "footing": [geo, pad, colm], "arrows": arrows}


def build_vacuum_consolidation_site(collection: bpy.types.Collection | None = None) -> dict[str, Any]:
    """Ch.2 (2.3.2): Vacuum pump station, horizontal perforated collector manifold, mud cutoff trench, airtight HDPE membrane & PVD grid."""
    col = collection or get_or_create_collection("Vacuum_Consolidation")
    objs = generate_vertical_drain_grid(rows=3, cols=6, spacing_m=1.42, drain_length_m=8.0, collection=col)
    surcharge = objs[-1]
    bpy.data.objects.remove(surcharge, do_unlink=True)  # Vacuum site uses airtight HDPE membrane + pump skid!

    memb_mat = make_material("Mat_HDPE_Membrane", (0.02, 0.28, 0.56, 0.68), roughness=0.14, transmission=0.45, style="water")
    trench_mat = make_material("Mat_MudCutoffTrench", (0.18, 0.16, 0.12, 1.0), roughness=0.78, style="soil_mud")
    pump_mat = make_material("Mat_PumpBlue", (0.03, 0.36, 0.68, 1.0), roughness=0.34, metallic=0.45, style="painted_metal")
    skid_mat = make_material("Mat_SkidDark", (0.08, 0.09, 0.11, 1.0), roughness=0.45, metallic=0.7, style="painted_metal")
    tank_mat = make_material("Mat_SeparatorRed", (0.68, 0.12, 0.06, 1.0), roughness=0.35, metallic=0.4, style="painted_metal")

    memb = _add_box("Airtight_HDPE_Membrane", (0.8, 2.4, 0.62), (9.8, 5.2, 0.08), col, memb_mat, bevel=0.01)
    cutoff_trench = _add_box("Perimeter_Bentonite_CutoffTrench", (0.8, -0.05, -0.35), (10.2, 0.45, 0.85), col, trench_mat, bevel=0.01)
    # Vacuum Pump Skid at (-5.6, 1.4, 0.0)
    pump_root = bpy.data.objects.new("Vacuum_Pump_Skid", None)
    pump_root.location = (-5.6, 1.4, 0.0)
    col.objects.link(pump_root)
    _attach(_add_box("Pump_Frame", (-5.6, 1.4, 0.15), (2.4, 1.6, 0.25), col, skid_mat, bevel=0.02), pump_root)
    _attach(_add_cylinder("Vacuum_Separator_Tank", 0.42, 1.85, (-6.2, 1.4, 1.15), col, tank_mat, 20), pump_root)
    _attach(_add_cylinder("WaterRing_VacuumPump", 0.32, 1.25, (-5.1, 1.4, 0.72), col, pump_mat, 18, rotation_rad=(0.0, math.pi * 0.5, 0.0)), pump_root)
    _attach(_add_cylinder("Suction_Header_Pipe", 0.10, 2.6, (-4.1, 1.4, 0.42), col, pump_mat, 14, rotation_rad=(0.0, math.pi * 0.5, 0.0)), pump_root)
    arrows = build_3d_arrows([((-2.5, 0.05, 0.9), (-1.2, 0.05, 0.65)), ((4.2, 0.05, 0.9), (2.8, 0.05, 0.65))], (0.12, 0.72, 0.98, 1.0), 0.055, "VacuumSuction", col)
    return {"membrane": memb, "trench": cutoff_trench, "pump": pump_root, "arrows": arrows, "drains": objs[:-1]}


def build_diaphragm_trench_or_barrette_rig(mode: str = "barrette", collection: bpy.types.Collection | None = None, showcase_mode: bool = False) -> dict[str, Any]:
    """Ch.3 (3.4) Bentonite Slurry Trench OR Ch.5 (5.5) Diaphragm/Barrette Wall with Grab Bucket, Stop-End & Dual Tremie Pipes."""
    col = collection or get_or_create_collection("Diaphragm_Or_Trench")
    guide_mat = make_material("Mat_GuideWall", (0.34, 0.36, 0.38, 1.0), roughness=0.76, style="concrete")
    slurry_mat = make_material("Mat_BentoniteTrench", (0.20, 0.36, 0.24, 0.76), roughness=0.22, transmission=0.35, style="water")
    backfill_mat = make_material("Mat_CutoffBackfill", (0.26, 0.32, 0.28, 1.0), roughness=0.80, style="soil_clay")
    conc_mat = make_material("Mat_BarretteConcrete", (0.38, 0.40, 0.42, 1.0), roughness=0.72, style="concrete")
    stop_mat = make_material("Mat_StopEndRed", (0.76, 0.14, 0.08, 1.0), roughness=0.34, metallic=0.82, style="painted_metal")
    tremie_mat = make_material("Mat_TremieOrange", (0.85, 0.36, 0.02, 1.0), roughness=0.35, metallic=0.72, style="painted_metal")
    grab_mat = make_material("Mat_GrabDark", (0.12, 0.14, 0.17, 1.0), roughness=0.40, metallic=0.82, style="raw_steel")

    crane = build_crawler_crane(location=(-3.8, 2.2, 0.0), boom_tip_offset=(4.2, -2.0, 10.6), collection=col, showcase_mode=showcase_mode)
    if not showcase_mode:
        build_slurry_plant(location=(5.4, 3.6, 0.0), collection=col)

    guide_l = _add_box("Guide_Wall_Front", (0.0, -0.35, 0.22), (7.6 if showcase_mode else 10.2, 0.24, 0.44), col, guide_mat, bevel=0.01)
    guide_r = _add_box("Guide_Wall_Back", (0.0, 0.95, 0.22), (7.6 if showcase_mode else 10.2, 0.24, 0.44), col, guide_mat, bevel=0.01)

    grab = bpy.data.objects.new("Clamshell_Grab_Bucket", None)
    grab_z = 2.4 if showcase_mode else -1.8
    grab.location = (0.4, 0.2, grab_z)
    col.objects.link(grab)
    _attach(_add_box("Grab_KellyFrame", (0.4, 0.2, grab_z + 1.8), (0.95, 0.65, 2.8), col, grab_mat, bevel=0.02), grab)
    _attach(_add_box("Grab_JawLeft", (0.0, 0.2, grab_z + 0.15), (0.65, 0.72, 1.1), col, tremie_mat, rotation_rad=(0.0, 0.22, 0.0), bevel=0.015), grab)
    _attach(_add_box("Grab_JawRight", (0.8, 0.2, grab_z + 0.15), (0.65, 0.72, 1.1), col, tremie_mat, rotation_rad=(0.0, -0.22, 0.0), bevel=0.015), grab)
    if showcase_mode:
        return {"crane": crane["root"], "grab": grab, "panels": [guide_l, guide_r]}

    panel_mat = backfill_mat if mode == "bentonite" else conc_mat
    panel_1 = _add_box("Primary_Completed_Panel", (-2.6, 0.08, -4.6), (3.8, 0.78, 9.2), col, panel_mat, bevel=0.015)
    trench_slurry = _add_box("Active_Slurry_Trench", (1.6, 0.08, -4.4), (4.6, 0.74, 8.8), col, slurry_mat, bevel=0.0)

    extras: list[bpy.types.Object] = []
    if mode == "barrette":
        extras.append(_add_cylinder("StopEnd_Tube_1", 0.36, 9.6, (-0.7, 0.06, -4.5), col, stop_mat, 18))
        extras.append(_add_cylinder("StopEnd_Tube_2", 0.36, 9.6, (3.8, 0.06, -4.5), col, stop_mat, 18))
        extras.append(_add_box("Barrette_Rebar_PanelCage", (1.6, 0.08, -4.0), (3.2, 0.42, 8.4), col, grab_mat, bevel=0.0))
        for tx in (0.6, 2.5):
            extras.append(_add_cylinder(f"Barrette_Tremie_{int(tx*10)}", 0.14, 9.8, (tx, 0.04, -3.1), col, tremie_mat, 14))
            extras.append(_add_cone(f"Barrette_Hopper_{int(tx*10)}", 0.22, 0.55, 0.65, (tx, 0.04, 2.0), col, tremie_mat, 16))

    return {"crane": crane["root"], "grab": grab, "panels": [guide_l, guide_r, panel_1, trench_slurry, *extras]}


def build_vibratory_and_steel_pile_rig(mode: str = "vibro", collection: bpy.types.Collection | None = None, showcase_mode: bool = False) -> dict[str, Any]:
    """Ch.4 (4.1.5) Vibratory Pile Hammer OR Ch.4 (4.3) Steel Tubular & H-Section Piles with Epoxy Splash Protection."""
    col = collection or get_or_create_collection("Vibro_And_Steel_Piles")
    steel_mat = make_material("Mat_PipeSteel", (0.24, 0.28, 0.33, 1.0), roughness=0.34, metallic=0.88, style="raw_steel")
    epoxy_mat = make_material("Mat_EpoxyBlue", (0.02, 0.38, 0.72, 1.0), roughness=0.28, metallic=0.35, style="painted_metal")
    orange_mat = make_material("Mat_VibroOrange", (0.82, 0.32, 0.02, 1.0), roughness=0.34, metallic=0.45, style="painted_metal")
    splice_mat = make_material("Mat_SpliceYellow", (0.82, 0.58, 0.04, 1.0), roughness=0.32, metallic=0.75, style="painted_metal")
    conc_mat = make_material("Mat_ConcretePlug", (0.34, 0.36, 0.38, 1.0), roughness=0.75, style="concrete")

    crane = build_crawler_crane(location=(-3.9, 1.9, 0.0), boom_tip_offset=(3.9, -1.85, 11.2), collection=col, showcase_mode=showcase_mode)
    vibro_hammer = _add_box("HighFreq_Vibratory_Hammer", (0.0, 0.04, 4.4), (1.18, 0.94, 1.58), col, orange_mat, bevel=0.04)
    _attach(_add_cylinder("Vibro_HydraulicClamp", 0.32, 0.55, (0.0, 0.04, 3.42), col, steel_mat, 18), vibro_hammer)

    if mode == "vibro":
        if showcase_mode:
            pile = _add_cylinder("Driven_Vibro_Pile", 0.34, 3.6, (0.0, 0.04, 1.8), col, steel_mat, 24)
            collar = _add_cylinder("Vibro_GroundGuideCollar", 0.68, 0.22, (0.0, 0.04, 0.11), col, splice_mat, 22)
            return {"crane": crane["root"], "hammer": vibro_hammer, "pile": pile, "extras": [collar]}
        pile = _add_cylinder("Driven_Vibro_Pile", 0.34, 10.6, (0.0, 0.04, -1.6), col, steel_mat, 22)
        halo = _add_cylinder("Liquefaction_Sand_Halo", 0.72, 1.8, (0.0, 0.04, -5.8), col, splice_mat, 20)
        return {"crane": crane["root"], "hammer": vibro_hammer, "pile": pile, "extras": [halo]}

    # Steel H + Pipe Piles mode (Ch.4 4.3)
    guide_frame = _add_box("SteelPile_GuideFrame", (0.0, 0.25, 0.55), (6.4, 1.1, 0.22), col, orange_mat, bevel=0.015)
    pipe_piles = []
    for px in (-1.8, 0.0, 1.8):
        if px == 1.8:
            p_obj = _add_h_beam("Steel_HPile_350", 11.4, 0.44, 0.44, (px, 0.04, -4.6), "Z", col, steel_mat)
        else:
            p_obj = _add_cylinder(f"Steel_PipePile_{int(px*10)}", 0.36, 11.4, (px, 0.04, -4.6), col, steel_mat, 24)
        epoxy = _add_cylinder(f"SplashZone_Epoxy_{int(px*10)}", 0.39, 2.2, (px, 0.04, -1.5), col, epoxy_mat, 20)
        ring = _add_cylinder(f"BackingRing_Splice_{int(px*10)}", 0.40, 0.26, (px, 0.04, -4.2), col, splice_mat, 20)
        plug = _add_cylinder(f"Concrete_HeadPlug_{int(px*10)}", 0.30, 0.75, (px, 0.04, 1.2), col, conc_mat, 18)
        pipe_piles.extend([p_obj, epoxy, ring, plug])
    return {"crane": crane["root"], "hammer": vibro_hammer, "pile": pipe_piles[0], "extras": [guide_frame, *pipe_piles]}


def build_pc_sheet_pile_and_seal_plug(mode: str = "pc_sheet", collection: bpy.types.Collection | None = None) -> dict[str, Any]:
    """Ch.5 (5.4) Prestressed Concrete Sheet Piles + Water Jetting; Ch.5 (5.7) Underwater Seal Plug; Ch.6 (6.3) PLAXIS FEM Concept."""
    col = collection or get_or_create_collection("Specialized_Excavation")
    conc_mat = make_material("Mat_PrecastPCSheet", (0.36, 0.38, 0.40, 1.0), roughness=0.72, style="concrete")
    blue_mat = make_material("Mat_GuideSteelBlue", (0.02, 0.35, 0.68, 1.0), roughness=0.35, metallic=0.6, style="painted_metal")
    jet_mat = make_material("Mat_WaterJet", (0.08, 0.65, 0.96, 0.75), roughness=0.1, emission=(0.15, 0.65, 0.98, 1.0), emission_strength=1.2, style="plain")
    seal_mat = make_material("Mat_SealGreen", (0.06, 0.68, 0.38, 1.0), roughness=0.6, style="soilcrete" if False else "concrete")
    tremie_mat = make_material("Mat_TremieOrange", (0.85, 0.36, 0.02, 1.0), roughness=0.35, metallic=0.72, style="painted_metal")
    water_mat = make_material("Mat_FloodWater", (0.03, 0.34, 0.68, 0.48), roughness=0.08, transmission=0.68, style="water")

    objs: list[bpy.types.Object] = []
    if mode == "pc_sheet":
        crane = build_crawler_crane(location=(-4.6, 2.0, 0.0), boom_tip_offset=(5.2, -1.9, 10.6), collection=col)
        objs.append(_add_box("PCSheet_GuideFrame", (0.0, 0.25, 0.85), (8.2, 1.15, 0.26), col, blue_mat, bevel=0.015))
        for idx in range(6):
            x = -2.5 + idx * 0.98
            top_z = 2.4 if idx == 5 else -3.6
            objs.append(_add_box(f"SW500_PC_SheetPile_{idx+1}", (x, 0.04, top_z), (0.90, 0.36, 8.8), col, conc_mat, bevel=0.015))
            if idx < 5:
                objs.append(_add_cylinder(f"ShearKey_GroutSeal_{idx+1}", 0.075, 8.6, (x + 0.48, 0.04, -3.6), col, seal_mat, 10))
            if idx == 5:
                # External high-pressure water jetting pipes + active tip fan
                for dx_j in (-0.48, 0.48):
                    objs.append(_add_cylinder(f"WaterJetPipe_{dx_j}", 0.05, 9.2, (x + dx_j, 0.04, 2.4), col, jet_mat, 10))
                objs.append(_add_cylinder("WaterJet_ToeFan", 0.95, 0.65, (x, 0.04, -2.1), col, jet_mat, 18))
        return {"crane": crane["root"], "active_pile": objs[-4], "objs": objs}

    if mode == "seal_plug":
        # Flooded sheet-piled cofferdam with temporary trestle & 3 simultaneous Tremie pipes pouring bottom seal plug
        objs.extend(generate_sheet_pile_wall(7.2, 10.2, -3.8, y_start=0.04, collection=col))
        objs.extend(generate_sheet_pile_wall(7.2, 10.2, 3.8, y_start=0.04, collection=col))
        steel_mat = make_material("Mat_SheetPile", (0.18, 0.22, 0.27, 1.0), roughness=0.38, metallic=0.86, style="raw_steel")
        objs.append(_add_box("Cofferdam_RearWall", (0.0, 7.24, -4.5), (7.6, 0.24, 10.2), col, steel_mat, bevel=0.015))
        objs.append(_add_box("Underwater_Concrete_SealPlug", (0.0, 3.64, -5.2), (7.45, 7.05, 1.35), col, conc_mat, bevel=0.02))
        objs.append(_add_box("Cofferdam_FloodWater", (0.0, 3.64, -2.6), (7.4, 7.0, 3.6), col, water_mat, bevel=0.0))
        objs.append(_add_box("Tremie_WorkTrestle", (0.0, 2.2, 0.32), (8.4, 1.4, 0.24), col, blue_mat, bevel=0.015))
        for tx in (-2.0, 0.0, 2.0):
            objs.append(_add_cylinder(f"SealPlug_Tremie_{int(tx)}", 0.14, 5.4, (tx, 0.25, -2.1), col, tremie_mat, 14))
            objs.append(_add_cone(f"SealPlug_Hopper_{int(tx)}", 0.20, 0.55, 0.65, (tx, 0.25, 0.72), col, tremie_mat, 16))
        objs.extend(build_3d_arrows([((-1.6, 0.04, -7.2), (-1.6, 0.04, -5.9)), ((1.6, 0.04, -7.2), (1.6, 0.04, -5.9))], (0.94, 0.16, 0.06, 1.0), 0.07, "UpliftBuoyancy", col))
        return {"objs": objs}

    # Ch.6 PLAXIS Staged FEM Concept (deflected wall plates + surface settlement + concept struts)
    plate_mat = make_material("Mat_FEM_PlateAlert", (0.88, 0.26, 0.04, 0.85), roughness=0.35, transmission=0.25, style="painted_metal")
    mesh_mat = make_material("Mat_FEM_MeshGrid", (0.04, 0.55, 0.92, 1.0), roughness=0.3, emission=(0.04, 0.45, 0.88, 1.0), emission_strength=0.6, style="plain")
    objs.append(_add_box("FEM_Deflected_WallLeft", (-3.55, 3.6, -4.4), (0.28, 7.1, 9.6), col, plate_mat, rotation_rad=(0.0, -0.05, 0.0), bevel=0.015))
    objs.append(_add_box("FEM_Deflected_WallRight", (3.55, 3.6, -4.4), (0.28, 7.1, 9.6), col, plate_mat, rotation_rad=(0.0, 0.05, 0.0), bevel=0.015))
    objs.append(_add_h_beam("FEM_Strut_Phase2", 7.2, 0.34, 0.34, (0.0, 2.0, -1.5), "X", col, mesh_mat))
    objs.append(_add_h_beam("FEM_Strut_Phase3", 7.2, 0.34, 0.34, (0.0, 2.0, -3.5), "X", col, mesh_mat))
    return {"objs": objs}


def build_anchor_drill_jack_rig(
    location: tuple[float, float, float] = (0.0, 0.0, 0.0),
    collection: bpy.types.Collection | None = None,
) -> dict[str, Any]:
    """Ch.5 (5.6): Crawler inclined ground anchor drilling rig (20 deg feed beam) + center-hole tensioning jack."""
    col = collection or get_or_create_collection("Anchor_Drill_Jack")
    blue_mat = make_material("Mat_AnchorRigBlue", (0.04, 0.24, 0.56, 1.0), roughness=0.35, metallic=0.45, style="painted_metal")
    orange_mat = make_material("Mat_AnchorRigOrange", (0.85, 0.34, 0.02, 1.0), roughness=0.35, metallic=0.45, style="painted_metal")
    steel_mat = make_material("Mat_AnchorSteel", (0.28, 0.32, 0.36, 1.0), roughness=0.32, metallic=0.88, style="raw_steel")

    lx, ly, lz = location
    objs: list[bpy.types.Object] = []
    chassis = _add_box("AnchorRig_Body", (lx, ly, lz + 0.85), (1.45, 2.1, 0.85), col, blue_mat, bevel=0.02)
    objs.extend(_build_crawler_tracks("AnchorRig", chassis, (lx, ly, lz), track_len=2.6, gauge_y=1.55, track_w=0.36, track_h=0.42, col=col))
    cab = _add_box("AnchorRig_PowerPack", (lx, ly - 0.55, lz + 1.55), (1.1, 0.9, 0.65), col, orange_mat, bevel=0.02)
    mast = _add_box("AnchorRig_FeedMast", (lx + 0.55, ly + 0.1, lz + 2.35), (0.34, 0.34, 4.4), col, orange_mat, rotation_rad=(0.0, math.radians(-22.0), 0.0), bevel=0.015)
    drill_rod = _add_cylinder("AnchorRig_DrillRod", 0.07, 5.4, (lx + 0.85, ly + 0.1, lz + 1.95), col, steel_mat, 14)
    drill_rod.rotation_euler = (0.0, math.radians(-22.0), 0.0)
    jack = _add_cylinder("CenterHole_HydraulicJack", 0.24, 0.65, (lx - 1.4, ly + 0.2, lz + 0.38), col, blue_mat, 18)
    jack.rotation_euler = (0.0, math.radians(90.0), 0.0)
    objs.extend([chassis, cab, mast, drill_rod, jack])
    return {"root": chassis, "objs": objs}


def build_pile_qc_kit(
    location: tuple[float, float, float] = (0.0, 0.0, 0.0),
    collection: bpy.types.Collection | None = None,
    showcase_mode: bool = False,
) -> dict[str, Any]:
    """Ch.4 (4.2.7.3): Ultrasonic CSL probes, Kentledge static load reaction frame with counterweights, hydraulic jack & Osterberg O-cell."""
    col = collection or get_or_create_collection("Pile_QC_Equipment")
    conc_mat = make_material("Mat_QC_PileConc", (0.42, 0.44, 0.46, 0.85 if showcase_mode else 0.72), roughness=0.72, transmission=0.0 if showcase_mode else 0.22, style="concrete")
    blue_mat = make_material("Mat_QC_FrameBlue", (0.03, 0.28, 0.65, 1.0), roughness=0.35, metallic=0.65, style="painted_metal")
    red_mat = make_material("Mat_QC_OcellRed", (0.78, 0.08, 0.04, 1.0), roughness=0.32, metallic=0.75, style="painted_metal")
    tube_mat = make_material("Mat_QC_SonicTube", (0.04, 0.62, 0.96, 1.0), roughness=0.25, metallic=0.5, style="raw_steel")
    cw_mat = make_material("Mat_QC_Kentledge", (0.30, 0.32, 0.35, 1.0), roughness=0.78, style="concrete")

    lx, ly, lz = location
    objs: list[bpy.types.Object] = []
    if showcase_mode:
        # Realistic Kentledge Static Load Test Rig + Dial Gauge Reference Beam + Pile Cap flush at z=0!
        cap = _add_cylinder("StaticTest_PileCap", 0.62, 0.55, (lx, ly, lz + 0.275), col, conc_mat, 28)
        jack = _add_cylinder("StaticLoad_HydraulicJack", 0.28, 0.55, (lx, ly, lz + 0.82), col, red_mat, 20)
        beam = _add_box("StaticLoad_ReactionBeam", (lx, ly, lz + 1.38), (5.2, 0.75, 0.52), col, blue_mat, bevel=0.02)
        ref_beam = _add_box("DialGauge_RefBeam", (lx, ly - 0.85, lz + 0.48), (4.8, 0.14, 0.14), col, tube_mat, bevel=0.005)
        objs.extend([cap, jack, beam, ref_beam])
        for rx_p in (-2.1, 2.1):
            objs.append(_add_box(f"RefBeam_Support_{int(rx_p*10)}", (lx + rx_p, ly - 0.85, lz + 0.22), (0.24, 0.24, 0.44), col, cw_mat, bevel=0.01))
        for tier in range(2):
            for bx in (-1.45, 0.0, 1.45):
                objs.append(_add_box(f"Kentledge_Block_{tier}_{int(bx*10)}", (lx + bx, ly, lz + 1.92 + tier * 0.58), (1.32, 1.35, 0.52), col, cw_mat, bevel=0.02))
        for tx in (-2.2, 2.2):
            objs.append(_add_box(f"StaticTest_CribbingPier_{int(tx*10)}", (lx + tx, ly, lz + 0.56), (0.85, 1.15, 1.12), col, cw_mat, bevel=0.02))
        # Ultrasonic telemetry tablet box + concrete test cube specimen
        objs.append(_add_box("Ultrasonic_AnalyzerUnit", (lx - 1.4, ly - 1.35, lz + 0.22), (0.58, 0.42, 0.44), col, blue_mat, bevel=0.015))
        objs.append(_add_box("Concrete_TestCube_150", (lx + 1.4, ly - 1.35, lz + 0.18), (0.36, 0.36, 0.36), col, cw_mat, bevel=0.01))
        return {"root": cap, "objs": objs}

    pile = _add_cylinder("QC_Test_PileShaft", 0.52, 8.2, (lx, ly, lz - 3.8), col, conc_mat, 24)
    beam = _add_box("StaticLoad_ReactionBeam", (lx, ly, lz + 0.75), (4.6, 0.68, 0.45), col, blue_mat, bevel=0.02)
    jack = _add_cylinder("StaticLoad_HydraulicJack", 0.28, 0.48, (lx, ly, lz + 0.35), col, red_mat, 18)
    ocell = _add_cylinder("Osterberg_BiDirectional_Cell", 0.49, 0.34, (lx, ly, lz - 7.1), col, red_mat, 20)
    objs.extend([pile, beam, jack, ocell])
    for tx in (-0.28, 0.28):
        objs.append(_add_cylinder(f"SonicTube_{int(tx*100)}", 0.04, 8.6, (lx + tx, ly, lz - 3.7), col, tube_mat, 12))
    objs.extend(build_3d_arrows([((lx + 0.7, ly, lz - 6.8), (lx + 0.7, ly, lz - 5.5)), ((lx + 0.7, ly, lz - 7.3), (lx + 0.7, ly, lz - 8.3))], (0.95, 0.55, 0.05, 1.0), 0.055, "OcellLoad", col))
    return {"root": pile, "objs": objs}


def build_topdown_kingpost_and_defects(
    mode: str = "topdown",
    collection: bpy.types.Collection | None = None,
) -> dict[str, Any]:
    """Ch.5 (5.2.3.3) Top-Down Concrete Slabs & Kingposts OR Ch.4/Ch.5 Defect Models."""
    col = collection or get_or_create_collection("TopDown_And_Defects")
    conc_mat = make_material("Mat_TD_Conc", (0.38, 0.40, 0.43, 1.0), roughness=0.72, style="concrete")
    steel_mat = make_material("Mat_TD_Kingpost", (0.04, 0.28, 0.62, 1.0), roughness=0.35, metallic=0.80, style="painted_metal")
    warn_mat = make_material("Mat_HazardAlert", (0.85, 0.14, 0.04, 0.85), roughness=0.45, style="plain")
    objs: list[bpy.types.Object] = []

    if mode == "pile_defect":
        # Visualizes necking, rebar uplift & toe sediment
        objs.append(_add_cylinder("Defect_UpperShaft", 0.50, 4.2, (0.0, 0.2, -2.1), col, conc_mat, 22))
        objs.append(_add_cylinder("Defect_Necking_Zone", 0.26, 1.1, (0.0, 0.2, -4.6), col, warn_mat, 18))
        objs.append(_add_cylinder("Defect_LowerShaft", 0.50, 3.8, (0.0, 0.2, -7.0), col, conc_mat, 22))
        objs.append(_add_cylinder("Defect_SoftMud_Toe", 0.58, 0.75, (0.0, 0.2, -9.2), col, warn_mat, 18))
        objs.append(generate_rebar_cage(pile_diameter_m=0.88, cage_length_m=7.5, center_xy=(0.0, 0.2), top_z=0.5, collection=col))
        return {"objs": objs}

    if mode == "slope_cut":
        # Open-cut sloped excavation + sump pump dewatering
        objs.append(_add_box("OpenCut_SumpPump", (2.4, 2.5, -3.5), (0.65, 0.65, 0.85), col, steel_mat, bevel=0.02))
        objs.append(_add_cylinder("Sump_DischargePipe", 0.08, 4.4, (3.1, 2.5, -1.6), col, steel_mat, 12))
        objs[-1].rotation_euler = (0.0, math.radians(-28.0), 0.0)
        return {"objs": objs}

    # Default Top-Down: Diaphragm wall + Permanent ground/B1 slab bracing + Kingposts
    objs.append(_add_box("TD_WallLeft", (-3.7, 3.6, -4.8), (0.45, 7.2, 10.2), col, conc_mat, bevel=0.02))
    objs.append(_add_box("TD_WallRight", (3.7, 3.6, -4.8), (0.45, 7.2, 10.2), col, conc_mat, bevel=0.02))
    objs.append(_add_box("TD_Slab_Ground", (0.0, 3.6, 0.15), (7.1, 6.8, 0.32), col, conc_mat, bevel=0.02))
    objs.append(_add_box("TD_Slab_Basement1", (0.0, 3.6, -2.55), (7.1, 6.8, 0.28), col, conc_mat, bevel=0.02))
    for kx in (-1.65, 1.65):
        for ky in (1.5, 5.2):
            objs.append(_add_box(f"Kingpost_H_{int(kx*10)}_{int(ky)}", (kx, ky, -3.6), (0.32, 0.32, 8.8), col, steel_mat, bevel=0.015))
    return {"objs": objs}


# ---------------------------------------------------------------------------
# 15. Dedicated True-to-Nature Textbook Figure Models (Ch.1-Ch.6)
# ---------------------------------------------------------------------------
FIGURE_MODEL_CODES = [
    "fig_three_phase_soil",
    "fig_grain_sieve_curve",
    "st_strip_foundation",
    "st_raft_foundation",
    "fig_proctor_compaction",
    "st_geotextile_sand_cushion",
    "st_sand_pile_cluster",
    "st_bamboo_melaleuca_piles",
    "st_jet_grout_nozzle",
    "st_precast_pile_splice",
    "st_plaxis_fem_mesh",
]


def build_figure_model(code: str, collection: bpy.types.Collection | None = None) -> list[bpy.types.Object]:
    """Build domain-accurate 3D textbook diagram models so clicking any book figure reflects its true physical essence."""
    col = collection or get_or_create_collection("Figure_Showcase")
    objs: list[bpy.types.Object] = []

    base_mat = make_material("Mat_LabPlate", (0.14, 0.17, 0.21, 1.0), roughness=0.45, metallic=0.55, style="painted_metal")
    brass_mat = make_material("Mat_LabBrass", (0.76, 0.56, 0.14, 1.0), roughness=0.28, metallic=0.86, style="raw_steel")
    steel_mat = make_material("Mat_LabSteel", (0.38, 0.42, 0.48, 1.0), roughness=0.26, metallic=0.88, style="raw_steel")
    conc_mat = make_material("Mat_FigConcrete", (0.40, 0.42, 0.45, 1.0), roughness=0.72, style="concrete")
    sand_mat = make_material("Mat_FigSand", (0.62, 0.48, 0.22, 1.0), roughness=0.86, style="soil_sand")
    clay_mat = make_material("Mat_FigSoftClay", (0.28, 0.24, 0.20, 1.0), roughness=0.86, style="soil_clay")
    soil_grain_mat = make_material("Mat_MineralGrain", (0.54, 0.36, 0.14, 1.0), roughness=0.80, style="soil_clay")
    water_mat = make_material("Mat_PoreWater", (0.04, 0.48, 0.88, 0.68), roughness=0.08, transmission=0.0, style="plain")
    air_mat = make_material("Mat_PoreAir", (0.82, 0.92, 0.98, 0.28), roughness=0.10, transmission=0.0, style="plain")
    blue_accent = make_material("Mat_DiagramBlue", (0.04, 0.44, 0.86, 1.0), roughness=0.30, metallic=0.35, style="painted_metal")
    orange_accent = make_material("Mat_DiagramOrange", (0.90, 0.36, 0.04, 1.0), roughness=0.32, metallic=0.35, style="painted_metal")
    green_accent = make_material("Mat_DiagramGreen", (0.06, 0.62, 0.34, 1.0), roughness=0.45, style="painted_metal")

    if code == "fig_three_phase_soil":
        # Hình 1.1: Cutaway soil cylinder showing discrete packed solid soil grains + blue pore water + air + V_s/V_w/V_a phase column
        objs.append(_add_box("PhaseLab_Base", (0.0, 0.0, 0.12), (6.2, 3.2, 0.24), col, base_mat, bevel=0.02))
        # Left: packed discrete mineral grains + water + air cylinder
        for gi in range(22):
            ang = gi * 2.399
            rad = 0.25 + 0.72 * ((gi % 5) / 5.0)
            gx = -1.35 + rad * math.cos(ang)
            gy = rad * math.sin(ang)
            gz = 0.52 + (gi // 7) * 0.46
            bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.22 + (gi % 3) * 0.05, location=(gx, gy, gz))
            sp = bpy.context.active_object
            sp.name = f"Mineral_SoilGrain_{gi}"
            objs.append(_link_obj(sp, col, soil_grain_mat))
        objs.append(_add_cylinder("Soil_WaterZone", 1.15, 1.10, (-1.35, 0.0, 2.25), col, water_mat, 28))
        objs.append(_add_cylinder("Soil_AirVoidZone", 1.15, 0.95, (-1.35, 0.0, 3.28), col, air_mat, 28))
        objs.append(_add_cylinder("Phase_VesselRing", 1.22, 0.12, (-1.35, 0.0, 3.80), col, steel_mat, 28))
        # Right: idealized Vs / Vw / Va proportional bars
        objs.append(_add_box("Diagram_SolidPhase_Vs", (1.45, 0.0, 1.14), (1.35, 1.35, 1.80), col, soil_grain_mat, bevel=0.02))
        objs.append(_add_box("Diagram_WaterPhase_Vw", (1.45, 0.0, 2.52), (1.35, 1.35, 0.96), col, water_mat, bevel=0.02))
        objs.append(_add_box("Diagram_AirPhase_Va", (1.45, 0.0, 3.38), (1.35, 1.35, 0.76), col, air_mat, bevel=0.02))

    elif code == "fig_grain_sieve_curve":
        # Hình 1.2: Stacked laboratory test sieves + sorted soil grains + 3D cumulative S-gradation curve
        objs.append(_add_box("SieveLab_Table", (0.0, 0.0, 0.12), (7.0, 3.4, 0.24), col, base_mat, bevel=0.02))
        sieve_radii = [0.95, 0.95, 0.95, 0.95]
        for idx in range(4):
            sz = 0.55 + idx * 0.88
            objs.append(_add_cylinder(f"Brass_SieveRim_{idx}", sieve_radii[idx], 0.42, (-1.75, 0.0, sz), col, brass_mat, 28))
            objs.append(_add_cylinder(f"Sieve_MeshPlate_{idx}", 0.88, 0.04, (-1.75, 0.0, sz - 0.14), col, steel_mat, 24))
            # Larger retained particles at upper sieves, fine particles below
            grain_r = 0.06 + idx * 0.045
            for gi in range(6):
                a = gi * math.pi / 3.0
                bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=grain_r, location=(-1.75 + 0.42 * math.cos(a), 0.42 * math.sin(a), sz + 0.04))
                objs.append(_link_obj(bpy.context.active_object, col, sand_mat if idx < 2 else soil_grain_mat))
        # Semi-log chart backplate + rising 3D S-curve gradation points
        objs.append(_add_box("Gradation_ChartBoard", (1.65, 0.35, 2.05), (3.4, 0.16, 3.4), col, conc_mat, bevel=0.02))
        pts = [(0.25 + t * 0.35, 0.18, 0.65 + (1.0 / (1.0 + math.exp(-(t - 4.0)))) * 2.8) for t in range(9)]
        for i in range(len(pts) - 1):
            objs.append(_add_strut_between(f"Sieve_CurveSeg_{i}", pts[i], pts[i + 1], 0.06, col, orange_accent, 10))
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.09, location=pts[i])
            objs.append(_link_obj(bpy.context.active_object, col, blue_accent))

    elif code == "st_strip_foundation":
        # Hình 1.4, 1.5: Orthogonal RC 2-way T-strip foundation beams + columns + upward soil bearing reaction arrows
        objs.append(_add_box("Strip_SoilPad", (0.0, 0.0, 0.15), (6.8, 6.8, 0.30), col, sand_mat, bevel=0.02))
        objs.append(_add_box("Strip_FootingX", (0.0, 0.0, 0.55), (6.2, 1.45, 0.50), col, conc_mat, bevel=0.02))
        objs.append(_add_box("Strip_FootingY", (0.0, 0.0, 0.55), (1.45, 6.2, 0.50), col, conc_mat, bevel=0.02))
        objs.append(_add_box("Strip_StemBeamX", (0.0, 0.0, 1.15), (6.0, 0.45, 0.72), col, conc_mat, bevel=0.02))
        objs.append(_add_box("Strip_StemBeamY", (0.0, 0.0, 1.15), (0.45, 6.0, 0.72), col, conc_mat, bevel=0.02))
        for cx, cy in ((0.0, 0.0), (-2.2, 0.0), (2.2, 0.0), (0.0, -2.2), (0.0, 2.2)):
            objs.append(_add_box(f"Strip_Col_{int(cx)}_{int(cy)}", (cx, cy, 2.05), (0.50, 0.50, 1.35), col, conc_mat, bevel=0.015))
        objs.extend(build_3d_arrows([((-1.6, -1.6, 2.7), (-1.6, -1.6, 1.0)), ((0.0, 0.0, 3.2), (0.0, 0.0, 2.75)), ((1.6, 1.6, 2.7), (1.6, 1.6, 1.0))], (0.92, 0.22, 0.04, 1.0), 0.065, "StripLoad", col))

    elif code == "st_raft_foundation":
        # Hình 1.6, 1.7, 1.8: Ribbed Reinforced Concrete Raft Mat Foundation + grid of building columns
        objs.append(_add_box("Raft_BlindingBed", (0.0, 0.0, 0.10), (7.0, 7.0, 0.20), col, sand_mat, bevel=0.01))
        objs.append(_add_box("Raft_BaseMatSlab", (0.0, 0.0, 0.48), (6.5, 6.5, 0.56), col, conc_mat, bevel=0.025))
        for rx in (-2.0, 0.0, 2.0):
            objs.append(_add_box(f"Raft_StiffenerRibY_{int(rx)}", (rx, 0.0, 1.02), (0.42, 6.3, 0.54), col, conc_mat, bevel=0.015))
        for ry in (-2.0, 0.0, 2.0):
            objs.append(_add_box(f"Raft_StiffenerRibX_{int(ry)}", (0.0, ry, 1.02), (6.3, 0.42, 0.54), col, conc_mat, bevel=0.015))
        for cx in (-2.0, 0.0, 2.0):
            for cy in (-2.0, 0.0, 2.0):
                objs.append(_add_box(f"Raft_Col_{int(cx)}_{int(cy)}", (cx, cy, 2.15), (0.50, 0.50, 1.75), col, conc_mat, bevel=0.015))
                objs.append(_add_cylinder(f"Raft_ColRebar_{int(cx)}_{int(cy)}", 0.03, 0.55, (cx + 0.14, cy + 0.14, 3.15), col, steel_mat, 8))

    elif code == "fig_proctor_compaction":
        # Hình 2.1: Standard Proctor brass mold + drop rammer + compacted soil specimen + dry-density moisture parabolic curve
        objs.append(_add_box("Proctor_BasePlate", (0.0, 0.0, 0.14), (6.4, 3.4, 0.28), col, base_mat, bevel=0.02))
        objs.append(_add_cylinder("Proctor_MoldBody", 0.82, 1.55, (-1.55, 0.0, 1.06), col, brass_mat, 32))
        objs.append(_add_cylinder("Proctor_ExtensionCollar", 0.85, 0.65, (-1.55, 0.0, 2.16), col, brass_mat, 32))
        objs.append(_add_cylinder("Proctor_CompactedCore", 0.76, 1.60, (-1.55, 0.0, 1.12), col, soil_grain_mat, 28))
        objs.append(_add_cylinder("Proctor_RammerRod", 0.12, 1.85, (-1.55, 0.0, 3.35), col, steel_mat, 18))
        objs.append(_add_cylinder("Proctor_GuideSleeve", 0.24, 1.45, (-1.55, 0.0, 2.95), col, brass_mat, 20))
        # Dry density gamma_d vs water content curve peaking at w_opt
        objs.append(_add_box("Proctor_ChartPanel", (1.65, 0.35, 1.95), (3.2, 0.16, 3.1), col, conc_mat, bevel=0.02))
        pts = [(0.35 + i * 0.34, 0.20, 1.15 + 1.85 * (1.0 - ((i - 4.0) / 4.2) ** 2)) for i in range(9)]
        for i in range(len(pts) - 1):
            objs.append(_add_strut_between(f"Proctor_Curve_{i}", pts[i], pts[i + 1], 0.06, col, orange_accent, 10))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.14, location=pts[4])
        objs.append(_link_obj(bpy.context.active_object, col, green_accent))

    elif code == "st_geotextile_sand_cushion":
        # Hình 2.8, 2.10(p.47), 2.14: Soft clay base -> Woven Geotextile Sheet (wrapped anchor edges) -> Compacted Sand Cushion -> Embankment
        objs.append(_add_box("SoftClay_Base", (0.0, 0.0, 0.85), (7.6, 5.2, 1.70), col, clay_mat, bevel=0.02))
        objs.append(_add_box("Geotextile_WovenSheet", (0.0, 0.0, 1.76), (7.2, 4.9, 0.10), col, blue_accent, bevel=0.0))
        objs.append(_add_box("Geotextile_AnchorWrapL", (-3.55, 0.0, 2.15), (0.12, 4.9, 0.78), col, blue_accent, bevel=0.0))
        objs.append(_add_box("Geotextile_AnchorWrapR", (3.55, 0.0, 2.15), (0.12, 4.9, 0.78), col, blue_accent, bevel=0.0))
        objs.append(_add_trapezoid_prism("Compacted_SandCushion", 7.0, 6.2, 4.7, 1.15, (0.0, 0.0, 1.82), col, sand_mat))
        objs.append(_add_trapezoid_prism("Embankment_Fill", 5.8, 4.0, 4.3, 1.30, (0.0, 0.0, 2.98), col, soil_grain_mat))
        objs.extend(build_3d_arrows([((-1.2, 0.0, 4.8), (-1.8, 0.0, 2.0)), ((1.2, 0.0, 4.8), (1.8, 0.0, 2.0))], (0.90, 0.24, 0.05, 1.0), 0.07, "CushionDisp", col))

    elif code == "st_sand_pile_cluster":
        # Hình 2.10(p.72), 2.21, 2.23-2.26: Soft clay cutaway + 5 compacted Sand Piles + Drainage Blanket + Steel Casing Pipe w/ hinged conical shoe
        objs.append(_add_box("SandPile_SoftClayBlock", (0.0, 0.45, 1.9), (7.4, 4.2, 3.8), col, clay_mat, bevel=0.02))
        for cx in (-2.4, -1.2, 0.0, 1.2, 2.4):
            objs.append(_add_cylinder(f"SandPile_Col_{int(cx*10)}", 0.34, 3.85, (cx, -1.35, 1.92), col, sand_mat, 22))
        objs.append(_add_box("SandPile_DrainBlanket", (0.0, 0.1, 4.05), (7.5, 4.8, 0.45), col, sand_mat, bevel=0.02))
        # Openable hinged steel driving casing above center sand pile
        objs.append(_add_cylinder("SandPile_SteelCasing", 0.38, 3.2, (0.0, -1.35, 5.4), col, orange_accent, 24))
        objs.append(_add_cone("SandPile_HingedFlapTip", 0.38, 0.06, 0.55, (0.0, -1.35, 3.60), col, steel_mat, 18, rotation_rad=(math.pi, 0.0, 0.0)))
        objs.extend(build_3d_arrows([((-0.9, -1.35, 2.1), (-0.42, -1.35, 2.1)), ((0.9, -1.35, 2.1), (0.42, -1.35, 2.1))], (0.06, 0.68, 0.96, 1.0), 0.055, "SandDrainFlow", col))

    elif code == "st_bamboo_melaleuca_piles":
        # Hình 2.27, 2.29: Dense submerged segmented bamboo poles (Cọc tre) & melaleuca piles (Cọc tràm) flush along cutaway front face!
        objs.append(_add_box("Submerged_MudBed", (0.0, 0.85, 1.65), (6.8, 3.8, 3.3), col, clay_mat, bevel=0.02))
        objs.append(_add_box("Groundwater_Table", (0.0, 0.85, 3.35), (7.0, 4.0, 0.08), col, water_mat, bevel=0.0))
        for rx in range(6):
            for cy in range(3):
                px = -2.2 + rx * 0.88
                py = -1.08 + cy * 0.85
                objs.append(_add_cone(f"Bamboo_Pole_{rx}_{cy}", 0.065, 0.095, 3.25, (px, py, 1.72), col, green_accent, 14))
                for nz in (0.75, 1.55, 2.35):
                    objs.append(_add_cylinder(f"Bamboo_Node_{rx}_{cy}_{int(nz*10)}", 0.105, 0.07, (px, py, nz), col, brass_mat, 14))
        objs.append(_add_box("Bamboo_SandBed", (0.0, 0.55, 3.62), (6.4, 4.2, 0.44), col, sand_mat, bevel=0.02))
        objs.append(_add_box("Bamboo_WallFooting", (0.0, 0.55, 4.18), (4.6, 2.4, 0.68), col, conc_mat, bevel=0.02))

    elif code == "st_jet_grout_nozzle":
        # Hình 2.34, 2.35, 2.36: Triple/Double/Single-Fluid Coaxial Jet Grouting Monitor flaring high-velocity radial spray cones outward!
        objs.append(_add_box("Jet_BaseGround", (0.0, 0.0, 0.14), (6.2, 4.2, 0.28), col, clay_mat, bevel=0.02))
        objs.append(_add_cylinder("Jet_HardenedSoilcreteBase", 1.38, 2.35, (0.0, 0.0, 1.45), col, green_accent, 28))
        objs.append(_add_cylinder("Jet_CoaxialDrillRod", 0.14, 5.2, (0.0, 0.0, 2.85), col, steel_mat, 20))
        for side_s, ang_y in ((-1, -math.pi * 0.5), (1, math.pi * 0.5)):
            objs.append(_add_cone(f"Jet_AirWaterCut_{side_s}", 0.05, 0.36, 1.45, (side_s * 0.78, 0.0, 3.85), col, water_mat, 20, rotation_rad=(0.0, ang_y, 0.0)))
            objs.append(_add_cone(f"Jet_GroutSpray_{side_s}", 0.06, 0.44, 1.65, (side_s * 0.88, 0.0, 2.85), col, orange_accent, 20, rotation_rad=(0.0, ang_y, 0.0)))

    elif code == "st_precast_pile_splice":
        # Hình 4.1, 4.2-1, 4.2-2: Precast Square RC Pile + Exposed Corner Rebar Cage + Spiral Stirrups + Steel End-Plate Welded Splice (Bản mã đầu cọc)
        objs.append(_add_box("Splice_LowerConcPile", (0.0, 0.0, 1.15), (0.96, 0.96, 2.3), col, conc_mat, bevel=0.02))
        objs.append(_add_box("Splice_UpperConcPile", (0.0, 0.0, 3.85), (0.96, 0.96, 2.3), col, conc_mat, bevel=0.02))
        # Heavy Steel End Plates (Bản mã nối cọc) & Side Weld Plates
        objs.append(_add_box("Splice_LowerSteelCap", (0.0, 0.0, 2.38), (1.02, 1.02, 0.16), col, steel_mat, bevel=0.01))
        objs.append(_add_box("Splice_UpperSteelCap", (0.0, 0.0, 2.62), (1.02, 1.02, 0.16), col, steel_mat, bevel=0.01))
        objs.append(_add_box("Splice_WeldSeamGlow", (0.0, 0.0, 2.50), (1.06, 1.06, 0.09), col, orange_accent, bevel=0.005))
        for rx in (-0.36, 0.36):
            for ry in (-0.36, 0.36):
                objs.append(_add_cylinder(f"Pile_MainRebar_{int(rx*10)}_{int(ry*10)}", 0.045, 5.25, (rx, ry, 2.72), col, blue_accent, 12))
        for sz in (0.4, 0.85, 1.3, 1.75, 3.25, 3.7, 4.15, 4.6):
            objs.append(_add_box(f"Pile_StirrupRing_{int(sz*10)}", (0.0, 0.0, sz), (0.82, 0.82, 0.045), col, steel_mat, bevel=0.0))

    elif code == "st_plaxis_fem_mesh":
        # Hình 6.4, 6.9, 6.10, 6.11: True 3D PLAXIS Finite Element Stress/Deformation Mesh of Braced Excavation
        objs.append(_add_box("FEM_BlueFarField", (0.0, 0.5, 1.15), (7.6, 5.0, 2.3), col, blue_accent, bevel=0.015))
        objs.append(_add_box("FEM_GreenMidZone", (0.0, 0.2, 2.65), (5.2, 4.4, 1.1), col, green_accent, bevel=0.015))
        # High plastic strain / wall deflection contour zones (orange)
        objs.append(_add_box("FEM_OrangeShearL", (-2.15, 0.0, 2.65), (1.1, 4.1, 1.65), col, orange_accent, bevel=0.015))
        objs.append(_add_box("FEM_OrangeShearR", (2.15, 0.0, 2.65), (1.1, 4.1, 1.65), col, orange_accent, bevel=0.015))
        # Deflected Retaining Walls + H-Struts
        objs.append(_add_box("FEM_DeflectedWallL", (-1.55, 0.0, 2.4), (0.24, 4.2, 3.4), col, steel_mat, rotation_rad=(0.0, -0.06, 0.0), bevel=0.01))
        objs.append(_add_box("FEM_DeflectedWallR", (1.55, 0.0, 2.4), (0.24, 4.2, 3.4), col, steel_mat, rotation_rad=(0.0, 0.06, 0.0), bevel=0.01))
        for sy in (-1.2, 0.0, 1.2):
            objs.append(_add_h_beam(f"FEM_Strut_{int(sy*10)}", 3.05, 0.28, 0.28, (0.0, sy, 3.25), "X", col, brass_mat))

    return objs



