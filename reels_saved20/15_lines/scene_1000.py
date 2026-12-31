import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, noise
def link(o, parent=None):
    sc.collection.objects.link(o)
    o.parent = parent
    return o
def lin(h):
    h = h.lstrip('#')
    return tuple((((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4))) + (1,)
class NT:
    def __init__(s, nt):
        s.t = nt
    def n(s, k, **kw):
        x = s.t.nodes.new(k)
        for a, b in kw.items():
            setattr(x, a, b)
        return x
    def put(s, sock, v):
        if hasattr(v, 'is_output'):
            s.t.links.new(v, sock)
        else:
            sock.default_value = v
    def m(s, op, a, b=0.0, c=0.0):
        x = s.n('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b, c)):
            s.put(x.inputs[i], v)
        return x.outputs[0]
    def rng(s, v, a, b, c=0.0, d=1.0):
        x = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        for i, q in enumerate((v, a, b, c, d)):
            s.put(x.inputs[i], q)
        return x.outputs[0]
    def mix(s, f, a, b):
        x = s.n('ShaderNodeMix', data_type='RGBA')
        s.put(x.inputs[0], f)
        s.put(x.inputs[6], a)
        s.put(x.inputs[7], b)
        return x.outputs[2]
    def noise(s, vec, scale, detail=4.0, rough=0.5):
        x = s.n('ShaderNodeTexNoise')
        s.put(x.inputs['Vector'], vec)
        x.inputs['Scale'].default_value = scale
        x.inputs['Detail'].default_value = detail
        x.inputs['Roughness'].default_value = rough
        return x.outputs[0]
    def bump(s, h, strength, dist):
        b = s.n('ShaderNodeBump')
        b.inputs['Strength'].default_value = strength
        b.inputs['Distance'].default_value = dist
        s.put(b.inputs['Height'], h)
        return b.outputs[0]
def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return (m, NT(m.node_tree), next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')), next((n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL')))
def flat(name, col, rough=0.35, metal=0.0, coat=0.0, emit=0.0):
    m, N, p, o = material(name)
    p.inputs['Base Color'].default_value = lin(col)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Coat Weight'].default_value = coat
    if emit:
        p.inputs['Emission Color'].default_value = lin(col)
        p.inputs['Emission Strength'].default_value = emit
    return m
def glass(name, tint='#DDF2FF', edge=0.75, face=0.035):
    m, N, p, o = material(name)
    g = N.n('ShaderNodeBsdfGlossy')
    g.inputs['Roughness'].default_value = 0.03
    g.inputs['Color'].default_value = lin(tint)
    tr = N.n('ShaderNodeBsdfTransparent')
    lw = N.n('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.28
    x = N.n('ShaderNodeMixShader')
    N.put(x.inputs[0], N.m('ADD', face, N.m('MULTIPLY', lw.outputs['Facing'], edge)))
    N.t.links.new(tr.outputs[0], x.inputs[1])
    N.t.links.new(g.outputs[0], x.inputs[2])
    N.t.links.new(x.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'
    return m
def mesh(name, build, mat, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, smooth=False, bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    build(bm)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me), parent)
    o.location = loc
    o.rotation_euler = rot
    if smooth:
        for q in me.polygons:
            q.use_smooth = True
    if bevel and len(me.polygons) > 40:
        for q in me.polygons:
            q.use_smooth = len(q.vertices) == 4
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width = bevel
        b.segments = 3
        b.limit_method = 'ANGLE'
    return o
def box(sz, mat, **k):
    def f(bm):
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
    return mesh('box', f, mat, **k)
def cyl(r, h, mat, r2=None, seg=64, caps=True, **k):
    return mesh('cyl', lambda bm: bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h), mat, **k)
def ball(sz, mat, **k):
    def f(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1)
        bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
    return mesh('ball', f, mat, smooth=True, **k)
def text(s, size, mat, extrude=0.004, **k):
    c = bpy.data.curves.new('text', 'FONT')
    c.body = s
    c.size = size
    c.align_x = 'CENTER'
    c.align_y = 'CENTER'
    c.extrude = extrude
    c.materials.append(mat)
    try:
        c.font = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Arial Bold.ttf', check_existing=True)
    except RuntimeError:
        pass
    o = link(bpy.data.objects.new('text', c), k.get('parent'))
    o.location = k.get('loc', (0, 0, 0))
    o.rotation_euler = k.get('rot', (0, 0, 0))
    return o
def area(loc, look, size, power, col='#FFFFFF', size_y=None, spec=1.0):
    l = bpy.data.lights.new('area', 'AREA')
    l.energy = power
    l.color = lin(col)[:3]
    l.size = size
    if size_y:
        l.shape = 'RECTANGLE'
        l.size_y = size_y
    l.specular_factor = spec
    o = link(bpy.data.objects.new('area', l))
    o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
def bake(o, ch, arr, f0=0):
    a = np.asarray(arr, float)
    a = a[:, None] if a.ndim == 1 else a
    ad = o.animation_data or o.animation_data_create()
    if not ad.action:
        ad.action = bpy.data.actions.new(o.name + '_a')
    for i in range(a.shape[1]):
        fc = ad.action.fcurve_ensure_for_datablock(o, ch, index=i)
        fc.keyframe_points.add(len(a))
        co = np.empty(len(a) * 2)
        co[::2] = np.arange(len(a)) + f0
        co[1::2] = a[:, i]
        fc.keyframe_points.foreach_set('co', co)
        fc.keyframe_points.foreach_set('interpolation', np.ones(len(a), np.int32))
        fc.update()
