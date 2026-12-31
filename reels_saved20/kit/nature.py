"""Rocks, distance haze and layered renders, on top of bl.py"""
import bl; from bl import *
def rock_mesh(name, seed, mat, sub=5, ledge=.075, freq=13):
    off = Vector((seed*13.1, seed*7.7, seed*3.3)); me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        c = v.co.copy(); q = c/max(max(abs(c.x),abs(c.y),abs(c.z))**.55, .3)
        q *= 1+.38*noise.fractal(c*1.7+off,1.0,2.0,5)+.07*noise.noise(Vector((c.x*6,c.y*6,c.z*1.5))+off)+ledge*round(math.sin(c.z*freq+2*noise.noise(c*2+off))*1.4)/1.4-.22*max(0,.16-abs(noise.noise(Vector((c.x*3.2,c.y*3.2,c.z*.5))+off)))/.16; v.co = q
    bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for q in me.polygons: q.use_smooth = True
    return me
def inst(me, loc, scl, rz=0, parent=None): o = bpy.data.objects.new(me.name, me); bl.sc.collection.objects.link(o); o.location = loc; o.scale = scl if hasattr(scl, "__len__") else (scl,)*3; o.rotation_euler = (0,0,rz); o.parent = parent; return o
def haze(N, p, o, col, near, far, top=.85, strength=.9):
    """returns a function: haze_on(True/False)"""
    d = N.n("ShaderNodeCameraData").outputs["View Distance"]; f = N.rng(d, near, far, 0, top); e = N.n("ShaderNodeEmission"); e.inputs[0].default_value = lin(col); e.inputs[1].default_value = strength; x = N.n("ShaderNodeMixShader"); N.t.links.new(p.outputs[0], x.inputs[1]); N.t.links.new(e.outputs[0], x.inputs[2]); N.t.links.new(x.outputs[0], o.inputs[0]); x.inputs[0].default_value = 0
    def on(v):
        for l in list(x.inputs[0].links): N.t.links.remove(l)
        if v: N.t.links.new(f, x.inputs[0])
        else: x.inputs[0].default_value = 0
    return on
def toggle(N, sock, off):
    """returns set(v): the socket's current link when True, a constant when False"""
    src = sock.links[0].from_socket
    def on(v):
        for l in list(sock.links): N.t.links.remove(l)
        if v: N.t.links.new(src, sock)
        else: sock.default_value = off
    return on
def render_layers(out, jobs, level, pre=None):
    for j in jobs:
        L, r = j.split(":"); level(int(L))
        for f in (range(int(r.split("-")[0]), int(r.split("-")[1])+1) if "-" in r else map(int, r.split(","))):
            bl.sc.camera = next(c for a, b, c in CAMS if a <= f < b); bl.sc.frame_set(f); (pre and pre(f, int(L))); bl.sc.render.filepath = f"{out}/L{L}_{f:04d}.png"; t = time.time(); bpy.ops.render.render(write_still=True); print(f"FRAME L{L} {f} {time.time()-t:.2f}s", flush=True)
