"""Fast baked motion, lofted bodies, extruded plates and glow effects, on top of bl.py"""
import bl, json; from bl import *
def bake(o, ch, arr, f0=0):
    """key every frame at once: arr is (frames,) or (frames, channels); straight lines between frames"""
    a = np.asarray(arr, float); a = a[:, None] if a.ndim == 1 else a; ad = o.animation_data or o.animation_data_create()
    if not ad.action: ad.action = bpy.data.actions.new(o.name+"_a")
    for i in range(a.shape[1]):
        fc = ad.action.fcurve_ensure_for_datablock(o, ch, index=i); fc.keyframe_points.add(len(a)); co = np.empty(len(a)*2); co[::2] = np.arange(len(a))+f0; co[1::2] = a[:, i]; fc.keyframe_points.foreach_set("co", co); fc.keyframe_points.foreach_set("interpolation", np.ones(len(a), np.int32)); fc.update()
def loft(secs, mat, seg=28, pw=2.6, axis="y", **k):
    """body from rings: (along, half width, half height, centre height)"""
    def f(bm):
        rings = []
        for y, w, h, z in secs:
            r = []
            for i in range(seg): a = 2*math.pi*i/seg; c, s = math.cos(a), math.sin(a); x_, z_ = w*math.copysign(abs(c)**(2/pw), c), z+h*math.copysign(abs(s)**(2/pw), s); r.append(bm.verts.new((x_,y,z_) if axis == "y" else (y,x_,z_) if axis == "x" else (x_,z_,y)))
            rings.append(r)
        for p, q in zip(rings, rings[1:]):
            for i in range(seg): bm.faces.new((p[i], p[(i+1) % seg], q[(i+1) % seg], q[i]))
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = mesh("loft", f, mat, **k)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o
def slab(pts, th, mat, **k):
    """flat outline (x, y) given a thickness in z"""
    def f(bm): a = bm.faces.new([bm.verts.new((x,y,-th/2)) for x, y in pts]); r = bmesh.ops.extrude_face_region(bm, geom=[a]); bmesh.ops.translate(bm, vec=(0,0,th), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh("slab", f, mat, **k)
def tube(pts, r, mat, seg=10, **k):
    """round bar along a list of points"""
    c = bpy.data.curves.new("tube","CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 3; s = c.splines.new("POLY"); s.points.add(len(pts)-1)
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    c.materials.append(mat); c.use_fill_caps = True; o = link(bpy.data.objects.new("tube", c), k.get("parent")); o.location = k.get("loc", (0,0,0)); return o
def null(name="null", parent=None, loc=(0,0,0)): e = link(bpy.data.objects.new(name, None), parent); e.location = loc; return e
def glow(name, col, k, col2=None):
    """light-emitting surface; object colour alpha scales it, so one material serves many fading objects"""
    m, N, p, o = material(name); e = N.n("ShaderNodeEmission"); oi = N.n("ShaderNodeObjectInfo"); e.inputs[0].default_value = lin(col); N.put(e.inputs[1], N.m("MULTIPLY", oi.outputs["Alpha"], k)); t = N.n("ShaderNodeBsdfTransparent"); x = N.n("ShaderNodeMixShader"); N.put(x.inputs[0], N.m("MINIMUM", 1, N.m("MULTIPLY", oi.outputs["Alpha"], 3)))
    if col2: lw = N.n("ShaderNodeLayerWeight"); N.put(e.inputs[0], N.mix(lw.outputs["Facing"], lin(col), lin(col2)))
    N.t.links.new(t.outputs[0], x.inputs[1]); N.t.links.new(e.outputs[0], x.inputs[2]); N.t.links.new(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; return m
def fire(name, hot="#FFF2C0", mid="#FF8A1E", cool="#5A1608", k=16, scale=1.6):
    """burning ball that eats itself away as object colour alpha goes 1 -> 0"""
    m, N, p, o = material(name); oi = N.n("ShaderNodeObjectInfo"); life = oi.outputs["Alpha"]; P = N.n("ShaderNodeTexCoord").outputs["Object"]; v = N.n("ShaderNodeVectorMath", operation="ADD"); N.put(v.inputs[0], P); c = N.n("ShaderNodeCombineXYZ"); [N.put(c.inputs[i], N.m("MULTIPLY", oi.outputs["Random"], 40+9*i)) for i in range(3)]; N.put(v.inputs[1], c.outputs[0]); n = N.noise(v.outputs[0], scale, 6, .62)
    lw = N.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .5; core = N.m("SUBTRACT", 1, lw.outputs["Facing"]); heat = N.m("MULTIPLY", N.m("ADD", core, N.m("MULTIPLY", N.m("SUBTRACT", n, .5), 1.7)), N.m("ADD", life, .12)); al = N.rng(N.m("ADD", N.m("ADD", N.m("MULTIPLY", core, .95), N.m("MULTIPLY", N.m("SUBTRACT", n, .5), 2.6)), N.m("MULTIPLY", life, .45)), .62, .98)
    e = N.n("ShaderNodeEmission"); N.put(e.inputs[0], N.mix(N.rng(heat, .12, .5), lin(cool), N.mix(N.rng(heat, .4, .95), lin(mid), lin(hot)))); N.put(e.inputs[1], N.m("ADD", .25, N.m("MULTIPLY", N.m("POWER", N.m("MAXIMUM", heat, 0), 1.6), k))); t = N.n("ShaderNodeBsdfTransparent"); x = N.n("ShaderNodeMixShader"); N.put(x.inputs[0], al); N.t.links.new(t.outputs[0], x.inputs[1]); N.t.links.new(e.outputs[0], x.inputs[2]); N.t.links.new(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; return m
def project(points, a, b):
    """screen position (pixels) and depth of moving points: points = {name: fn(f) -> xyz}"""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    out = {k: [] for k in points}
    for f in range(a, b):
        cam = next(c for p, q, c in CAMS if p <= f < q); bl.sc.camera = cam; bl.sc.frame_set(f)
        for k, fn in points.items(): v = fn(f); r = w2c(bl.sc, cam, Vector(v)) if v is not None else None; out[k].append([round(r.x*1080, 1), round((1-r.y)*1920, 1), round(r.z, 2)] if r else None)
    return out
def dust(name, col, glowk=.42):
    """soft puff on a sphere; object colour alpha is its density"""
    m, N, p, o = material(name); oi = N.n("ShaderNodeObjectInfo"); P = N.n("ShaderNodeTexCoord").outputs["Object"]; v = N.n("ShaderNodeVectorMath", operation="ADD"); N.put(v.inputs[0], P); c = N.n("ShaderNodeCombineXYZ"); [N.put(c.inputs[i], N.m("MULTIPLY", oi.outputs["Random"], 30+11*i)) for i in range(3)]; N.put(v.inputs[1], c.outputs[0]); n = N.noise(v.outputs[0], 1.5, 5, .6); lw = N.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .5; core = N.m("SUBTRACT", 1, lw.outputs["Facing"])
    al = N.m("MULTIPLY", N.rng(N.m("ADD", core, N.m("MULTIPLY", N.m("SUBTRACT", n, .5), 1.7)), .3, 1.05), oi.outputs["Alpha"]); df = N.n("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = lin(col); tl = N.n("ShaderNodeEmission"); tl.inputs[0].default_value = lin(col); tl.inputs[1].default_value = glowk; a_ = N.n("ShaderNodeAddShader"); N.t.links.new(df.outputs[0], a_.inputs[0]); N.t.links.new(tl.outputs[0], a_.inputs[1]); t = N.n("ShaderNodeBsdfTransparent"); x = N.n("ShaderNodeMixShader"); N.put(x.inputs[0], al); N.t.links.new(t.outputs[0], x.inputs[1]); N.t.links.new(a_.outputs[0], x.inputs[2]); N.t.links.new(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; return m
def shatter(sz, n, seed=1, bias=None):
    """cut a box into n convex pieces; returns [(vertex list, faces, centre)]"""
    R = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=sz, verts=bm.verts); P = [bm]
    vol = lambda b: b.calc_volume(signed=False)
    while len(P) < n:
        P.sort(key=vol); b = P.pop(); c = sum((v.co for v in b.verts), Vector())/len(b.verts); nrm = Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.7))).normalized(); off = c+Vector((R.uniform(-.1,.1),)*3)*vol(b)**(1/3)
        for sgn in (1, -1):
            q = b.copy(); r = bmesh.ops.bisect_plane(q, geom=q.verts[:]+q.edges[:]+q.faces[:], plane_co=off, plane_no=nrm*sgn, clear_outer=True); e = [x for x in r["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]
            if e: bmesh.ops.edgeloop_fill(q, edges=e)
            if len(q.verts) > 3: P.append(q)
            else: q.free()
        b.free()
    out = []
    for b in P: b.verts.ensure_lookup_table(); b.verts.index_update(); c = sum((v.co for v in b.verts), Vector())/len(b.verts); out.append(([tuple(v.co-c) for v in b.verts], [[v.index for v in f.verts] for f in b.faces], c)); b.free()
    return out
def planks(name, c1, c2, w, ax, rough=.6, grain=(1,8,8), scale=2.2):
    """boards across axis ax (0 x, 1 y, 2 z), w wide"""
    m, N, p, o = material(name); P = N.n("ShaderNodeNewGeometry").outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ"); N.put(s.inputs[0], P); u = N.m("DIVIDE", s.outputs[ax], w); c = N.n("ShaderNodeTexWhiteNoise", noise_dimensions="1D"); N.put(c.inputs["W"], N.m("FLOOR", u)); mp = N.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = grain; N.put(mp.inputs[0], P); n = N.noise(mp.outputs[0], scale, 7, .6); gap = N.m("GREATER_THAN", N.m("ABSOLUTE", N.m("SUBTRACT", N.m("FRACT", u), .5)), .485)
    N.put(p.inputs["Base Color"], N.mix(gap, N.mix(N.m("ADD", N.m("MULTIPLY", n, .7), N.m("MULTIPLY", c.outputs["Value"], .35)), lin(c1), lin(c2)), lin("#0C0907"))); p.inputs["Roughness"].default_value = rough; N.put(p.inputs["Normal"], N.bump(N.m("SUBTRACT", n, N.m("MULTIPLY", gap, 2)), .25, .01)); return m
def ringmesh(ro, ri, h, mat, seg=128, bev=.0, **k):
    def f(bm):
        a = [[bm.verts.new((r_*math.cos(t), r_*math.sin(t), z)) for t in np.linspace(0, 2*np.pi, seg, endpoint=False)] for r_, z in ((ro,-h/2),(ro,h/2),(ri,h/2),(ri,-h/2))]
        for i in range(4):
            for j in range(seg): bm.faces.new((a[i][j], a[i][(j+1)%seg], a[(i+1)%4][(j+1)%seg], a[(i+1)%4][j]))
    return mesh("ring", f, mat, smooth=True, bevel=bev, **k)
def gear(teeth, r, h, mat, spokes=5, hub=.12, pin=None, **k):
    """spoked wheel, axle along its own Z; returns the turning null"""
    e = null("gear", k.get("parent"), k.get("loc", (0,0,0))); d = 2*r/teeth
    def f(bm):
        pr = [(rr*math.cos(2*math.pi*(i+q)/teeth), rr*math.sin(2*math.pi*(i+q)/teeth)) for i in range(teeth) for q, rr in ((0,r-d*.55),(.28,r-d*.5),(.4,r+d*.45),(.6,r+d*.45),(.72,r-d*.5))]; n = len(pr); ri = r*.8; a = [[bm.verts.new((x,y,z)) for x, y in pr] for z in (-h/2,h/2)]; b = [[bm.verts.new((ri*math.cos(2*math.pi*i/n), ri*math.sin(2*math.pi*i/n), z)) for i in range(n)] for z in (-h/2,h/2)]
        for i in range(n): j = (i+1)%n; bm.faces.new((a[0][i],a[0][j],a[1][j],a[1][i])); bm.faces.new((a[1][i],a[1][j],b[1][j],b[1][i])); bm.faces.new((b[0][i],b[0][j],a[0][j],a[0][i])); bm.faces.new((b[1][i],b[1][j],b[0][j],b[0][i]))
    mesh("teeth", f, mat, parent=e, bevel=min(.006, h*.12))
    for i in range(spokes): t = 2*math.pi*i/spokes; box((r*.8,r*.1,h*.8), mat, loc=(r*.42*math.cos(t),r*.42*math.sin(t),0), rot=(0,0,t), parent=e, bevel=h*.1)
    cyl(hub*r, h*1.6, mat, parent=e, smooth=True); cyl(hub*r*.45, h*2.8, pin or mat, parent=e, smooth=True); return e
def cut(o, cutters):
    """subtract closed shapes from o, for real holes"""
    for c in cutters: m = o.modifiers.new("cut","BOOLEAN"); m.operation = "DIFFERENCE"; m.solver = "EXACT"; m.object = c; c.hide_render = True
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    for c in cutters: bpy.data.objects.remove(c)
    return o
