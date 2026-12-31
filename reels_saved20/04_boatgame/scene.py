"""Reel 04: "You ask AI for a boat game" - the reel 01 river, rebuilt in 7 switchable layers.
Usage: blender --background --python scene.py -- OUTDIR PERCENT SAMPLES LEVEL:f,f | LEVEL:a-b [more LEVEL:..]
0 blocky, 1 meshes (clay), 2 materials (flat light), 3 light, 4 water, 5 wake+spray, 6 haze+clouds, 7 camera"""
import sys, os
ARGS = sys.argv[sys.argv.index("--")+1:]; JOBS = ARGS[3:]; sys.argv = sys.argv[:sys.argv.index("--")+1]+ARGS[:3]+["0"]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../01_speedboat/scene.py")).read()
src = src.split("# ---- one camera per shot")[0]
for a, b in (("if 615 <= f < 665: r = 0.18", "if False: pass"), ("elif 665 <= f < 690: r = 2.6", ""), ("END = 780", "END = 905"), ("range(-60, 1050, 13)", "range(-60, 1120, 13)")):
    assert src.count(a) == 1, a; src = src.replace(a, b)
exec(compile(src, "world", "exec"))
O = bpy.data.objects; sea = O["sea"]; boatbits = [o for o in O if o.parent == boat]; land = [o for o in O if o.type == "MESH" and o.name.split(".")[0][:4] in ("rock", "tree")]
real = {me: list(me.materials) for me in bpy.data.meshes}; water = sea.data.materials[0]
clay = flat("clay", "#9AA3AD", .75); claysea = flat("claysea", "#59636E", .8); flatsea = flat("flatsea", "#1583A8", .5)
# ---- blocky version ----
blk = bpy.data.collections.new("blocky"); sc.collection.children.link(blk)
def B(sz, loc, col, parent=None, kind="cube"):
    k = f"blk_{col}"; m = bpy.data.materials.get(k) or flat(k, col, 1); m.name = k; me = bpy.data.meshes.new("blk"); bm = bmesh.new()
    if kind == "cube": bmesh.ops.create_cube(bm, size=1)
    else: bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=.5, radius2=0, depth=1)
    bmesh.ops.scale(bm, vec=sz, verts=bm.verts); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new("blk", me); blk.objects.link(o); o.location = loc; o.parent = parent; return o
B((2.7,7.2,1.2),(0,0,.6),"#1E50FF",boat); B((2.2,2.0,.9),(0,.6,1.6),"#8FD8FF",boat); B((.6,.7,1.1),(-.6,-3.8,.9),"#222222",boat); B((.6,.7,1.1),(.6,-3.8,.9),"#222222",boat); B((.5,.5,.6),(0,-1.2,1.5),"#FF3B30",boat); B((.4,.4,.4),(0,-1.2,2),"#FFD0A0",boat)
Rb = random.Random(3)
for y in range(-40, 1120, 9):
    for side in (-1, 1):
        x = 9*math.sin(y/70)+side*Rb.uniform(21, 60); h = Rb.uniform(7, 13); B((1.4,1.4,3),(x,y,2.4),"#7A4A21"); B((7,7,h),(x,y,3.4+h/2),Rb.choice(("#1FA23A","#27B845")),None,"cone")
for side in (-1, 1): 
    for y in range(-40, 1120, 40): B((130,41,1.6),(9*math.sin(y/70)+side*82,y,.3),"#4CD04F")
