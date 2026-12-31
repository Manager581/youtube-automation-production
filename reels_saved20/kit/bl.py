"""Blender helpers shared by the reels. Start a scene with: from bl import *; OUT, JOBS = start(end_frame)"""
import bpy, bmesh, math, random, sys, time
import numpy as np
from mathutils import Vector, Quaternion, noise
FPS = 30
def start(end, exposure=0.0, look="AgX - Medium High Contrast", blur=True):
    global sc
    a = sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.fps = 1080, 1920, FPS; sc.render.resolution_percentage = int(a[1]); sc.eevee.taa_render_samples = int(a[2]); sc.eevee.use_raytracing = True
    sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .5; sc.frame_start, sc.frame_end = 0, end-1; sc.view_settings.exposure = exposure
    try: sc.view_settings.look = look
    except TypeError: pass
    return a[0], a[3]
def link(o, parent=None): sc.collection.objects.link(o); o.parent = parent; return o
def lin(h): h = h.lstrip("#"); return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
class NT:
    def __init__(s, nt): s.t = nt
    def n(s, k, **kw):
        x = s.t.nodes.new(k)
        for a, b in kw.items(): setattr(x, a, b)
        return x
    def put(s, sock, v):
        if hasattr(v, "is_output"): s.t.links.new(v, sock)
        else: sock.default_value = v
    def m(s, op, a, b=0.0, c=0.0):
        x = s.n("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b, c)): s.put(x.inputs[i], v)
        return x.outputs[0]
    def rng(s, v, a, b, c=0.0, d=1.0):
        x = s.n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        for i, q in enumerate((v, a, b, c, d)): s.put(x.inputs[i], q)
        return x.outputs[0]
    def mix(s, f, a, b): x = s.n("ShaderNodeMix", data_type="RGBA"); s.put(x.inputs[0], f); s.put(x.inputs[6], a); s.put(x.inputs[7], b); return x.outputs[2]
    def noise(s, vec, scale, detail=4.0, rough=.5): x = s.n("ShaderNodeTexNoise"); s.put(x.inputs["Vector"], vec); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = detail; x.inputs["Roughness"].default_value = rough; return x.outputs[0]
    def bump(s, h, strength, dist): b = s.n("ShaderNodeBump"); b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = dist; s.put(b.inputs["Height"], h); return b.outputs[0]
def material(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, NT(m.node_tree), next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
def flat(name, col, rough=.35, metal=0.0, coat=0.0, emit=0.0):
    m, N, p, o = material(name); p.inputs["Base Color"].default_value = lin(col); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal; p.inputs["Coat Weight"].default_value = coat
    if emit: p.inputs["Emission Color"].default_value = lin(col); p.inputs["Emission Strength"].default_value = emit
    return m
def glass(name, tint="#DDF2FF", edge=.75, face=.035):
    m, N, p, o = material(name); g = N.n("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = .03; g.inputs["Color"].default_value = lin(tint); tr = N.n("ShaderNodeBsdfTransparent"); lw = N.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .28
    x = N.n("ShaderNodeMixShader"); N.put(x.inputs[0], N.m("ADD", face, N.m("MULTIPLY", lw.outputs["Facing"], edge))); N.t.links.new(tr.outputs[0], x.inputs[1]); N.t.links.new(g.outputs[0], x.inputs[2]); N.t.links.new(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; return m
def mesh(name, build, mat, loc=(0,0,0), rot=(0,0,0), parent=None, smooth=False, bevel=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); build(bm); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = link(bpy.data.objects.new(name, me), parent); o.location = loc; o.rotation_euler = rot
    if smooth:
        for q in me.polygons: q.use_smooth = True
    if bevel and len(me.polygons) > 40:
        for q in me.polygons: q.use_smooth = len(q.vertices) == 4
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "ANGLE"
    return o
def box(sz, mat, **k):
    def f(bm): bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
    return mesh("box", f, mat, **k)
def cyl(r, h, mat, r2=None, seg=64, caps=True, **k): return mesh("cyl", lambda bm: bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h), mat, **k)
def ball(sz, mat, **k):
    def f(bm): bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1); bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
    return mesh("ball", f, mat, smooth=True, **k)
def text(s, size, mat, extrude=.004, **k):
    c = bpy.data.curves.new("text", "FONT"); c.body = s; c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = extrude; c.materials.append(mat)
    try: c.font = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Arial Bold.ttf", check_existing=True)
    except RuntimeError: pass
    o = link(bpy.data.objects.new("text", c), k.get("parent")); o.location = k.get("loc", (0,0,0)); o.rotation_euler = k.get("rot", (0,0,0)); return o
def area(loc, look, size, power, col="#FFFFFF", size_y=None, spec=1.0):
    l = bpy.data.lights.new("area", "AREA"); l.energy = power; l.color = lin(col)[:3]; l.size = size
    if size_y: l.shape = "RECTANGLE"; l.size_y = size_y
    l.specular_factor = spec; o = link(bpy.data.objects.new("area", l)); o.location = loc; o.rotation_euler = (Vector(look)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
def world(col, strength): w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = lin(col); b.inputs[1].default_value = strength; return w
def ease(x): x = min(max(x,0),1); return x*x*(3-2*x)
def lerp(a, b, u): return a+(b-a)*u
CAMS = []
def shot(name, a, b, fn, fstop=None):
    """fn(u, f) -> eye, look, roll, lens[, focus distance]; one camera per shot so motion blur never smears a cut"""
    cd = bpy.data.cameras.new(name); cd.clip_start = .01; cd.clip_end = 3000; c = link(bpy.data.objects.new(name, cd)); c.rotation_mode = "QUATERNION"; last = None
    if fstop: cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    for f in range(a-1, b+1):
        r = fn((f-a)/(b-a), f); e, l = Vector(r[0]), Vector(r[1]); q = (l-e).to_track_quat("-Z","Y") @ Quaternion((0,0,1), math.radians(r[2]))
        if last and last.dot(q) < 0: q.negate()
        last = q; c.location = e; c.rotation_quaternion = q; cd.lens = r[3]; c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_quaternion", frame=f); cd.keyframe_insert("lens", frame=f)
        if fstop: cd.dof.focus_distance = r[4] if len(r) > 4 else (l-e).length; cd.dof.keyframe_insert("focus_distance", frame=f)
    CAMS.append((a, b, c))
def frames(spec): return [f for p in spec.split(",") for f in (range(int(p.split("-")[0]), int(p.split("-")[1])+1) if "-" in p else [int(p)])]
def render(out, spec, pre=None):
    for f in frames(spec):
        sc.camera = next(c for a, b, c in CAMS if a <= f < b); sc.frame_set(f); (pre and pre(f)); sc.render.filepath = f"{out}/f_{f:04d}.png"; t = time.time(); bpy.ops.render.render(write_still=True); print(f"FRAME {f} {time.time()-t:.2f}s", flush=True)
