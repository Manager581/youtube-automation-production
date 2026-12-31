import bpy
import math
import random
random.seed(4)
add = bpy.ops.mesh
def paint(name, color, glow=0, rough=0.7):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'))
    node.inputs['Base Color'].default_value = (*color, 1)
    node.inputs['Roughness'].default_value = rough
    node.inputs['Emission Color'].default_value = (*color, 1)
    node.inputs['Emission Strength'].default_value = glow
    return mat
def use(mat):
    obj = bpy.context.object
    obj.data.materials.append(mat)
    return obj
def box(mat, size, loc, rot=(0, 0, 0)):
    add.primitive_cube_add(size=1, location=loc, scale=size, rotation=rot)
    return use(mat)
def cone(mat, r, h, loc, sides=12):
    add.primitive_cone_add(vertices=sides, radius1=r, depth=h, location=loc)
    return use(mat)
def ball(mat, r, loc):
    add.primitive_uv_sphere_add(radius=r, location=loc, segments=16, ring_count=8)
    return use(mat)
wood = paint('wood', (0.24, 0.1, 0.045))
dark = paint('dark', (0.07, 0.035, 0.02))
roof = paint('roof', (0.1, 0.045, 0.04))
leaf = paint('leaf', (0.015, 0.075, 0.04))
dirt = paint('dirt', (0.05, 0.06, 0.03))
rock = paint('rock', (0.11, 0.13, 0.22))
snow = paint('snow', (0.55, 0.62, 0.8))
lake = paint('lake', (0.012, 0.035, 0.08), rough=0.08)
warm = paint('warm', (1, 0.5, 0.15), glow=5)
star = paint('star', (0.9, 0.95, 1), glow=3)
puff = paint('puff', (0.35, 0.36, 0.45))
world = bpy.data.worlds.new('dusk')
bpy.context.scene.world = world
world.use_nodes = True
sky = next((n for n in world.node_tree.nodes if n.type == 'BACKGROUND'))
sky.inputs[0].default_value = (0.05, 0.07, 0.19, 1)
sky.inputs[1].default_value = 0.8
box(lake, (300, 300, 0.1), (0, 0, -0.15))
box(dirt, (60, 40, 1), (0, 16, -0.45))
box(wood, (4.2, 3.2, 2.4), (0, 0, 1.2))
for side in (-1, 1):
    tilt = side * 0.68
    box(roof, (3.1, 4.0, 0.16), (side * 1.18, 0, 3.05), (0, tilt, 0))
    box(warm, (0.8, 0.05, 0.8), (side * 1.25, -1.62, 1.35))
    box(dark, (0.06, 0.08, 0.8), (side * 1.25, -1.64, 1.35))
    box(dark, (0.8, 0.08, 0.06), (side * 1.25, -1.64, 1.35))
gable = cone(wood, 2.9, 1.7, (0, 0, 3.1), 4)
gable.rotation_euler = (0, 0, math.pi / 4)
gable.scale = (0.95, 0.75, 1)
box(dark, (0.85, 0.06, 1.7), (0, -1.62, 0.9))
box(rock, (0.6, 0.6, 2.0), (1.2, 0.7, 3.6))
for i in range(6):
    ball(puff, 0.18 + i * 0.07, (1.2 + i * 0.22, 0.7, 4.9 + i * 0.55))
for i in range(9):
    box(wood, (1.1, 0.4, 0.08), (0.2, -3.6 - i * 0.46, 0.12))
def pine(x, y, s):
    cone(dark, 0.16 * s, 1.2 * s, (x, y, 0.6 * s))
    for k in range(4):
        cone(leaf, (1.25 - 0.26 * k) * s, 1.7 * s, (x, y, (1.6 + k * 0.95) * s))
for x, y, s in ((-3.8, 1.5, 1.0), (3.9, 1.0, 0.85), (-5.6, 3.5, 1.3), (5.8, 3.2, 1.2)):
    pine(x, y, s)
for i in range(22):
    pine(random.uniform(-15, 15), random.uniform(7, 20), random.uniform(1, 1.7))
for x, y, r, h in ((-14, 75, 30, 27), (16, 85, 34, 33), (48, 90, 34, 26), (-46, 90, 36, 24)):
    cone(rock, r, h, (x, y, h / 2 - 1), 7)
    cone(snow, r * 0.31, h * 0.31, (x, y, h * 0.85 - 0.9), 7)
ball(star, 2.4, (15, 100, 47))
for i in range(130):
    ball(star, random.uniform(0.05, 0.16), (random.uniform(-60, 60), 98, random.uniform(20, 75)))
for i in range(14):
    stone = ball(rock, random.uniform(0.15, 0.4), (random.uniform(-6, 6), random.uniform(-4.4, -3.6), 0.05))
    stone.scale = (1.3, 1, 0.6)
fire = cone(warm, 0.22, 0.7, (-2.6, -3.0, 0.4), 8)
bpy.ops.object.light_add(type='POINT', location=(-2.6, -3.2, 0.9))
bpy.context.object.data.energy = 90
bpy.context.object.data.color = (1, 0.5, 0.2)
bpy.ops.object.light_add(type='POINT', location=(0, -2.6, 1.6))
bpy.context.object.data.energy = 70
bpy.context.object.data.color = (1, 0.55, 0.25)
bpy.ops.object.light_add(type='SUN', rotation=(-0.5, 0.75, 0.2))
bpy.context.object.data.energy = 1.2
bpy.context.object.data.color = (0.55, 0.68, 1)
for x in (-0.4, 0.8):
    for y in (-4.0, -5.5, -7.0):
        box(dark, (0.14, 0.14, 1.2), (x, y, 0))
hull = ball(dark, 0.6, (1.9, -6.2, 0.12))
hull.scale = (0.75, 2.0, 0.45)
for i in range(7):
    log = box(wood, (0.6, 0.16, 0.16), (2.7, -1.0 + i * 0.19, 0.25))
    box(wood, (0.6, 0.16, 0.16), (2.7, -0.9 + i * 0.17, 0.42))
for x in (-2.0, 2.0):
    box(dark, (0.12, 0.12, 2.3), (x, -2.6, 1.2))
box(roof, (4.6, 1.3, 0.08), (0, -2.2, 2.42), (0.16, 0, 0))