blksea = flat("blksea", "#2F7BFF", 1)
# ---- switches ----
foam_links = [(l.to_socket, l.to_node) for l in water.node_tree.links if l.from_socket in (foam, aer)]; foam_targets = [t for t, _ in foam_links]; foam_src = [l.from_socket for l in water.node_tree.links if l.from_socket in (foam, aer)]
hz = [(m.node_tree, next(n for n in m.node_tree.nodes if n.type == "MIX_SHADER")) for m in (water, rm)]; hz_src = [n.inputs[0].links[0].from_socket for _, n in hz]
wt = w.node_tree; sky_src = bg.inputs[0].links[0].from_socket; looks = sc.view_settings.look
def level(L):
    blk.hide_render = L != 0; spray.hide_render = L < 5
    for o in boatbits+land: o.hide_render = L == 0
    for me, ms in real.items():
        if me.name.startswith("blk") or me is sea.data or not ms: continue
        
        for i, m in enumerate(ms): me.materials[i] = clay if L == 1 else m
    sea.data.materials.clear(); sea.data.materials.append(blksea if L == 0 else claysea if L == 1 else flatsea if L < 4 else water)
    for t, src_ in zip(foam_targets, foam_src):
        for l in list(t.links): water.node_tree.links.remove(l)
        if L >= 5: water.node_tree.links.new(src_, t)
        else: t.default_value = 0
    for (nt, n), s in zip(hz, hz_src):
        for l in list(n.inputs[0].links): nt.links.remove(l)
        if L >= 6: nt.links.new(s, n.inputs[0])
        else: n.inputs[0].default_value = 0
    for l in list(bg.inputs[0].links): wt.links.remove(l)
    if L >= 6: wt.links.new(sky_src, bg.inputs[0])
    else: bg.inputs[0].default_value = lin({0:"#8FD3FF",1:"#AEB8C2",2:"#C9D3DA"}.get(L, "#4F97D6"))
    bg.inputs[1].default_value = {0:.9,1:.7,2:1.0}.get(L, .95); sun.data.energy = {0:1.4,1:1.6,2:.6}.get(L, 4.2); sun.data.use_shadow = L in (1,) or L >= 3
    sc.eevee.use_raytracing = L >= 3; sc.render.use_motion_blur = L >= 7
    sc.view_settings.view_transform = "Standard" if L == 0 else "AgX"
    try: sc.view_settings.look = "None" if L == 0 else looks
    except TypeError: pass
def cams(name, fn, a, b):
    cd = bpy.data.cameras.new(name); cd.clip_end = 3000; c = link(bpy.data.objects.new(name, cd)); c.rotation_mode = "QUATERNION"; last = None
    from mathutils import Quaternion
    for f in range(a-1, b+2):
        t = TW[min(max(f,0),END)]; q = pos(t); h = heading(t); F = Vector((-math.sin(h), math.cos(h), 0)); X = Vector((math.cos(h), math.sin(h), 0)); e, l, r, Ln = fn(f, t, q, F, X, Vector((0,0,1)))
        qn = (l-e).to_track_quat("-Z","Y") @ Quaternion((0,0,1), math.radians(r)); 
        if last and last.dot(qn) < 0: qn.negate()
        last = qn; c.location = e; c.rotation_quaternion = qn; cd.lens = Ln; c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_quaternion", frame=f); cd.keyframe_insert("lens", frame=f)
    return c
base = cams("base", lambda f,t,q,F,X,Z: (q-F*12.5+X*3.2*math.sin(t*.55)+Z*4.4, q+F*5+Z*1.5, 0, 27), 0, END)
low = cams("low", lambda f,t,q,F,X,Z: (q-F*8.6+X*(2.4*math.sin(t*.9))+Z*(1.35+.05*math.sin(f*.9)+.03*math.sin(f*2.1)), q+F*4+Z*2.0, 7*math.sin(t*.9+.5), 18), 0, END)
for j in JOBS:
    L, r = j.split(":"); L = int(L); level(L); sc.camera = low if L == 7 else base
    for f in (range(int(r.split("-")[0]), int(r.split("-")[1])+1) if "-" in r else map(int, r.split(","))):
        sc.frame_set(f); splash(sc); sc.render.filepath = f"{OUT}/L{L}_{f:04d}.png"; t0 = time.time(); bpy.ops.render.render(write_still=True); print(f"FRAME L{L} {f} {time.time()-t0:.2f}s", flush=True)