def loft(secs, mat, seg=28, pw=2.6, axis='y', **k):
    def f(bm):
        rings = []
        for y, w, h, z in secs:
            r = []
            for i in range(seg):
                a = 2 * math.pi * i / seg
                c = math.cos(a)
                s = math.sin(a)
                x_ = w * math.copysign(abs(c) ** (2 / pw), c)
                z_ = z + h * math.copysign(abs(s) ** (2 / pw), s)
                r.append(bm.verts.new((x_, y, z_) if axis == 'y' else (y, x_, z_) if axis == 'x' else (x_, z_, y)))
            rings.append(r)
        for p, q in zip(rings, rings[1:]):
            for i in range(seg):
                bm.faces.new((p[i], p[(i + 1) % seg], q[(i + 1) % seg], q[i]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = mesh('loft', f, mat, **k)
    for p in o.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    return o
def slab(pts, th, mat, **k):
    def f(bm):
        a = bm.faces.new([bm.verts.new((x, y, -th / 2)) for x, y in pts])
        r = bmesh.ops.extrude_face_region(bm, geom=[a])
        bmesh.ops.translate(bm, vec=(0, 0, th), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh('slab', f, mat, **k)
def tube(pts, r, mat, seg=10, **k):
    c = bpy.data.curves.new('tube', 'CURVE')
    c.dimensions = '3D'
    c.bevel_depth = r
    c.bevel_resolution = 3
    s = c.splines.new('POLY')
    s.points.add(len(pts) - 1)
    for q, p in zip(s.points, pts):
        q.co = (*p, 1)
    c.materials.append(mat)
    c.use_fill_caps = True
    o = link(bpy.data.objects.new('tube', c), k.get('parent'))
    o.location = k.get('loc', (0, 0, 0))
    return o
def null(name='null', parent=None, loc=(0, 0, 0)):
    e = link(bpy.data.objects.new(name, None), parent)
    e.location = loc
    return e
def glow(name, col, k, col2=None):
    m, N, p, o = material(name)
    e = N.n('ShaderNodeEmission')
    oi = N.n('ShaderNodeObjectInfo')
    e.inputs[0].default_value = lin(col)
    N.put(e.inputs[1], N.m('MULTIPLY', oi.outputs['Alpha'], k))
    t = N.n('ShaderNodeBsdfTransparent')
    x = N.n('ShaderNodeMixShader')
    N.put(x.inputs[0], N.m('MINIMUM', 1, N.m('MULTIPLY', oi.outputs['Alpha'], 3)))
    if col2:
        lw = N.n('ShaderNodeLayerWeight')
        N.put(e.inputs[0], N.mix(lw.outputs['Facing'], lin(col), lin(col2)))
    N.t.links.new(t.outputs[0], x.inputs[1])
    N.t.links.new(e.outputs[0], x.inputs[2])
    N.t.links.new(x.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'
    return m
def fire(name, hot='#FFF2C0', mid='#FF8A1E', cool='#5A1608', k=16, scale=1.6):
    m, N, p, o = material(name)
    oi = N.n('ShaderNodeObjectInfo')
    life = oi.outputs['Alpha']
    P = N.n('ShaderNodeTexCoord').outputs['Object']
    v = N.n('ShaderNodeVectorMath', operation='ADD')
    N.put(v.inputs[0], P)
    c = N.n('ShaderNodeCombineXYZ')
    for i in range(3):
        N.put(c.inputs[i], N.m('MULTIPLY', oi.outputs['Random'], 40 + 9 * i))
    N.put(v.inputs[1], c.outputs[0])
    n = N.noise(v.outputs[0], scale, 6, 0.62)
    lw = N.n('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.5
    core = N.m('SUBTRACT', 1, lw.outputs['Facing'])
    heat = N.m('MULTIPLY', N.m('ADD', core, N.m('MULTIPLY', N.m('SUBTRACT', n, 0.5), 1.7)), N.m('ADD', life, 0.12))
    al = N.rng(N.m('ADD', N.m('ADD', N.m('MULTIPLY', core, 0.95), N.m('MULTIPLY', N.m('SUBTRACT', n, 0.5), 2.6)), N.m('MULTIPLY', life, 0.45)), 0.62, 0.98)
    e = N.n('ShaderNodeEmission')
    N.put(e.inputs[0], N.mix(N.rng(heat, 0.12, 0.5), lin(cool), N.mix(N.rng(heat, 0.4, 0.95), lin(mid), lin(hot))))
    N.put(e.inputs[1], N.m('ADD', 0.25, N.m('MULTIPLY', N.m('POWER', N.m('MAXIMUM', heat, 0), 1.6), k)))
    t = N.n('ShaderNodeBsdfTransparent')
    x = N.n('ShaderNodeMixShader')
    N.put(x.inputs[0], al)
    N.t.links.new(t.outputs[0], x.inputs[1])
    N.t.links.new(e.outputs[0], x.inputs[2])
    N.t.links.new(x.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'
    return m
def dust(name, col, glowk=0.42):
    m, N, p, o = material(name)
    oi = N.n('ShaderNodeObjectInfo')
    P = N.n('ShaderNodeTexCoord').outputs['Object']
    v = N.n('ShaderNodeVectorMath', operation='ADD')
    N.put(v.inputs[0], P)
    c = N.n('ShaderNodeCombineXYZ')
    for i in range(3):
        N.put(c.inputs[i], N.m('MULTIPLY', oi.outputs['Random'], 30 + 11 * i))
    N.put(v.inputs[1], c.outputs[0])
    n = N.noise(v.outputs[0], 1.5, 5, 0.6)
    lw = N.n('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.5
    core = N.m('SUBTRACT', 1, lw.outputs['Facing'])
    al = N.m('MULTIPLY', N.rng(N.m('ADD', core, N.m('MULTIPLY', N.m('SUBTRACT', n, 0.5), 1.7)), 0.3, 1.05), oi.outputs['Alpha'])
    df = N.n('ShaderNodeBsdfDiffuse')
    df.inputs[0].default_value = lin(col)
    tl = N.n('ShaderNodeEmission')
    tl.inputs[0].default_value = lin(col)
    tl.inputs[1].default_value = glowk
    a_ = N.n('ShaderNodeAddShader')
    N.t.links.new(df.outputs[0], a_.inputs[0])
    N.t.links.new(tl.outputs[0], a_.inputs[1])
    t = N.n('ShaderNodeBsdfTransparent')
    x = N.n('ShaderNodeMixShader')
    N.put(x.inputs[0], al)
    N.t.links.new(t.outputs[0], x.inputs[1])
    N.t.links.new(a_.outputs[0], x.inputs[2])
    N.t.links.new(x.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'
    return m
sc = bpy.context.scene
R = random.Random(11)
END = 511
F = np.arange(END + 1)
Q90 = (math.pi / 2, 0, 0)
fbm = lambda x, y, z=0.0, o=5: sum((noise.noise(Vector((x * 2 ** i, y * 2 ** i, z + i * 7))) / 2 ** i for i in range(o)))
ridge = lambda x, y, z=0.0, o=6: sum(((1 - abs(noise.noise(Vector((x * 2 ** i, y * 2 ** i, z + i * 5))) * 1.6)) ** 2 / 2 ** i for i in range(o)))
W = bpy.data.worlds.new('dusk')
sc.world = W
W.use_nodes = True
N = NT(W.node_tree)
bg = next((n for n in W.node_tree.nodes if n.type == 'BACKGROUND'))
g = N.n('ShaderNodeTexCoord').outputs['Generated']
s = N.n('ShaderNodeSeparateXYZ')
N.put(s.inputs[0], g)
z = s.outputs[2]
sky = N.mix(N.rng(z, -0.02, 0.16), lin('#F0A07A'), N.mix(N.rng(z, 0.08, 0.34), lin('#7E6FA8'), N.mix(N.rng(z, 0.24, 0.8), lin('#27407E'), lin('#0A1230'))))
mp = N.n('ShaderNodeMapping')
mp.inputs['Scale'].default_value = (1.2, 1.2, 6.5)
N.put(mp.inputs[0], g)
cl = N.m('MULTIPLY', N.rng(N.noise(mp.outputs[0], 1.7, 10, 0.62), 0.5, 0.74), N.rng(z, 0.03, 0.16))
sky = N.mix(N.m('MULTIPLY', cl, 0.55), sky, N.mix(N.rng(z, 0.1, 0.4), lin('#FFC0A0'), lin('#5E6CA8')))
vo = N.n('ShaderNodeTexVoronoi')
vo.inputs['Scale'].default_value = 95
N.put(vo.inputs['Vector'], g)
tw = N.noise(g, 40, 2)
st = N.m('MULTIPLY', N.m('MULTIPLY', N.rng(vo.outputs['Distance'], 0.1, 0.02), N.rng(tw, 0.48, 0.72)), N.m('MULTIPLY', N.rng(z, 0.16, 0.42), N.m('SUBTRACT', 1, cl)))
N.put(bg.inputs[0], N.mix(st, sky, lin('#FFFFFF')))
N.put(bg.inputs[1], N.m('ADD', 0.85, N.m('MULTIPLY', st, 3.0)))
m, N, p, o = material('moon')
P = N.n('ShaderNodeTexCoord').outputs['Object']
e = N.n('ShaderNodeEmission')
N.put(e.inputs[0], N.mix(N.rng(N.noise(P, 0.55, 7, 0.6), 0.4, 0.62), lin('#FFF6E0'), lin('#B9B4B6')))
e.inputs[1].default_value = 2.4
N.t.links.new(e.outputs[0], o.inputs[0])
moon = ball((2.6, 2.6, 2.6), m, loc=(15.5, 118, 50))
moon.visible_shadow = False
def fogged(N, p, o, near, far, top, col='#8A7FA6', k=0.85):
    d = N.n('ShaderNodeCameraData').outputs['View Distance']
    e = N.n('ShaderNodeEmission')
    e.inputs[0].default_value = lin(col)
    e.inputs[1].default_value = k
    x = N.n('ShaderNodeMixShader')
    N.put(x.inputs[0], N.rng(d, near, far, 0, top))
    N.t.links.new(p.outputs[0], x.inputs[1])
    N.t.links.new(e.outputs[0], x.inputs[2])
    N.t.links.new(x.outputs[0], o.inputs[0])
def range_(y0, y1, hgt, sd, snowline, tint, nx=230, ny=90):
    def f(bm):
        V = [[bm.verts.new((x, y, hgt * (ridge(x * 0.021 + sd, y * 0.021, sd) - 0.8) * min(1, (y - y0) / 16) * (1 - 0.25 * abs(x) / 110) - 1)) for x in np.linspace(-115, 115, nx)] for y in np.linspace(y0, y1, ny)]
        for i in range(ny - 1):
            for j in range(nx - 1):
                bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
    m, N, p, o = material('mountain')
    G = N.n('ShaderNodeNewGeometry')
    s = N.n('ShaderNodeSeparateXYZ')
    N.put(s.inputs[0], G.outputs['Position'])
    t = N.n('ShaderNodeSeparateXYZ')
    N.put(t.inputs[0], G.outputs['Normal'])
    n = N.noise(G.outputs['Position'], 0.22, 9, 0.65)
    hh = N.m('ADD', s.outputs[2], N.m('MULTIPLY', N.m('SUBTRACT', n, 0.5), 16))
    sn = N.m('MULTIPLY', N.rng(hh, snowline, snowline + 7), N.rng(t.outputs[2], 0.42, 0.66))
    N.put(p.inputs['Base Color'], N.mix(sn, N.mix(n, lin('#2A2C3C'), lin(tint)), lin('#E6ECFA')))
    p.inputs['Roughness'].default_value = 0.9
    N.put(p.inputs['Normal'], N.bump(n, 0.7, 0.8))
    fogged(N, p, o, 40, 190, 0.8)
    return mesh('range', f, m, smooth=True)
range_(62, 150, 30, 3.1, 13, '#5B5468')
range_(40, 62, 9.5, 7.7, 30, '#33403F', nx=200, ny=50)
def gz(x, y):
    shore = -3.7 + 0.9 * fbm(x * 0.16, 2.0, 1) + 0.05 * abs(x)
    d = y - shore
    base = 0.32 * math.tanh(d * 0.55) if d > 0 else d * 0.22
    lift = max(0, y - 5) * 0.055 + max(0, abs(x) - 6) * 0.05
    flat_ = 1 - math.exp(-((x / 3.4) ** 2 + ((y - 0.1) / 2.8) ** 2) ** 2)
    return base + (lift + 0.22 * fbm(x * 0.32, y * 0.32, 4) + 0.05 * fbm(x * 1.7, y * 1.7, 9)) * flat_ * min(1, max(0.12, d * 0.6))
def shoref(bm):
    xs = np.concatenate([np.linspace(-46, -11, 50)[:-1], np.linspace(-11, 11, 210), np.linspace(11, 46, 50)[1:]])
    ys = np.concatenate([np.linspace(-9, 9, 190), np.linspace(9, 46, 70)[1:]])
    V = [[bm.verts.new((x, y, gz(x, y))) for x in xs] for y in ys]
    for i in range(len(ys) - 1):
        for j in range(len(xs) - 1):
            bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
m, N, p, o = material('ground')
G = N.n('ShaderNodeNewGeometry').outputs['Position']
s = N.n('ShaderNodeSeparateXYZ')
N.put(s.inputs[0], G)
n1 = N.noise(G, 1.1, 8, 0.65)
n2 = N.noise(G, 16, 6, 0.7)
wet = N.rng(s.outputs[2], 0.02, 0.17)
path = N.m('MULTIPLY', N.rng(N.m('ABSOLUTE', N.m('ADD', s.outputs[0], N.m('MULTIPLY', N.m('SUBTRACT', n1, 0.5), 1.3))), 0.45, 0.95, 1, 0), N.rng(s.outputs[1], -1.2, -1.9))
moss = N.rng(n1, 0.44, 0.6)
c = N.mix(moss, lin('#4A3B26'), lin('#3F5226'))
c = N.mix(path, c, lin('#7A6244'))
c = N.mix(N.rng(s.outputs[2], 0.12, 0.28), N.mix(n2, lin('#6E6048'), lin('#8E7D60')), c)
N.put(p.inputs['Base Color'], N.mix(wet, lin('#2A241C'), c))
N.put(p.inputs['Roughness'], N.rng(s.outputs[2], 0.0, 0.2, 0.25, 0.95))
N.put(p.inputs['Normal'], N.bump(N.m('ADD', n2, n1), 0.6, 0.05))
mesh('shore', shoref, m, smooth=True)
m, N, p, o = material('water')
G = N.n('ShaderNodeNewGeometry').outputs['Position']
W1, W2 = [N.n('ShaderNodeTexNoise', noise_dimensions='4D') for _ in (0, 1)]
MA = N.n('ShaderNodeMapping')
MA.inputs['Scale'].default_value = (0.55, 1.5, 1)
N.put(MA.inputs[0], G)
for q, (nd, sc_, sp_) in enumerate(((W1, 1.0, 0.01), (W2, 4.6, 0.022))):
    N.put(nd.inputs['Vector'], MA.outputs[0])
    nd.inputs['Scale'].default_value = sc_
    nd.inputs['Detail'].default_value = 3
    nd.inputs['W'].default_value = q * 3
    nd.inputs['W'].keyframe_insert('default_value', frame=0)
    nd.inputs['W'].default_value = q * 3 + sp_ * END
    nd.inputs['W'].keyframe_insert('default_value', frame=END)
for layer in m.node_tree.animation_data.action.layers:
    for strip_ in layer.strips:
        for bag in strip_.channelbags:
            for fc in bag.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
p.inputs['Base Color'].default_value = lin('#0B2230')
p.inputs['Roughness'].default_value = 0.045
p.inputs['IOR'].default_value = 1.33
p.inputs['Specular IOR Level'].default_value = 0.75
N.put(p.inputs['Normal'], N.bump(N.m('ADD', N.m('MULTIPLY', W1.outputs[0], 1.0), N.m('MULTIPLY', W2.outputs[0], 0.16)), 0.2, 0.09))
lake = box((260, 130, 0.02), m, loc=(0, -20, 0))
def wood(name, a, b, rough=0.75, along=(6, 6, 0.7), k=2.4, moss_=0.0):
    m, N, p, o = material(name)
    P = N.n('ShaderNodeTexCoord').outputs['Object']
    mp = N.n('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = along
    N.put(mp.inputs[0], P)
    rn = N.n('ShaderNodeObjectInfo').outputs['Random']
    v = N.n('ShaderNodeVectorMath', operation='ADD')
    N.put(v.inputs[0], mp.outputs[0])
    cb = N.n('ShaderNodeCombineXYZ')
    N.put(cb.inputs[0], N.m('MULTIPLY', rn, 37))
    N.put(cb.inputs[2], N.m('MULTIPLY', rn, 11))
    N.put(v.inputs[1], cb.outputs[0])
    n = N.noise(v.outputs[0], k, 9, 0.68)
    w = N.noise(v.outputs[0], k * 7, 4, 0.6)
    c = N.mix(N.m('ADD', N.m('MULTIPLY', n, 0.75), N.m('MULTIPLY', rn, 0.3)), lin(a), lin(b))
    if moss_:
        G = N.n('ShaderNodeNewGeometry').outputs['Position']
        c = N.mix(N.m('MULTIPLY', N.rng(N.noise(G, 1.5, 7, 0.7), 0.54, 0.66), moss_), c, lin('#4F6A2C'))
    N.put(p.inputs['Base Color'], c)
    p.inputs['Roughness'].default_value = rough
    N.put(p.inputs['Normal'], N.bump(N.m('ADD', n, N.m('MULTIPLY', w, 0.4)), 0.65, 0.02))
    return m
LOG = wood('log', '#3E2212', '#9A6234', 0.7)
PLK = wood('plank', '#4A3018', '#A37A4C', 0.8, (6, 0.7, 6))
SHG = wood('shingle', '#2B1E1A', '#6B5044', 0.9, (7, 2, 2), 2.0, 0.85)
OLD = wood('old', '#4C443A', '#8C8070', 0.85, (6, 0.8, 6))
BRK = wood('bark', '#1C130E', '#5A4334', 0.95, (5, 5, 0.9))
IRN = flat('iron', '#1C1C20', 0.45, 0.8)
BRASS = flat('brass', '#D7A24C', 0.25, 1)
BLK = flat('black', '#0B0908', 0.6)
GLS = glass('pane', face=0.05, edge=0.5)
m, N, p, o = material('stone')
P = N.n('ShaderNodeTexCoord').outputs['Object']
rn = N.n('ShaderNodeObjectInfo').outputs['Random']
n = N.noise(P, 5, 9, 0.7)
N.put(p.inputs['Base Color'], N.mix(N.m('ADD', N.m('MULTIPLY', n, 0.6), N.m('MULTIPLY', rn, 0.5)), lin('#3E3C40'), lin('#A09A92')))
p.inputs['Roughness'].default_value = 0.9
N.put(p.inputs['Normal'], N.bump(n, 0.8, 0.03))
STN = m
def rockf(bm, sd=0):
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    for v in bm.verts:
        setattr(v, 'co', v.co * (1 + 0.34 * noise.noise(v.co * 1.1 + Vector((sd, 0, 0))) + 0.1 * noise.noise(v.co * 3.2 + Vector((sd, 3, 0)))))
def proto(name, f, mat, smooth=True):
    o = mesh(name, f, mat, smooth=smooth)
    me = o.data
    bpy.data.objects.remove(o)
    return me
def put(me, loc, scl, rot=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(me.name, me), parent)
    o.location = loc
    o.scale = scl if hasattr(scl, '__len__') else (scl,) * 3
    o.rotation_euler = rot
    return o
ROCKS = [proto('rock', lambda bm: rockf(bm, k * 9.0), STN) for k in range(5)]
HW = 2.1
HD = 1.6
LR = 0.135
NL = 10
FLOOR = 0.42
TOP = FLOOR + NL * LR * 1.86
def logs(length, x, y, z, turn, cuts=()):
    spans = [(-length / 2, length / 2)]
    for a, b in cuts:
        spans = [q for s0, s1 in spans for q in ((s0, min(s1, a)), (max(s0, b), s1)) if q[1] - q[0] > 0.05]
    for a, b in spans:
        c = (a + b) / 2
        cyl(LR * R.uniform(0.94, 1.05), b - a, LOG, r2=LR * R.uniform(0.92, 1.03), loc=(x + (c if not turn else 0), y + (c if turn else 0), z), rot=(math.pi / 2 if turn else 0, 0 if turn else math.pi / 2, 0), smooth=True, seg=18)
WIN = ((-1.25, 0.38), (1.25, 0.38))
DOORW = 0.46
WZ = (FLOOR + 0.62, FLOOR + 1.55)
for i in range(NL):
    z = FLOOR + LR + i * LR * 1.86
    ov = 0.34 + R.uniform(-0.05, 0.05)
    opens = [(-DOORW, DOORW)] if z < FLOOR + 1.95 else []
    if WZ[0] < z < WZ[1]:
        opens += [(c - w, c + w) for c, w in WIN]
    logs(2 * (HW + ov), 0, -HD, z, False, sorted(opens))
    logs(2 * (HW + ov), 0, HD, z, False)
    for q in (-1, 1):
        logs(2 * (HD + ov), q * HW, 0, z + LR * 0.93, True, [(-0.42, 0.42)] if WZ[0] < z < WZ[1] else [])
chink = flat('chink', '#8C7A62', 0.95)
for dx_, dy_, cx_, cy_ in ((2 * HW - 0.1, 0.06, 0, HD - 0.02), (0.06, 2 * HD - 0.1, -HW, 0), (0.06, 2 * HD - 0.1, HW, 0)):
    box((dx_, dy_, TOP - FLOOR), chink, loc=(cx_, cy_, (TOP + FLOOR) / 2))
box((2 * HW, 2 * HD, 0.1), PLK, loc=(0, 0, FLOOR))
for x0, x1 in ((-HW, -1.63), (-0.87, -DOORW), (DOORW, 0.87), (1.63, HW)):
    box((x1 - x0, 0.05, TOP - FLOOR), chink, loc=((x0 + x1) / 2, -HD, (TOP + FLOOR) / 2))
for c, w in WIN:
    for z0, z1 in ((FLOOR, WZ[0]), (WZ[1], TOP)):
        box((2 * w, 0.05, z1 - z0), chink, loc=(c, -HD, (z0 + z1) / 2))
PITCH = 0.7
RISE = 1.75
EAVE = 0.55
SL = math.hypot(HW + EAVE, RISE * (HW + EAVE) / HW)
AN = math.atan2(RISE, HW)
for q in (-1, 1):
    n = 15
    for i in range(n):
        x = -HW + (i + 0.5) * 2 * HW / n
        h = RISE * (1 - abs(x) / HW)
        box((2 * HW / n - 0.012, 0.05, h + 0.06), OLD if q > 0 else PLK, loc=(x, q * (HD - 0.01), TOP + h / 2), bevel=0.006)
    box((0.62, 0.06, 0.62), PLK, loc=(0, q * (HD + 0.02), TOP + 0.62), rot=(0, math.pi / 4, 0), bevel=0.01)
    box((0.42, 0.08, 0.42), flat('attic', '#FFB45A', 0.6, 0, 0, 3.2), loc=(0, q * (HD + 0.025), TOP + 0.62), rot=(0, math.pi / 4, 0))
    for a, b in ((0.03, 0.44), (0.44, 0.03)):
        box((a, 0.1, b), PLK, loc=(0, q * (HD + 0.03), TOP + 0.62), rot=(0, math.pi / 4, 0))
for sd in (-1, 1):
    for y in np.linspace(-HD - 0.62, HD + 0.45, 9):
        box((SL + 0.05, 0.09, 0.13), PLK, loc=(sd * (HW + EAVE) / 2, y, TOP + RISE - RISE * (HW + EAVE) / HW / 2 - 0.02), rot=(0, sd * AN, 0), bevel=0.01)
    rows = 17
    for r_ in range(rows):
        t = (r_ + 0.5) / rows
        y = -HD - 0.72
        while y < HD + 0.55:
            w = R.uniform(0.13, 0.24)
            d = SL * (1 - t)
            x = sd * d * math.cos(AN)
            z = TOP + RISE - d * math.sin(AN) + 0.105 + 0.004 * R.random()
            box((SL / rows * 1.75, w - 0.008, 0.022), SHG, loc=(x, y + w / 2, z), rot=(R.uniform(-0.02, 0.02), sd * (AN - 0.075 + R.uniform(-0.02, 0.02)), R.uniform(-0.03, 0.03)))
            y += w
    for y in (-HD - 0.74, HD + 0.57):
        box((SL + 0.1, 0.045, 0.19), OLD, loc=(sd * (HW + EAVE) / 2, y, TOP + RISE - RISE * (HW + EAVE) / HW / 2 + 0.03), rot=(0, sd * AN, 0), bevel=0.01)
for i in range(12):
    box((0.17, 0.32, 0.03), SHG, loc=(0.055 * (-1) ** i, -HD - 0.6 + i * 0.35, TOP + RISE + 0.14), rot=(0, 0.6 * (-1) ** i, 0))
GLOWW = flat('lamplight', '#FFB458', 0.6, 0, 0, 3.4)
CUR = flat('curtain', '#C9553A', 0.9, 0, 0, 0.5)
for c, w in WIN:
    zc = (WZ[0] + WZ[1]) / 2
    hh = (WZ[1] - WZ[0]) / 2
    box((2 * w, 0.03, 2 * hh), GLS, loc=(c, -HD - 0.03, zc))
    box((2 * w + 0.3, 0.02, 2 * hh + 0.3), GLOWW, loc=(c, -HD + 0.62, zc))
    for sz, dx, dz in (((0.09, 0.12, 2 * hh + 0.2), -w - 0.03, 0), ((0.09, 0.12, 2 * hh + 0.2), w + 0.03, 0), ((2 * w + 0.26, 0.14, 0.1), 0, hh + 0.05), ((2 * w + 0.34, 0.2, 0.08), 0, -hh - 0.05)):
        box(sz, OLD, loc=(c + dx, -HD - 0.1, zc + dz), bevel=0.012)
    for sz, dz in (((0.035, 0.04, 2 * hh), 0), ((2 * w, 0.04, 0.035), 0.12)):
        box(sz, OLD, loc=(c, -HD - 0.05, zc + dz))
    for q in (-1, 1):
        slab([(0, -hh), (q * 0.2, -hh), (q * 0.13, -0.05), (q * 0.24, hh), (0, hh)], 0.02, CUR, loc=(c - q * w, -HD + 0.06, zc), rot=Q90)
    box((2 * w + 0.24, 0.22, 0.18), PLK, loc=(c, -HD - 0.24, WZ[0] - 0.2), bevel=0.01)
    for k in range(10):
        ball((0.055, 0.055, 0.055), flat('bloom', '#E8505B' if k % 2 else '#FFD9E0', 0.7), loc=(c - w + 0.05 + k * 0.085, -HD - 0.25 + R.uniform(-0.06, 0.06), WZ[0] - 0.06 + R.uniform(-0.02, 0.05)))
box((2 * DOORW, 0.08, 1.92), PLK, loc=(0, -HD + 0.02, FLOOR + 0.96))
for i in range(6):
    box((0.15, 0.03, 1.88), PLK, loc=(-0.375 + 0.15 * i, -HD - 0.04, FLOOR + 0.95), bevel=0.012)
for z in (0.35, 1.55):
    box((0.5, 0.02, 0.045), IRN, loc=(-0.18, -HD - 0.065, FLOOR + z), bevel=0.006)
torus_ = [(0.36 + 0.045 * math.cos(t), -HD - 0.075, FLOOR + 0.95 + 0.045 * math.sin(t)) for t in np.linspace(0, 6.283, 13)]
tube(torus_, 0.011, BRASS)
for sz, x, z in (((0.1, 0.14, 2.0), -DOORW - 0.03, FLOOR + 1.0), ((0.1, 0.14, 2.0), DOORW + 0.03, FLOOR + 1.0), ((1.14, 0.16, 0.12), 0, FLOOR + 2.0)):
    box(sz, OLD, loc=(x, -HD - 0.07, z), bevel=0.012)
for i in range(24):
    box((0.19, 1.25, 0.05), OLD, loc=(-HW - 0.12 + i * 0.198 - 0.02, -HD - 0.72, FLOOR - 0.03 + R.uniform(-0.004, 0.004)), rot=(0, 0, R.uniform(-0.006, 0.006)), bevel=0.006)
for x in (-HW - 0.05, -0.72, 0.72, HW + 0.05):
    cyl(0.065, TOP - FLOOR + 0.05, LOG, loc=(x, -HD - 1.22, (TOP + FLOOR) / 2), smooth=True, seg=14)
    cyl(0.09, 0.5, OLD, loc=(x, -HD - 1.22, FLOOR - 0.28), smooth=True, seg=14)
box((2 * HW + 0.5, 0.12, 0.14), LOG, loc=(0, -HD - 1.22, TOP + 0.02), bevel=0.02)
for q in (-1, 1):
    for z in (0.28, 0.72):
        box((1.38, 0.05, 0.06), OLD, loc=(q * 1.42, -HD - 1.22, FLOOR + z), bevel=0.01)
for q in (-1, 1):
    for k in range(11):
        cyl(0.018, 0.46, OLD, loc=(q * (0.85 + 0.115 * k), -HD - 1.22, FLOOR + 0.5), seg=8)
for k in range(3):
    box((1.3, 0.3, 0.07), OLD, loc=(0, -HD - 1.48 - 0.27 * k, FLOOR - 0.12 - 0.12 * k), bevel=0.012)
for i in range(24):
    box((R.uniform(0.16, 0.24), 1.62, 0.026), SHG, loc=(-HW - 0.35 + i * 0.205, -HD - 0.7, TOP + 0.16 + 0.0 * i), rot=(0.17, 0, R.uniform(-0.01, 0.01)))
box((0.95, 0.34, 0.045), PLK, loc=(1.42, -HD - 0.42, FLOOR + 0.42), bevel=0.01)
for q in (-1, 1):
    box((0.05, 0.32, 0.42), PLK, loc=(1.42 + q * 0.42, -HD - 0.42, FLOOR + 0.2))
box((0.95, 0.04, 0.34), PLK, loc=(1.42, -HD - 0.26, FLOOR + 0.66), rot=(-0.18, 0, 0), bevel=0.01)
LT = null('lantern', None, (-0.72, -HD - 1.02, TOP - 0.08))
bake(LT, 'rotation_euler', np.stack([0.05 * np.sin(F * 0.06), 0.07 * np.sin(F * 0.047 + 1), F * 0], 1))
tube([(0, 0, 0), (0, 0, -0.16)], 0.006, IRN, parent=LT)
cyl(0.075, 0.02, IRN, loc=(0, 0, -0.17), parent=LT)
cyl(0.075, 0.025, IRN, loc=(0, 0, -0.4), parent=LT)
for a in (0, 1.57, 3.14, 4.71):
    cyl(0.006, 0.22, IRN, loc=(0.065 * math.cos(a), 0.065 * math.sin(a), -0.285), parent=LT, seg=8)
fl = ball((0.035, 0.035, 0.065), flat('wickfire', '#FFC46A', 0.5, 0, 0, 30), loc=(0, 0, -0.29), parent=LT)
fl.visible_shadow = False
def lamp(loc, power, col, size=0.1, parent=None, flick=0):
    l = link(bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'POINT')), parent)
    l.location = loc
    l.data.color = lin(col)[:3]
    l.data.shadow_soft_size = size
    bake(l.data, 'energy', power * (1 + flick * (np.sin(F * 0.83) * 0.5 + np.sin(F * 2.1 + 1) * 0.3 + np.sin(F * 3.7) * 0.2)))
    return l
lamp((0, 0, -0.3), 16, '#FFB25A', 0.04, LT, 0.1)
lamp((0, -0.4, FLOOR + 1.2), 120, '#FFAB55', 0.2, None, 0.03)
for c, w in WIN:
    lamp((c, -HD - 0.5, FLOOR + 1.1), 13, '#FFA850', 0.25)
for k in range(17):
    for j in range(7):
        a = j * 2 * math.pi / 7 + k * 0.45
        q = 0.27 / max(abs(math.cos(a)), abs(math.sin(a)))
        put(R.choice(ROCKS), (1.25 + min(0.27, q * 0.9) * math.cos(a) * 1.15, 0.75 + min(0.27, q * 0.9) * math.sin(a) * 1.15, TOP + 0.3 + k * 0.135), (R.uniform(0.13, 0.17), R.uniform(0.12, 0.16), 0.085), (R.uniform(-0.15, 0.15), R.uniform(-0.15, 0.15), R.random() * 6))
box((0.84, 0.84, 0.09), STN, loc=(1.25, 0.75, TOP + 2.62), bevel=0.03)
cyl(0.17, 0.2, BLK, loc=(1.25, 0.75, TOP + 2.72))
SMK = dust('smoke', '#B9B4C8', 0.35)
for i in range(26):
    t = (F + i * 12.0) % 312 / 312
    o = ball((1, 1, 1), SMK)
    o.visible_shadow = False
    bake(o, 'location', np.stack([1.25 + 2.3 * t ** 1.5 + 0.18 * np.sin(t * 9 + i), 0.75 + 0.3 * t, TOP + 2.75 + 4.4 * t ** 0.85], 1))
    sz = 0.13 + 0.95 * t ** 0.9
    bake(o, 'scale', np.stack([sz, sz, sz * 0.9], 1))
    bake(o, 'color', np.stack([F * 0 + 1, F * 0 + 1, F * 0 + 1, 0.22 * np.sin(math.pi * np.clip(t * 1.02, 0, 1)) ** 0.7 * (1 - t * 0.55)], 1))
    bake(o, 'rotation_euler', np.stack([t * 2 + i, t * 1.4, F * 0 + i], 1))
for r_ in range(6):
    for k in range(11 - r_ % 2):
        cyl(0.085, 0.62, BRK, loc=(HW + 0.62 + 0.0 * k, -1.05 + k * 0.175 + 0.0875 * (r_ % 2), gz(2.8, 0) + 0.1 + r_ * 0.152), rot=(0, math.pi / 2, 0), smooth=True, seg=12)
bx = -3.05
by = -1.9
bz = gz(bx, by)
cyl(0.24, 0.46, BRK, loc=(bx, by, bz + 0.2), smooth=True, seg=22)
cyl(0.225, 0.012, PLK, loc=(bx, by, bz + 0.436), seg=22)
tube([(bx + 0.02, by, bz + 0.52), (bx + 0.28, by - 0.04, bz + 0.92), (bx + 0.4, by - 0.05, bz + 1.08)], 0.017, PLK)
slab([(-0.05, -0.06), (0.13, -0.09), (0.15, 0.07), (-0.05, 0.05)], 0.035, IRN, loc=(bx - 0.02, by, bz + 0.52), rot=(math.pi / 2, 0.8, 0))
ry = -2.55
cyl(0.21, 0.56, LOG, loc=(2.55, ry, gz(2.55, ry) + 0.28), smooth=True, seg=24)
for z in (0.12, 0.44):
    cyl(0.222, 0.035, IRN, loc=(2.55, ry, gz(2.55, ry) + z), seg=24)
DX = 0.25
for i in range(26):
    y = -3.35 - i * 0.205
    box((1.22 + R.uniform(-0.05, 0.05), 0.18, 0.045), OLD, loc=(DX + R.uniform(-0.02, 0.02), y, 0.3 + R.uniform(-0.008, 0.008)), rot=(R.uniform(-0.012, 0.012), R.uniform(-0.012, 0.012), R.uniform(-0.02, 0.02)), bevel=0.008)
    for q in (-1, 1):
        cyl(0.01, 0.006, IRN, loc=(DX + q * 0.5, y, 0.326), seg=8)
for y in (-3.7, -5.2, -6.7, -8.3):
    for q in (-1, 1):
        cyl(0.075, 1.5, LOG, loc=(DX + q * 0.62, y, 0.02), smooth=True, seg=14)
    box((1.3, 0.09, 0.1), OLD, loc=(DX, y, 0.23))
BT = null('boat', None, (1.75, -6.3, 0.05))
bake(BT, 'location', np.stack([1.75 + 0.03 * np.sin(F * 0.02), -6.3 + 0.05 * np.sin(F * 0.013), 0.05 + 0.018 * np.sin(F * 0.05)], 1))
bake(BT, 'rotation_euler', np.stack([0.018 * np.sin(F * 0.043), 0.03 * np.sin(F * 0.05 + 1), 0.22 + 0.03 * np.sin(F * 0.016)], 1))
HUL = wood('hull', '#7A1F1A', '#A83A2C', 0.5, (6, 0.6, 6))
INS = wood('inside', '#5C4128', '#A17A4E', 0.7, (6, 0.6, 6))
def hullf(bm, off=0.0):
    V = []
    for t in np.linspace(0, 1, 26):
        w = 0.52 * math.sin(math.pi * (0.1 + 0.8 * t) ** 0.85) ** 0.75 * (1 if t < 0.93 else 0.9) - off
        y = -1.35 + 2.7 * t
        keel = -0.16 + 0.2 * abs(2 * t - 1) ** 3 + off
        top = 0.26 + 0.12 * abs(2 * t - 1) ** 2
        V.append([bm.verts.new((max(0.02, w) * math.sin(a) * 1.0 if abs(a) < 1.57 else max(0.02, w) * (1 if a > 0 else -1), y, keel + (top - keel) * (1 - math.cos(a)) ** 0.9)) for a in np.linspace(-1.5708, 1.5708, 15)])
    for i in range(25):
        for j in range(14):
            bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]) if off == 0 else (V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
mesh('hull', hullf, HUL, parent=BT, smooth=True).modifiers.new('t', 'SOLIDIFY').thickness = 0.025
for y, w in ((-0.62, 0.88), (0.05, 1.08), (0.72, 0.86)):
    box((0.88 * w, 0.2, 0.03), INS, loc=(0, y, 0.13), parent=BT, bevel=0.008)
for q in (-1, 1):
    tube([(q * 0.3, -0.75, 0.2), (q * 0.42, 0.55, 0.3), (q * 0.5, 1.25, 0.36)], 0.017, INS, parent=BT)
    box((0.1, 0.36, 0.018), INS, loc=(q * 0.27, -0.98, 0.18), rot=(0.08, 0, -q * 0.09), parent=BT, bevel=0.006)
tube([(1.62, -5.05, 0.38), (1.35, -4.95, 0.14), (1.05, -4.98, 0.16), (DX + 0.64, -5.2, 0.55)], 0.011, flat('rope', '#B79B6A', 0.9))
[tube([(DX + 0.62 + 0.09 * math.cos(t), -5.2 + 0.09 * math.sin(t), 0.6 + 0.004 * t) for t in np.linspace(0, 18, 60)], 0.011, flat('rope2', '#B79B6A', 0.9))]
m, N, p, o = material('needles')
rn = N.n('ShaderNodeObjectInfo').outputs['Random']
P = N.n('ShaderNodeTexCoord').outputs['Object']
N.put(p.inputs['Base Color'], N.mix(N.m('ADD', N.m('MULTIPLY', N.noise(P, 3, 4), 0.6), N.m('MULTIPLY', rn, 0.4)), lin('#122A20'), lin('#3E6A3E')))
p.inputs['Roughness'].default_value = 0.65
fogged(N, p, o, 16, 75, 0.72)
NDL = m
def pinef(bm, sd):
    q = random.Random(sd)
    for lv in range(30):
        t = lv / 30
        z = 0.1 + 0.9 * t
        r = 0.245 * (1 - t) ** 0.82 + 0.012
        nb = int(11 - 6 * t)
        for k in range(nb):
            a = k * 2 * math.pi / nb + lv * 1.9 + q.uniform(-0.2, 0.2)
            rr = r * q.uniform(0.75, 1.12)
            d = Vector((math.cos(a), math.sin(a), 0))
            s = Vector((-d.y, d.x, 0))
            nn = int(9 + 26 * (1 - t))
            for i in range(nn):
                u = (i + q.random()) / nn
                c = d * rr * u + Vector((0, 0, z - 0.16 * rr * u - 0.5 * rr * u * u * 0.35))
                w = rr * 0.34 * (1 - u * 0.72)
                sg = 1 if i % 2 else -1
                tip = c + s * sg * w * q.uniform(0.6, 1.1) + d * rr * 0.16 + Vector((0, 0, -0.012))
                h = Vector((0, 0, 0.0065)) + d * 0.0045
                bm.faces.new((bm.verts.new(c - h), bm.verts.new(c + h), bm.verts.new(tip)))
    for a in (0, 2, 4):
        bm.faces.new((bm.verts.new((0.02 * math.cos(a), 0.02 * math.sin(a), 0.94)), bm.verts.new((0.02 * math.cos(a + 2), 0.02 * math.sin(a + 2), 0.94)), bm.verts.new((0, 0, 1.03))))
def trunkf(bm):
    bmesh.ops.create_cone(bm, cap_ends=False, segments=10, radius1=0.022, radius2=0.003, depth=1.0)
    for v in bm.verts:
        setattr(v, 'co', v.co + Vector((0, 0, 0.5)))
PINES = [proto('pine', lambda bm: pinef(bm, k), NDL, False) for k in range(4)]
TRK = proto('trunk', trunkf, BRK)
def pine(x, y, h):
    z = gz(x, y) - 0.08
    a = R.random() * 6
    o = put(R.choice(PINES), (x, y, z), (h * R.uniform(0.9, 1.15), h * R.uniform(0.9, 1.15), h), (R.uniform(-0.02, 0.02), R.uniform(-0.02, 0.02), a))
    put(TRK, (x, y, z), h)
    ph = R.uniform(0, 6)
    bake(o, 'rotation_euler', np.stack([0.007 * np.sin(F * 0.045 + ph), 0.009 * np.sin(F * 0.037 + ph * 2), F * 0 + a], 1))
for x, y, h in ((-3.9, 1.6, 6.6), (4.3, 1.3, 5.6), (-5.7, 3.0, 8.4), (6.1, 3.3, 8.0), (-7.4, 0.6, 6.8), (7.7, -0.2, 6.2), (-3.0, 4.6, 7.6), (3.2, 5.0, 8.2), (0.4, 6.3, 7.6), (-5.0, -1.4, 3.0), (5.2, -1.2, 2.6)):
    pine(x, y, h)
for i in range(150):
    y = R.uniform(8, 40)
    x = R.uniform(-1, 1) * (5 + y * 0.62)
    pine(x, y, R.uniform(5.5, 9.5))
m, N, p, o = material('blade')
rn = N.n('ShaderNodeObjectInfo').outputs['Random']
P = N.n('ShaderNodeTexCoord').outputs['Object']
s = N.n('ShaderNodeSeparateXYZ')
N.put(s.inputs[0], P)
N.put(p.inputs['Base Color'], N.mix(N.rng(s.outputs[2], 0, 1), lin('#22301A'), N.mix(rn, lin('#6C8A3C'), lin('#A8A05A'))))
p.inputs['Roughness'].default_value = 0.6
GRS = m
def tuftf(bm, sd, n=26, lean=0.55, w=0.022):
    q = random.Random(sd)
    for _ in range(n):
        a = q.random() * 6.283
        b = Vector((q.gauss(0, 0.12), q.gauss(0, 0.12), 0))
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0)) * w
        h = q.uniform(0.5, 1)
        l_ = q.uniform(0.1, lean)
        v = [bm.verts.new(b - s), bm.verts.new(b + s), bm.verts.new(b + s * 0.7 + d * l_ * 0.3 * h + Vector((0, 0, 0.6 * h))), bm.verts.new(b - s * 0.7 + d * l_ * 0.3 * h + Vector((0, 0, 0.6 * h))), bm.verts.new(b + d * l_ * h + Vector((0, 0, h)))]
        bm.faces.new(v[:4])
        bm.faces.new((v[3], v[2], v[4]))
TUFT = [proto('tuft', lambda bm: tuftf(bm, k), GRS, False) for k in range(4)]
REED = [proto('reed', lambda bm: tuftf(bm, k + 9, 16, 0.22, 0.01), GRS, False) for k in range(3)]
for i in range(1500):
    x = R.uniform(-9, 9)
    y = R.uniform(-3.6, 8)
    z = gz(x, y)
    if z < 0.13 or (abs(x) < 2.75 and -3.0 < y < 1.9) or (abs(x - 0.1) < 0.8 and y < -1.5) or (HW + 0.2 < x < HW + 1.1 and -1.4 < y < 1):
        continue
    s = R.uniform(0.12, 0.34)
    put(R.choice(TUFT), (x, y, z - 0.01), (s, s, s * R.uniform(0.8, 1.3)), (0, 0, R.random() * 6))
for i in range(64):
    q = R.choice((-1, 1))
    x = q * R.uniform(2.6, 8.5)
    y = -3.75 - 0.045 * abs(x) + 0.9 * fbm(x * 0.16, 2.0, 1) * 0 + R.uniform(-0.7, 0.25)
    s = R.uniform(0.55, 1.1)
    o = put(R.choice(REED), (x, y, gz(x, y) - 0.05), (s * 0.8, s * 0.8, s), (0, 0, R.random() * 6))
    a = R.random() * 6
    bake(o, 'rotation_euler', np.stack([0.035 * np.sin(F * 0.05 + a), 0.045 * np.sin(F * 0.042 + a), F * 0 + a], 1))
CAT = flat('cattail', '#4A2A16', 0.9)
for i in range(26):
    q = R.choice((-1, 1))
    x = q * R.uniform(2.8, 7)
    y = -4.0 + R.uniform(-0.5, 0.3)
    h = R.uniform(0.8, 1.25)
    z = gz(x, y)
    tube([(x, y, z), (x + 0.03 * q, y, z + h)], 0.007, GRS)
    cyl(0.024, 0.17, CAT, loc=(x + 0.03 * q, y, z + h - 0.02), smooth=True, seg=10)
for i in range(210):
    x = R.uniform(-9, 9)
    y = -3.72 + 0.9 * fbm(x * 0.16, 2.0, 1) + R.gauss(0, 0.35)
    s = abs(R.gauss(0, 0.1)) + 0.035
    if abs(x - DX) > 0.8 or y > -3.2:
        put(R.choice(ROCKS), (x, y, gz(x, y) + s * 0.15), (s * R.uniform(1, 1.5), s, s * 0.65), (0, 0, R.random() * 6))
for i, (x, y, s) in enumerate(((-4.4, -3.9, 0.42), (-3.7, -4.25, 0.28), (3.7, -4.1, 0.38), (4.6, -3.8, 0.5), (5.4, -4.3, 0.3), (-6.0, -4.0, 0.55), (-2.0, -4.0, 0.2), (2.6, -4.0, 0.18))):
    put(ROCKS[i % 5], (x, y, gz(x, y) + 0.05), (s * 1.3, s, s * 0.75), (0, 0, i * 1.3))
CX = -2.45
CY = -3.0
CZ = gz(CX, CY)
for a in np.linspace(0, 6.283, 12)[:-1]:
    put(R.choice(ROCKS), (CX + 0.36 * math.cos(a), CY + 0.36 * math.sin(a), CZ + 0.05), (0.1, 0.085, 0.075), (0, 0, a))
for a in np.linspace(0, 6.283, 6)[:-1]:
    cyl(0.04, 0.56, BRK, loc=(CX + 0.08 * math.cos(a), CY + 0.08 * math.sin(a), CZ + 0.17), rot=(0.95 * math.sin(a), -0.95 * math.cos(a), 0), smooth=True, seg=10)
FIR = fire('fire', k=3.2, scale=2.2)
for i in range(30):
    t = (F * 1.0 + i * 1.27 * 1.2) % 38 / 38
    o = ball((1, 1, 1), FIR)
    o.visible_shadow = False
    a = R.uniform(0, 6.28)
    r_ = R.uniform(0, 0.13)
    bake(o, 'location', np.stack([CX + r_ * math.cos(a) * (1 - t * 0.8) + 0.03 * np.sin(F * 0.3 + i), CY + r_ * math.sin(a) * (1 - t * 0.8), CZ + 0.14 + 0.62 * t], 1))
    sz = (0.155 * (1 - t) ** 0.65 + 0.012) * (1 - np.exp(-t * 14))
    bake(o, 'scale', np.stack([sz, sz, sz * 1.7], 1))
    bake(o, 'color', np.stack([F * 0 + 1, F * 0 + 1, F * 0 + 1, 1 - t * 0.85], 1))
EMB = flat('ember', '#FF9A3C', 0.5, 0, 0, 26)
for i, o, t in ((i, ball((0.008, 0.008, 0.008), EMB), (F + i * 7.3) % 95 / 95) for i in range(34)):
    bake(o, 'location', np.stack([CX + 0.1 * math.cos(i) + 0.35 * t * np.sin(t * 7 + i), CY + 0.2 * t * np.cos(t * 6 + i), CZ + 0.3 + 2.6 * t], 1))
    bake(o, 'scale', np.repeat(np.sin(math.pi * t)[:, None], 3, 1) + 0.001)
    setattr(o, 'visible_shadow', False)
lamp((CX, CY - 0.05, CZ + 0.55), 62, '#FF8A36', 0.12, None, 0.22)
for dx, dy, rz in ((-0.95, 0.05, 0.12), (0.25, 0.95, 1.45)):
    cyl(0.13, 1.05, BRK, loc=(CX + dx, CY + dy, gz(CX + dx, CY + dy) + 0.12), rot=(math.pi / 2, 0, rz), smooth=True, seg=16)
MST = dust('mist', '#A9A6C6', 0.4)
for i in range(16):
    x0 = R.uniform(-9, 9)
    y0 = R.uniform(-9.5, -4.2)
    o = ball((1, 1, 1), MST, loc=(x0, y0, 0.12))
    o.scale = (R.uniform(1.8, 3.4), R.uniform(0.7, 1.2), R.uniform(0.35, 0.6))
    o.visible_shadow = False
    bake(o, 'location', np.stack([x0 + 0.006 * F * (1 if i % 2 else -1), F * 0 + y0, F * 0 + 0.13], 1))
    bake(o, 'color', np.stack([F * 0 + 1] * 3 + [0.018 + 0.006 * np.sin(F * 0.02 + i)], 1))
FFL = glow('firefly', '#E8FF8A', 22)
for i in range(46):
    x0 = R.uniform(-5.5, 5.5)
    y0 = R.uniform(-5.2, 1.5)
    z0 = R.uniform(0.35, 2.3)
    a = R.uniform(0, 6)
    b = R.uniform(0.012, 0.03)
    o = ball((0.014, 0.014, 0.014), FFL)
    o.visible_shadow = False
    bake(o, 'location', np.stack([x0 + 0.6 * np.sin(F * b + a), y0 + 0.4 * np.cos(F * b * 0.8 + a), z0 + 0.25 * np.sin(F * b * 1.7 + a)], 1))
    bake(o, 'color', np.stack([F * 0 + 1] * 3 + [np.clip(np.sin(F * 0.09 + a * 3), 0, 1) ** 2], 1))
DBR = flat('duckbody', '#8A6E52', 0.8)
DHD = flat('duckhead', '#1F5A3C', 0.35)
DBL = flat('bill', '#E8A030', 0.4)
DYL = flat('duckling', '#E8C860', 0.8)
WKE = flat('wake', '#3E5474', 0.2)
for k in range(5):
    big = 1.0 if k == 0 else 0.52
    D = null('duck')
    lag = 0 if k == 0 else 26 + k * 20
    tt_ = (F - lag) * 0.0042
    dx = -3.6 + tt_ * 2.1
    dy = -7.4 + 0.55 * np.sin(tt_ * 2.2)
    dz = 0.03 + 0.008 * np.sin(F * 0.09 + k)
    bake(D, 'location', np.stack([dx, dy, dz], 1))
    hd_ = np.arctan2(np.gradient(dy), np.gradient(dx))
    bake(D, 'rotation_euler', np.stack([0.05 * np.sin(F * 0.11 + k), 0.03 * np.sin(F * 0.07 + k), hd_], 1))
    D.scale = (big, big, big)
    body = loft([(-0.24, 0.02, 0.02, 0.12), (-0.17, 0.075, 0.06, 0.09), (-0.02, 0.115, 0.085, 0.06), (0.12, 0.09, 0.075, 0.07), (0.19, 0.03, 0.03, 0.09)], DBR if k == 0 else DYL, axis='x', pw=2, parent=D)
    nk = null('neck', D, (0.13, 0, 0.1))
    bob_ = np.stack([F * 0, 0.1 * np.sin(F * 0.13 + k * 2), 0.35 * np.sin(F * 0.031 + k)], 1)
    bake(nk, 'rotation_euler', bob_)
    tube([(0, 0, 0), (0.03, 0, 0.07), (0.04, 0, 0.14)], 0.034, DHD if k == 0 else DYL, parent=nk)
    ball((0.055, 0.046, 0.048), DHD if k == 0 else DYL, loc=(0.055, 0, 0.165), parent=nk)
    ball((0.045, 0.024, 0.012), DBL, loc=(0.115, 0, 0.155), parent=nk)
    for q in (-1, 1):
        ball((0.007, 0.006, 0.008), BLK, loc=(0.085, q * 0.038, 0.178), parent=nk)
    for q in (-1, 1):
        wing = ball((0.13, 0.03, 0.055), DBR if k == 0 else DYL, loc=(-0.03, q * 0.095, 0.09), parent=D)
        wing.rotation_euler = (q * 0.25, -0.12, q * 0.06)
        tube([(0.15, q * 0.05, -0.01), (-0.25, q * 0.24, -0.01), (-0.75, q * 0.44, -0.012)], 0.003, WKE, parent=D)
PAD = flat('lilypad', '#3E6B3A', 0.4, 0, 0.3)
LILY = flat('lily', '#F6DDE8', 0.6)
YOLK = flat('yolk', '#F2C230', 0.6)
for i in range(30):
    x = R.uniform(-7.5, -1.6) if i % 3 else R.uniform(3.2, 7.5)
    y = R.uniform(-6.4, -4.6)
    r = R.uniform(0.09, 0.21)
    notch = R.random() * 6
    pts = [(0, 0)] + [(r * math.cos(notch + t), r * math.sin(notch + t)) for t in np.linspace(0.22, 6.06, 20)]
    pad_ = slab(pts, 0.008, PAD, loc=(x, y, 0.035))
    ph = R.random() * 6
    bake(pad_, 'rotation_euler', np.stack([0.025 * np.sin(F * 0.05 + ph), 0.025 * np.sin(F * 0.043 + ph), F * 0], 1))
    if i % 6 == 0:
        for ring_, n_, tilt_ in ((0.055, 8, 0.55), (0.035, 6, 1.05)):
            for j in range(n_):
                an_ = j * 2 * math.pi / n_ + ring_ * 20
                ball((0.045, 0.016, 0.007), LILY, loc=(x + ring_ * math.cos(an_), y + ring_ * math.sin(an_), 0.06 + 0.03 * tilt_), rot=(0, -tilt_, an_))
        ball((0.018, 0.018, 0.014), YOLK, loc=(x, y, 0.075))
CATM = flat('cat', '#C9803E', 0.9)
CATW = flat('catwhite', '#F0E4D2', 0.9)
CP = (0.42, -5.55, 0.33)
nap = null('nap', None, CP)
breathe = 1 + 0.035 * np.sin(F * 0.075)
bake(nap, 'scale', np.stack([F * 0 + 1.6, F * 0 + 1.6, 1.6 * breathe], 1))
ball((0.17, 0.125, 0.085), CATM, loc=(0, 0, 0.075), parent=nap)
ball((0.07, 0.062, 0.055), CATM, loc=(-0.15, -0.045, 0.075), parent=nap)
ball((0.03, 0.026, 0.02), CATW, loc=(-0.195, -0.075, 0.06), parent=nap)
for q in (-1, 1):
    ear_ = cyl(0.022, 0.045, CATM, r2=0.002, loc=(-0.155 + q * 0.0, -0.045 + q * 0.035, 0.135), parent=nap, seg=10)
    ear_.rotation_euler = (q * -0.25, 0, 0)
tail_ = [(0.16 * math.cos(t), -0.02 + 0.14 * math.sin(t), 0.035) for t in np.linspace(0.2, -2.4, 14)]
tube(tail_, 0.02, CATM, parent=nap)
ball((0.024, 0.024, 0.022), CATW, loc=tail_[-1], parent=nap)
BOOT = flat('boot', '#4A3A20', 0.5, 0, 0.3)
for q in (0, 1):
    bx_ = 0.6 + q * 0.13
    cyl(0.045, 0.2, BOOT, loc=(bx_, -HD - 0.2, FLOOR + 0.1), smooth=True, seg=16)
    toe = ball((0.045, 0.085, 0.04), BOOT, loc=(bx_, -HD - 0.255, FLOOR + 0.035))
    toe.rotation_euler = (0, 0, 0.12 * (q * 2 - 1))
    cyl(0.049, 0.02, IRN, loc=(bx_, -HD - 0.2, FLOOR + 0.195), smooth=True, seg=16)
MUG = flat('mug', '#D8E4E8', 0.25, 0, 0.6)
mug = null('mug', None, (1.66, -HD - 0.46, FLOOR + 0.445))
cyl(0.03, 0.07, MUG, loc=(0, 0, 0.035), parent=mug, smooth=True, seg=20)
cyl(0.026, 0.004, flat('cocoa', '#3A1E10', 0.4), loc=(0, 0, 0.069), parent=mug, seg=20)
tube([(0.028 + 0.018 * math.sin(t), 0, 0.035 + 0.02 * math.cos(t)) for t in np.linspace(0, math.pi, 9)], 0.005, MUG, parent=mug)
STM = dust('steam', '#E8E4F0', 0.5)
for i in range(6):
    t = (F + i * 11) % 66 / 66
    st_ = ball((1, 1, 1), STM)
    st_.visible_shadow = False
    bake(st_, 'location', np.stack([1.66 + 0.02 * np.sin(t * 8 + i), F * 0 - HD - 0.46, FLOOR + 0.52 + 0.22 * t], 1))
    sz = 0.014 + 0.03 * t
    bake(st_, 'scale', np.stack([sz, sz, sz * 1.5], 1))
    bake(st_, 'color', np.stack([F * 0 + 1, F * 0 + 1, F * 0 + 1, 0.3 * np.sin(math.pi * t)], 1))
tube([(-1.95, -HD - 0.18, FLOOR), (-1.86, -HD - 0.06, FLOOR + 1.25)], 0.014, PLK)
STRAW = flat('straw', '#C9A24E', 0.9)
for i in range(34):
    a_ = R.gauss(0, 0.055)
    tube([(-1.945 + a_ * 0.3, -HD - 0.175, FLOOR + 0.24), (-1.955 + a_, -HD - 0.19 + R.gauss(0, 0.02), FLOOR + 0.01)], 0.004, STRAW, seg=5)
rod = [(DX + 0.52, -5.6, 0.33), (DX + 0.62, -6.2, 0.95), (DX + 0.8, -7.1, 1.62), (DX + 0.98, -7.8, 1.95)]
tube(rod, 0.009, PLK)
tube([rod[-1], (DX + 1.05, -8.0, 1.0), (DX + 1.08, -8.05, 0.05)], 0.0018, MUG, seg=5)
FLT = null('float', None, (DX + 1.08, -8.05, 0.04))
bake(FLT, 'location', np.stack([F * 0 + DX + 1.08, F * 0 - 8.05, 0.04 + 0.012 * np.sin(F * 0.08)], 1))
ball((0.03, 0.03, 0.03), flat('floatred', '#E03A2E', 0.3, 0, 0.6), loc=(0, 0, 0.01), parent=FLT)
ball((0.031, 0.031, 0.016), MUG, loc=(0, 0, -0.008), parent=FLT)
bk_ = cyl(0.1, 0.17, IRN, r2=0.125, loc=(DX - 0.35, -5.9, 0.41), smooth=True, seg=22)
tube([(DX - 0.35 + 0.12 * math.cos(t), -5.9, 0.49 + 0.12 * math.sin(t)) for t in np.linspace(0, math.pi, 13)], 0.005, IRN)
SG = null('sign', None, (-1.35, -3.35, gz(-1.35, -3.35)))
SG.rotation_euler = (0, 0, -0.16)
cyl(0.035, 1.05, BRK, loc=(0, 0, 0.5), parent=SG, smooth=True, seg=12)
box((0.78, 0.035, 0.24), PLK, loc=(0, -0.045, 0.86), parent=SG, bevel=0.012)
text('LAKE CABIN', 0.115, flat('signpaint', '#F1E6CC', 0.8), extrude=0.004, loc=(0, -0.066, 0.82), rot=Q90, parent=SG)
CH_ = null('chime', None, (0.72, -HD - 1.05, TOP - 0.1))
bake(CH_, 'rotation_euler', np.stack([0.07 * np.sin(F * 0.055), 0.06 * np.sin(F * 0.068 + 2), 0.4 * np.sin(F * 0.021)], 1))
cyl(0.055, 0.012, PLK, loc=(0, 0, -0.1), parent=CH_, seg=18)
tube([(0, 0, 0), (0, 0, -0.1)], 0.003, IRN, parent=CH_, seg=5)
for i in range(6):
    an_ = i * math.pi / 3
    ln_ = 0.16 + 0.022 * i
    cyl(0.007, ln_, BRASS, loc=(0.042 * math.cos(an_), 0.042 * math.sin(an_), -0.13 - ln_ / 2), parent=CH_, smooth=True, seg=10)
for i, (x, y) in enumerate(((0.1, -3.42), (-0.05, -3.18), (0.14, -2.96))):
    put(ROCKS[i], (x, y, gz(x, y) + 0.01), (0.21, 0.13, 0.035), (0, 0, i * 1.1))
MSH = flat('mushcap', '#B8402E', 0.4, 0, 0.4)
MST2 = flat('mushstem', '#EFE3CC', 0.8)
for i in range(18):
    q = R.choice((-1, 1))
    x = q * R.uniform(2.9, 5.0)
    y = R.uniform(-2.6, 0.6)
    z = gz(x, y)
    s_ = R.uniform(0.03, 0.065)
    cyl(s_ * 0.35, s_ * 1.8, MST2, loc=(x, y, z + s_ * 0.8), smooth=True, seg=12)
    ball((s_, s_, s_ * 0.62), MSH, loc=(x, y, z + s_ * 1.75))
DL = null('docklamp', None, (DX - 0.62, -6.7, 0.8))
cyl(0.07, 0.02, IRN, loc=(0, 0, 0.01), parent=DL, seg=20)
cyl(0.07, 0.022, IRN, loc=(0, 0, 0.25), parent=DL, seg=20)
cyl(0.035, 0.05, IRN, r2=0.01, loc=(0, 0, 0.285), parent=DL, seg=20)
for i in range(4):
    a_ = i * math.pi / 2
    cyl(0.006, 0.23, IRN, loc=(0.06 * math.cos(a_), 0.06 * math.sin(a_), 0.13), parent=DL, seg=8)
dfl = ball((0.022, 0.022, 0.045), bpy.data.materials['wickfire'], loc=(0, 0, 0.1), parent=DL)
dfl.visible_shadow = False
tube([(0.055 * math.cos(t), 0, 0.27 + 0.07 * math.sin(t)) for t in np.linspace(0, math.pi, 11)], 0.004, IRN, parent=DL)
lamp((0, 0, 0.12), 7, '#FFB25A', 0.04, DL, 0.12)
BERRY = flat('berry', '#D8232E', 0.25, 0, 0.6)
wx = 0
wz = FLOOR + 1.25
for i in range(120):
    a_ = i * 2 * math.pi / 120
    j_ = R.gauss(0, 0.018)
    sprig = put(TUFT[i % 4], (wx + (0.155 + j_) * math.cos(a_), -HD - 0.075, wz + (0.155 + j_) * math.sin(a_)), (0.07, 0.07, 0.075))
    sprig.rotation_euler = (R.uniform(0.7, 1.5), a_ + R.uniform(-0.6, 0.6), R.uniform(-0.5, 0.5))
for i in range(9):
    a_ = i * 0.698 + 0.2
    ball((0.013, 0.013, 0.013), BERRY, loc=(wx + 0.155 * math.cos(a_), -HD - 0.115, wz + 0.155 * math.sin(a_)))
MOTH = flat('moth', '#E8DCC0', 0.8)
for k in range(3):
    a_ = k * 2.1
    rad_ = 0.16 + 0.05 * k
    mo = ball((0.011, 0.004, 0.009), MOTH)
    mo.visible_shadow = False
    bake(mo, 'location', np.stack([-0.72 + rad_ * np.cos(F * 0.19 + a_), -HD - 1.02 + rad_ * np.sin(F * 0.23 + a_), TOP - 0.36 + 0.07 * np.sin(F * 0.31 + a_)], 1))
SHT = glow('meteor', '#FFFFFF', 9)
T0 = 300
DUR = 26
for i in range(18):
    u = np.clip((F - T0 - i * 0.55) / DUR, 0, 1)
    mt = ball((0.16 * (1 - i / 20),) * 3, SHT)
    mt.visible_shadow = False
    bake(mt, 'location', np.stack([-30 + 44 * u, F * 0 + 112, 60 - 13 * u], 1))
    bake(mt, 'color', np.stack([F * 0 + 1, F * 0 + 1, F * 0 + 1, np.sin(math.pi * u) * (1 - i / 18)], 1))
BATM = flat('bat', '#14121C', 0.9)
for k in range(5):
    bt_ = null('bat')
    a = R.uniform(0, 6)
    b = R.uniform(0.016, 0.026)
    r_ = R.uniform(1.6, 3.4)
    px_ = 0.5 + r_ * np.cos(F * b + a)
    py_ = 4 + 1.6 * np.sin(F * b + a)
    pz_ = 6.4 + 0.55 * k * 0.6 + 0.4 * np.sin(F * b * 2.3 + a)
    bake(bt_, 'location', np.stack([px_, py_, pz_], 1))
    bake(bt_, 'rotation_euler', np.stack([F * 0, F * 0, F * b + a + math.pi / 2], 1))
    ball((0.05, 0.022, 0.022), BATM, parent=bt_)
    for q in (-1, 1):
        wg = null('wing', bt_, (0, q * 0.015, 0))
        slab([(-0.05, 0), (0.05, 0), (0.07, q * 0.13), (0.0, q * 0.26), (-0.03, q * 0.17), (-0.06, q * 0.13)] if q > 0 else [(-0.06, q * 0.13), (-0.03, q * 0.17), (0.0, q * 0.26), (0.07, q * 0.13), (0.05, 0), (-0.05, 0)], 0.004, BATM, parent=wg)
        bake(wg, 'rotation_euler', np.stack([q * 0.75 * np.sin(F * 0.95 + k), F * 0, F * 0], 1))
sun = link(bpy.data.objects.new('moonlight', bpy.data.lights.new('moonlight', 'SUN')))
sun.data.energy = 1.15
sun.data.color = lin('#A9BEFF')[:3]
sun.data.angle = 0.03
sun.rotation_euler = (-0.55, 0.62, 0.2)
dk = link(bpy.data.objects.new('afterglow', bpy.data.lights.new('afterglow', 'SUN')))
dk.data.energy = 0.8
dk.data.color = lin('#FF9E78')[:3]
dk.data.angle = 0.4
dk.rotation_euler = (1.15, 0, 0.75)
area((-7, -9, 6), (0, 0, 1.5), 6, 260, '#8FA6E8')
