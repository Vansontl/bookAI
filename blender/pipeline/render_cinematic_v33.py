"""V3.3 cinematic pilot for bored piles. Writes unpublished candidates only.

Run from repo root with Blender 4.5:
  blender -b --python-exit-code 1 --python blender/pipeline/render_cinematic_v33.py -- --mode preview
  blender -b --python-exit-code 1 --python blender/pipeline/render_cinematic_v33.py -- --mode full
The old .blend, GLB and published videos are never overwritten.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import random
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from blender.pipeline.render_ch4_flagship import build_and_render_ch4_flagship
from blender.pipeline.cinematic_timing import FPS, read_stage_ends, stage_start
from blender.asset_generators.geotech_generators import get_or_create_collection

SCENE_ID = "ch4_coc_khoan_nhoi"
SOURCE_VIDEO = ROOT / "storage" / "videos" / (SCENE_ID + ".mp4")
SOURCE_VTT = SOURCE_VIDEO.with_suffix(".vtt")

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()

def link(obj, collection):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    collection.objects.link(obj)
    return obj

def material(name, colors, scale, roughness, metallic=0.0, bump_distance=0.01):
    """World-sized macro color variation and independent fine normal detail."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n = mat.node_tree.nodes
    l = mat.node_tree.links
    bsdf = n.get("Principled BSDF")
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    tex = n.new("ShaderNodeTexCoord")
    # Object coordinates measured in metres on unscaled meshes.
    macro = n.new("ShaderNodeTexNoise")
    macro.inputs["Scale"].default_value = scale
    macro.inputs["Detail"].default_value = 5
    macro.inputs["Roughness"].default_value = 0.7
    l.new(tex.outputs["Object"], macro.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = colors[0]
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = colors[1]
    l.new(macro.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    fine = n.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 85
    fine.inputs["Detail"].default_value = 3
    l.new(tex.outputs["Object"], fine.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = bump_distance
    bump.inputs["Strength"].default_value = 0.35
    l.new(fine.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def box(name, center, dimensions, mat, col, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.scale = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    link(obj, col)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Physical edge radius", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    return obj

def pipe(name, points, radius, mat, col, parent=None):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = radius
    c.bevel_resolution = 3
    spl = c.splines.new("POLY")
    spl.points.add(len(points)-1)
    for p, v in zip(spl.points, points):
        p.co = (*v, 1.0)
    obj = bpy.data.objects.new(name,c)
    col.objects.link(obj)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
        # points are parent-local; no world/parent inverse mismatch.
    return obj

def terrain_patch(name, x0,x1,y0,y1, col, mat):
    """A real mesh outside the technical cutaway, not a floating display plinth."""
    step = 1.0
    nx, ny = max(2, math.ceil((x1-x0)/step)), max(2, math.ceil((y1-y0)/step))
    v, faces = [], []
    for j in range(ny+1):
        y = y0 + (y1-y0)*j/ny
        for i in range(nx+1):
            x = x0 + (x1-x0)*i/nx
            # Flatten the seam with the engineering model.
            near = max(abs(x)-9, -y, y-8.12, 0)
            amp = min(0.10, near*0.018)
            z = -0.055 + amp*(0.55*math.sin(x*0.9+y*0.25)+0.45*math.cos(y*1.1-x*0.4))
            v.append((x,y,z))
    for j in range(ny):
        for i in range(nx):
            k = j*(nx+1)+i
            faces.append((k,k+1,k+nx+2,k+nx+1))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(v,[],faces)
    mesh.update()
    obj = bpy.data.objects.new(name,mesh)
    col.objects.link(obj)
    obj.data.materials.append(mat)
    return obj

def outdoor_context():
    col = get_or_create_collection("V33_Outdoor_Context")
    soil = material("V33_Compacted_earth", ((.11,.075,.045,1),(.30,.22,.14,1)), 1.25,.89,bump_distance=.028)
    gravel = material("V33_Dirty_gravel", ((.12,.12,.105,1),(.32,.29,.24,1)), 4,.92,bump_distance=.025)
    galvanised = material("V33_Galvanised_fence", ((.23,.25,.26,1),(.48,.50,.50,1)), 8,.53,.68,.003)
    dark = material("V33_Track_marks", ((.075,.055,.036,1),(.14,.105,.065,1)), 2,.93,bump_distance=.01)
    # The rear half of the core is retained; extension is only visible in surface shots.
    terrain_patch("Approach_ground",-46,46,-46,.02,col,soil)
    terrain_patch("Left_ground",-46,-9,.02,8.12,col,soil)
    terrain_patch("Right_ground",9,46,.02,8.12,col,soil)
    terrain_patch("Rear_ground",-46,46,8.12,46,col,soil)
    # Access path in front of the model, clear of the drill and borehole.
    box("Gravel_access_road",(16,-13,-.03),(4.2,23,.08),gravel,col)
    for x in (14.9,17.1):
        for i in range(18):
            box("Vehicle_track_%s_%s"%(x,i),(x,-22+i*1.05,.017),(.32,.73,.016),dark,col,.003)
    # Off-work-zone screening, no clutter in lifting or drilling area.
    for i in range(19):
        x = -18+i*2
        box("Site_fence_post_%02d"%i,(x,17,1.05),(.065,.065,2.2),galvanised,col,.005)
    for i in range(18):
        box("Site_screen_%02d"%i,(-17+i*2,17,1.0),(1.94,.045,1.9),galvanised,col)
    rng = random.Random(331)
    # Gravel heaps outside the working footprint; irregular triangulated shapes.
    for i,(cx,cy,radius,height) in enumerate([(-15,12,2.1,1.1),(15,13,1.8,.8)]):
        verts=[(cx,cy,height)]
        for j in range(24):
            a=j*2*math.pi/24
            r=radius*rng.uniform(.84,1.12)
            verts.append((cx+r*math.cos(a),cy+r*math.sin(a),-.04))
        faces=[(0,1+j,1+(j+1)%24) for j in range(24)]
        mesh=bpy.data.meshes.new("Aggregate_heap_mesh")
        mesh.from_pydata(verts,[],faces); mesh.update()
        ob=bpy.data.objects.new("Aggregate_heap_%d"%i,mesh)
        col.objects.link(ob); ob.data.materials.append(gravel)
    return col

def rig_details():
    """Add fixed machine details, leaving the engineering drive animation unchanged."""
    root = bpy.data.objects.get("Rotary_Drilling_Rig")
    if root is None:
        raise RuntimeError("Required drilling rig not found")
    col = get_or_create_collection("V33_Rig_Details")
    rubber = material("V33_Hydraulic_hose",((.012,.013,.014,1),(.045,.048,.05,1)),12,.72,bump_distance=.002)
    steel = material("V33_Worn_steel",((.13,.14,.15,1),(.36,.39,.40,1)),9,.49,.78,.004)
    # Routed pipes at the rear housing, not falsely coupled to moving hydraulic actuators.
    for i in range(4):
        y=-.23+i*.12
        pipe("Fixed_hydraulic_line_%d"%i,[(-.9,y,2.18),(-.55,y,2.48),(-.12,y,2.53),(.15,y,2.20),(.25,y,1.62)],.023,rubber,col,root)
    pipe("Engine_service_handrail",[(-1.88,1.14,1.24),(-1.88,1.14,2.03),(-.75,1.14,2.03),(-.75,1.14,1.24)],.025,steel,col,root)
    # Fine metal wear on existing exposed non-transparent steel, without touching geometry.
    for m in bpy.data.materials:
        if not m.use_nodes or not any(t in m.name.lower() for t in ("kellysteel","hydraulicchrome","rigdarkframe")):
            continue
        n,l=m.node_tree.nodes,m.node_tree.links
        bsdf=n.get("Principled BSDF")
        if not bsdf: continue
        coord=n.new("ShaderNodeTexCoord")
        noise=n.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value=62
        noise.inputs["Detail"].default_value=2
        l.new(coord.outputs["Object"],noise.inputs["Vector"])
        bump=n.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value=.0015
        bump.inputs["Strength"].default_value=.18
        l.new(noise.outputs["Fac"],bump.inputs["Height"])
        normal=bsdf.inputs["Normal"]
        if normal.is_linked:
            previous=normal.links[0].from_socket
            l.new(previous,bump.inputs["Normal"])
        l.new(bump.outputs["Normal"],normal)

def camera(name, location, target, lens):
    data = bpy.data.cameras.new(name)
    obj = bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location=location
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
    data.lens=lens
    data.clip_start=.08; data.clip_end=300
    return obj

def setup_shots(scene, ends, context):
    # Hard cuts between instructional shots; no constant orbit or depth-of-field blur.
    site = camera("V33_Site_Wide",(25,-33,10),(0,2,5.6),32)
    site2 = camera("V33_Site_Lifting",(29,-30,12),(1,2,5.6),32)
    section = camera("V33_Section_Wide",(25,-45,12),(0,1,-.2),34)
    section2 = camera("V33_Section_Pile",(12,-29,4),(0,1,-5),32)
    for marker in list(scene.timeline_markers):
        scene.timeline_markers.remove(marker)
    # Surface shots only at the beginning of selected stages; section shows underground mechanism.
    shots=[]
    for i in range(9):
        start=stage_start(ends,i)
        if i in (0,3,5):
            hold=min(4*FPS,max(1,(ends[i]-start+1)//3))
            shots.extend([(start,site if i==0 else site2,True),(start+hold,section if i==3 else section2,False)])
        else:
            shots.append((start,section if i in (1,7,8) else section2,False))
    for frame,cam,surface in shots:
        marker=scene.timeline_markers.new(("SITE" if surface else "SECTION")+"_"+str(frame),frame=frame)
        marker.camera=cam
        for ob in context.objects:
            ob.hide_render=not surface
            ob.keyframe_insert(data_path="hide_render",frame=frame)
        # Hide the exhibition base in both shot types.
        base=bpy.data.objects.get("Diorama_Base_Plinth")
        if base: base.hide_render=True
        # Depth rulers are instructional overlays, never part of outdoor footage.
        for ob in bpy.data.objects:
            if ob.name.startswith(("Elevation_Tick_","Elevation_Label_","Groundwater_FrontLine")):
                ob.hide_render=surface
                ob.keyframe_insert(data_path="hide_render",frame=frame)
    scene.camera=shots[0][1]
    return [(frame,cam.name,surface) for frame,cam,surface in shots]

def stage_visibility(scene, ends):
    """Do not show out-of-sequence parked assemblies floating over the site."""
    rules = {
        "RebarCage_Assembly": (3, 9),
        "Tremie_Pipe_Assembly": (4, 8),
        "Tremie_Stopper_Plug": (5, 6),
        "Concrete_Pile_Body": (5, 9),
        "Bentonite_Slurry_Column": (1, 7),
        "Steel_Casing_OngVach": (0, 8),
        "Sonic_CSL_PIT_Unit": (8, 9),
    }
    for name, (first, last_exclusive) in rules.items():
        root = bpy.data.objects.get(name)
        if root is None:
            raise RuntimeError("Expected stage assembly missing: " + name)
        objects = [root] + list(root.children_recursive)
        for i in range(9):
            frame = stage_start(ends, i)
            for obj in objects:
                obj.hide_render = not first <= i < last_exclusive
                obj.keyframe_insert(data_path="hide_render", frame=frame)
    # Illustrate displacement of slurry by the rising concrete column.
    # This is geometric animation, not a coupled multiphase-flow calculation.
    slurry = bpy.data.objects["Bentonite_Slurry_Column"]
    scene.frame_set(1)
    original_z = slurry.location.z
    original_scale = slurry.scale.z
    upper_z = original_z + 5.8
    for frame, concrete_top in ((stage_start(ends,5), -11.6), (ends[5], -6.24), (ends[6], -.24)):
        remaining = max(.02, upper_z - concrete_top)
        slurry.location.z = upper_z - remaining / 2
        slurry.scale.z = original_scale * remaining / 11.6
        slurry.keyframe_insert("location",index=2,frame=frame)
        slurry.keyframe_insert("scale",index=2,frame=frame)

def fit_outdoor_rig(scene, shots):
    """Check the principal above-ground rig bounds at sampled outdoor frames."""
    from bpy_extras.object_utils import world_to_camera_view
    root = bpy.data.objects.get("Rotary_Drilling_Rig")
    if root is None:
        raise RuntimeError("Missing principal rig for framing check")
    report = []
    for index, (frame, camera_name, surface) in enumerate(shots):
        if not surface: continue
        cam = bpy.data.objects[camera_name]
        stop = shots[index+1][0]-1 if index+1 < len(shots) else frame
        samples = sorted({frame,(frame+stop)//2,stop})
        points = []
        for f in samples:
            scene.frame_set(f)
            bpy.context.view_layer.update()
            for obj in root.children_recursive:
                if obj.type != "MESH" or obj.hide_render: continue
                for corner in obj.bound_box:
                    world = obj.matrix_world @ Vector(corner)
                    if world.z >= 0: points.append(world)
        if not points:
            raise RuntimeError("No above-ground rig points available")
        def bounds():
            coords=[world_to_camera_view(scene,cam,pt) for pt in points]
            if any(pt.z <= 0 for pt in coords): raise RuntimeError("Rig behind camera")
            return min(p.x for p in coords),max(p.x for p in coords),min(p.y for p in coords),max(p.y for p in coords)
        for _ in range(12):
            left,right,bottom,top=bounds()
            if left>=.045 and right<=.955 and bottom>=.045 and top<=.955: break
            cam.data.lens *= .92
        else:
            raise RuntimeError("Outdoor rig framing check failed; adjust camera")
        report.append({"camera":camera_name,"sample_frames":samples,"lens_mm":cam.data.lens,"normalized_bounds":list(bounds())})
    return report

def quality(scene, mode, engine):
    scene.render.engine=engine
    scene.render.resolution_x=1280 if mode=="preview" else 1920
    scene.render.resolution_y=720 if mode=="preview" else 1080
    scene.render.resolution_percentage=100
    scene.render.fps=FPS
    scene.render.fps_base=1
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGB"
    scene.render.film_transparent=False
    scene.view_settings.view_transform="AgX"
    try: scene.view_settings.look="AgX - Medium High Contrast"
    except TypeError: pass
    scene.view_settings.exposure=-.12
    sun=bpy.data.objects.get("Key_Sun_Light")
    if sun and sun.type=="LIGHT":
        sun.data.energy=2.8
        sun.data.angle=math.radians(2.2)
    if engine=="CYCLES":
        scene.cycles.samples=48 if mode=="preview" else 96
        scene.cycles.use_denoising=True
        # CPU is the safe default; set Cycles GPU manually only after checking VRAM.
    elif hasattr(scene,"eevee"):
        ee=scene.eevee
        if hasattr(ee,"taa_render_samples"): ee.taa_render_samples=48 if mode=="preview" else 96
        if hasattr(ee,"use_raytracing"): ee.use_raytracing=True

def valid_png(p,w,h):
    try:
        with p.open("rb") as f: header=f.read(24)
        return len(header)==24 and header[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack(">II",header[16:24])==(w,h) and p.stat().st_size>1024
    except OSError: return False

def render_frame(scene,frame,target):
    w,h=scene.render.resolution_x,scene.render.resolution_y
    if valid_png(target,w,h): return
    scene.frame_set(frame)
    tmp=target.with_name(target.stem+".partial.png")
    scene.render.filepath=str(tmp)
    bpy.ops.render.render(write_still=True)
    if not valid_png(tmp,w,h): raise RuntimeError("Invalid rendered frame: "+str(tmp))
    tmp.replace(target)

def main():
    argv=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    ap=argparse.ArgumentParser()
    ap.add_argument("--mode",choices=("preview","full"),default="preview")
    ap.add_argument("--engine",choices=("BLENDER_EEVEE_NEXT","CYCLES"),default="BLENDER_EEVEE_NEXT")
    args=ap.parse_args(argv)
    ffmpeg=shutil.which("ffmpeg")
    ffprobe=shutil.which("ffprobe")
    if not ffmpeg or not ffprobe: raise RuntimeError("ffmpeg and ffprobe must be on PATH")
    if not SOURCE_VIDEO.is_file() or not SOURCE_VTT.is_file(): raise FileNotFoundError("Missing approved candidate source video/VTT")
    ends=read_stage_ends(SOURCE_VTT)
    hashes={str(p.relative_to(ROOT)):digest(p) for p in (SOURCE_VIDEO,SOURCE_VTT,Path(__file__).resolve(),ROOT/"blender/pipeline/cinematic_timing.py",ROOT/"blender/pipeline/render_ch4_flagship.py",ROOT/"blender/pipeline/build_scene.py",ROOT/"blender/asset_generators/geotech_generators.py",ROOT/"blender/scene_templates/ch4_coc_khoan_nhoi.scene_spec.json")}
    identity={"source_sha256":hashes,"mode":args.mode,"engine":args.engine,"blender":bpy.app.version_string,"fps":FPS,"stage_end_frames":ends}
    key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()[:14]
    output=ROOT/"jobs"/"cinematic_v33"/(SCENE_ID+"_"+args.mode+"_"+key)
    output.mkdir(parents=True,exist_ok=True)
    manifest=output/"manifest.json"
    def record(status,**kwargs):
        manifest.write_text(json.dumps({**identity,**kwargs,"status":status,"expert_review":"pending","publication":"not_published"},ensure_ascii=False,indent=2),encoding="utf-8")
    record("building")
    build_and_render_ch4_flagship(total_frames=ends[-1],stage_end_frames=ends,build_only=True)
    scene=bpy.context.scene
    scene.frame_set(1)
    bpy.context.view_layer.update()
    context=outdoor_context()
    rig_details()
    shots=setup_shots(scene,ends,context)
    quality(scene,args.mode,args.engine)
    stage_visibility(scene,ends)
    framing=fit_outdoor_rig(scene,shots)
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(output/"candidate.blend"))
    record("rendering",shots=shots,outdoor_rig_framing=framing,native_frame_count=ends[-1])
    print("V33_OUTPUT:",output,flush=True)
    if args.mode=="preview":
        # Representative stills from both shot types and all nine stages.
        frames=sorted({f for f,_,_ in shots}|{(stage_start(ends,i)+ends[i])//2 for i in range(9)})
        for i,f in enumerate(frames,1):
            render_frame(scene,f,output/f"preview_{i:03d}.png")
        rows=math.ceil(len(frames)/4)
        subprocess.run([ffmpeg,"-y","-v","error","-framerate","1","-i",str(output/"preview_%03d.png"),"-vf",f"scale=480:-1,tile=4x{rows}:nb_frames={len(frames)}","-frames:v","1","-update","1",str(output/"contact_sheet.jpg")],check=True)
        record("preview_ready",shots=shots,outdoor_rig_framing=framing,preview_frames=frames,native_frame_count=ends[-1])
        return
    frame_dir=output/"frames"
    frame_dir.mkdir(exist_ok=True)
    for f in range(1,ends[-1]+1):
        render_frame(scene,f,frame_dir/f"frame_{f:06d}.png")
        if f==1 or f%48==0: print(f"V33_FRAME {f}/{ends[-1]}",flush=True)
    # One generated frame per output frame; no setpts, minterpolate or slow image-sequence rate.
    video=output/"candidate.mp4"
    subprocess.run([ffmpeg,"-y","-v","error","-framerate",str(FPS),"-start_number","1","-i",str(frame_dir/"frame_%06d.png"),"-i",str(SOURCE_VIDEO),"-map","0:v:0","-map","1:a:0","-af","apad","-frames:v",str(ends[-1]),"-t",f"{ends[-1]/FPS:.6f}","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",str(video)],check=True)
    info=json.loads(subprocess.check_output([ffprobe,"-v","error","-count_frames","-show_streams","-of","json",str(video)],text=True))
    v=next(s for s in info["streams"] if s["codec_type"]=="video")
    if int(v.get("nb_read_frames","0"))!=ends[-1] or (v["width"],v["height"])!=(1920,1080) or v["avg_frame_rate"]!="24/1":
        raise RuntimeError("Video failed native frame/resolution/FPS gate")
    if not any(s["codec_type"]=="audio" for s in info["streams"]): raise RuntimeError("Video missing audio")
    shutil.copy2(SOURCE_VTT,output/"candidate.vtt")
    record("candidate_rendered_pending_review",shots=shots,outdoor_rig_framing=framing,native_frame_count=ends[-1],video_sha256=digest(video),probe=info)

if __name__=="__main__":
    main()
