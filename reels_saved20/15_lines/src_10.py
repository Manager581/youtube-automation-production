import bpy
add = bpy.ops.mesh
add.primitive_plane_add(size=300)
add.primitive_cube_add(size=1, location=(0, 0, 1.2), scale=(4.2, 3.2, 2.4))
add.primitive_cone_add(vertices=4, radius1=3.4, depth=1.7, location=(0, 0, 3.25), rotation=(0, 0, 0.785))
add.primitive_cone_add(radius1=1.3, depth=5, location=(-3.7, 1.5, 2.5))
add.primitive_cone_add(radius1=1.2, depth=4, location=(3.8, 1, 2))
add.primitive_cone_add(vertices=5, radius1=30, depth=24, location=(-8, 60, 9))
bpy.ops.object.light_add(type='SUN', rotation=(0.9, 0.2, 0.6))
bpy.context.object.data.energy = 4
