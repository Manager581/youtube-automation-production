"""Camera, light and render settings for eye.py (the eye itself is not in this file).
  Blender -b --factory-startup -P shoot.py -- still OUT.png shots=13:0:0,4:2:-1.5 spp=48 W=960 H=940     or: film PLAN.json DIR"""
import bpy, json, os, sys, time
from math import atan, log, radians, sin, cos
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import eye
def turn(loc, to): b = (Vector(loc) - Vector(to)).normalized(); r = Vector((0, 1, 0)).cross(b).normalized(); return Matrix((r, b.cross(r), b)).transposed()      # looks from loc to a point, upright
def area(loc, to, size, power, col, seen=False):                # seen: does its shape show as a reflection on the wet eye
    l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = size; l.energy = power; l.color = col; o = bpy.data.objects.new("a", l); o.location = loc; o.rotation_euler = turn(loc, to).to_euler(); o.visible_glossy = o.visible_transmission = seen; bpy.context.scene.collection.objects.link(o); return o
def setup(W, H, spp, k):
    s = bpy.context.scene; key = [area((150, 95, 190), (0, 0, 8), (70, 70), float(k.get("key", 3.0e5)), (.84, .93, 1.08), v) for v in (True, False)]; M = turn((78, 136, 230), (0, 0, 10)); [area(Vector((78, 136, 230)) + M @ Vector((22 * i, 27 * j, 0)), M @ Vector((22 * i, 27 * j, 0)) + Vector((0, 0, 10)), (19.5, 24.5), float(k.get("top", 3.4e5)) / 4, (.88, .95, 1.05), True) for i in (-.5, .5) for j in (-.5, .5)]; area((-130, 60, 190), (0, 0, 10), (150, 150), float(k.get("fill", 5e4)), (1, .93, .86))
    for v, l in zip(("INCLUDE", "EXCLUDE"), key):                   # the same window twice: it sparkles on moist skin, but leaves no second reflection on the eye
        c = bpy.data.collections.new(v); [c.objects.link(q) for q in s.objects if q.name.startswith("lid")]; l.light_linking.receiver_collection = c
        for q in c.collection_objects: q.light_linking.link_state = v
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; b = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground"); b.inputs[0].default_value = (.62, .60, .58, 1); b.inputs[1].default_value = float(k.get("amb", .14))
    s.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
    for d in p.devices: d.use = d.type == "METAL"
    c = s.cycles; c.device = "GPU"; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .015; c.use_denoising = int(k.get("dn", 1)) > 0; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_use_gpu = True; c.max_bounces = 16; c.diffuse_bounces = 8; c.transmission_bounces = 8; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 6
    s.cycles_curves.shape = "THICK"; r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.use_persistent_data = True; s.view_settings.view_transform = "Standard"; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "16"
    cam = bpy.data.cameras.new("c"); cam.sensor_fit = "HORIZONTAL"; cam.clip_start = .005; cam.clip_end = 3000; o = bpy.data.objects.new("c", cam); s.collection.objects.link(o); s.camera = o; return o
def keyed(x, K): return float(eye.np.exp(eye.np.interp(log(x), [log(k[0]) for k in K], [log(k[1]) for k in K])))
DIST = [(.2, .62), (.6, 1.9), (1.5, 5.5), (3, 17), (6, 70), (13, 300), (22.5, 470)]                                                # frame width -> camera distance: a long lens outside, a close one inside
def dry(w): return float(eye.sm(-log(7), -log(1.7), -log(w)))      # how far the cornea has faded out for a frame w mm wide
def lens(o, w, D):                                              # cornea and depth of field, focus at the centre
    eye.clear(dry(w)); d = o.data.dof; d.use_dof = True; d.focus_distance = D - (1.0 if w > 8 else 0); d.aperture_fstop = o.data.lens * 1e-3 / keyed(w, [(.2, .020), (.6, .05), (2, .16), (6, 2), (22.5, 9)])
W0, C0, BEND = 22.5, (0., -.7), .09                             # the cornea makes the iris look 9% larger
def centre(w, code=True):                                       # one point to dive at, the same in the photo and the code
    k = min(1, w / W0) ** 1.12; return [C0[i] * k + eye.END[i] * (1 + BEND * (1 - dry(w) * code)) * (1 - k) for i in (0, 1)]
def aim(o, w, x=None, y=None, yaw=0., pitch=0., over=1.):                # frame w mm wide at the depth of the iris
    if x is None: x, y = centre(w)
    D = keyed(w, DIST); u = eye.sm(6, 1.5, w); z = float((eye.ZI + .1) * (1 - u) + eye.END[2] * u); o.data.angle = 2 * atan(w * over / 2 / D); o.location = (x + D * sin(yaw) * cos(pitch), y + D * sin(pitch), z + D * cos(yaw) * cos(pitch)); o.rotation_euler = turn(o.location, (x, y, z)).to_euler(); lens(o, w, D)
def still(out, k):
    g = lambda n, d: type(d)(k.get(n, d)); t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); eye.build(); o = setup(g("W", 960), g("H", 940), g("spp", 48), k); print(f"BUILD {time.time() - t:.1f}s"); bpy.context.scene.view_settings.exposure = -2        # two stops down, so glints are not clipped (develop.py brings them back)
    for i, q in enumerate(k.get("shots", "13:0:0").split(",")):                                     # width[:x:y[:yaw[:pitch[:pupil]]]]; without x:y the film's own path
        v = [float(a) for a in q.split(":")]; v, e = v[:5], v[5:]; [eye.pupil(a) for a in e]; aim(o, *(v[:3] + [None, None])[:3], *(radians(a) for a in v[3:])); bpy.context.scene.render.filepath = out.replace(".png", f"_{i}.png"); u = time.time(); bpy.ops.render.render(write_still=True); print(f"RENDER {q} {time.time() - u:.1f}s")
def film(plan, out, k):                                         # every picture of reel.py's plan that is not on disk yet
    P = json.load(open(plan)); os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); eye.build(); o = setup(P["W"], P["H"], P["spp"], k); s = bpy.context.scene; s.view_settings.exposure = -2; json.dump(eye.END, open(out + "/end.json", "w")); r, p = s.render, eye.RP; r.use_border = True; t = time.time(); n = 0
    for q in P["shots"]:
        to = f"{out}/{q['name']}.png"
        if os.path.exists(to): continue
        if q.get("pupil", eye.RP) != p: p = q.get("pupil", eye.RP); eye.pupil(p)
        r.border_min_x = q["x0"]; aim(o, q["w"], None, None, radians(q.get("yaw", 0)), radians(q.get("pitch", 0)), P["over"]); r.filepath = f"{out}/part.png"; bpy.ops.render.render(write_still=True); os.rename(f"{out}/part.png", to); n += 1; print(f"SHOT {q['name']} {n} {(time.time() - t) / n:.2f}s each", flush=True)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; film(a[1], a[2], dict(q.split("=") for q in a[3:])) if a[0] == "film" else still(a[1], dict(q.split("=") for q in a[2:]))
