import textwrap
from hyposolus.voroterra.blender_bridge import run_blender_script
from ursina import Mesh, Vec3, chunk_list


class BlenderModifiers:
    def decimate(ratio=.5):
        return textwrap.dedent(f'''
            modifier = obj.modifiers.new(name="Decimate", type="DECIMATE")
            modifier.ratio = {ratio}
            # Apply the modifier
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier="Decimate")
        ''')

    def subdivide(levels=2, render_levels=2):
        return textwrap.dedent(f'''
            modifier = obj.modifiers.new(name="Subdivide", type="SUBSURF")
            modifier.levels = {levels}
            modifier.render_levels = {render_levels}
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier="Subdivide")
        ''')

    def bevel(width=0.1, segments=2, bevel_type='EDGES'):
        bevel_type = bevel_type.upper()
        if bevel_type not in ['EDGES', 'VERTICES']:
            raise ValueError("bevel_type must be either 'EDGES' or 'VERTICES'")

        return textwrap.dedent(f'''
            modifier = obj.modifiers.new(name="Bevel", type="BEVEL")
            modifier.width = {width}
            modifier.segments = {segments}
            modifier.limit_method = 'NONE'  # No limit unless user specifies
            modifier.affect = '{bevel_type}'  # Choose between EDGES or VERTICES beveling
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier="Bevel")
        ''')

    def remesh(mode='SHARP', octree_depth=4, scale=0.9, remove_disconnected=False, threshold=1.0, smooth_shading=False, sharpness=1.0, voxel_size=0.1, adaptivity=0.0):
        mode = mode.upper()
        if mode not in ['BLOCKS', 'SMOOTH', 'SHARP', 'VOXEL']:
            raise ValueError("mode must be one of 'BLOCKS', 'SMOOTH', 'SHARP', or 'VOXEL'")

        base = textwrap.dedent(f'''
            modifier = obj.modifiers.new(name="Remesh", type="REMESH")
            modifier.mode = '{mode}'
            modifier.use_remove_disconnected = {str(remove_disconnected)}
            modifier.use_smooth_shade = {str(smooth_shading)}
        ''')

        if mode in ['BLOCKS', 'SMOOTH', 'SHARP']:
            base += textwrap.dedent(f'''
                modifier.octree_depth = {octree_depth}
                modifier.scale = {scale}
            ''')
            if mode == 'SHARP':
                base += textwrap.dedent(f'''
                    modifier.sharpness = {sharpness}
                ''')
        elif mode == 'VOXEL':
            base += textwrap.dedent(f'''
                modifier.voxel_size = {voxel_size}
                modifier.adaptivity = {adaptivity}
            ''')

        base += textwrap.dedent(f'''
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier="Remesh")
        ''')

        return textwrap.dedent(base)


    def merge_overlapping_vertices(threshold=.001):
        return textwrap.dedent(f'''
            # obj = bpy.context.active_object
            # if obj and obj.type == 'MESH':
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.remove_doubles(threshold={threshold})
            bpy.ops.object.mode_set(mode='OBJECT')
        ''')

    def calculate_normals():
        return textwrap.dedent(f'''
            bpy.ops.object.select_all(action='DESELECT')
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.normals_make_consistent(inside=True)
            bpy.ops.object.editmode_toggle()
        ''')

    def edge_split(angle=30.0, use_sharp_edges=True):
        return textwrap.dedent(f'''
            modifier = obj.modifiers.new(name="EdgeSplit", type="EDGE_SPLIT")
            modifier.split_angle = {angle} * (3.14159 / 180)  # Convert degrees to radians
            modifier.use_edge_angle = True  # Enable angle-based splitting
            modifier.use_edge_sharp = {use_sharp_edges}  # Enable sharp edges if specified
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier="EdgeSplit")
        ''')

    def triangulate():
        return textwrap.dedent(f'''
            tri_mod = obj.modifiers.new(name="Triangulate", type='TRIANGULATE')
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier=tri_mod.name)
        ''')


def apply_blender_modifiers(mesh, modifiers, sharp_normals=False, triangulate=True, regenerate=True):
    vertices = [(v[0], v[2], v[1]) for v in mesh.vertices]
    if mesh.triangles:
        triangles = mesh.triangles
    elif mesh.indices:
        triangles = tuple(chunk_list(mesh.indices, 3))
    else:
        triangles = tuple(chunk_list(range(len(vertices)), 3))
        # raise Exception('mesh needs either triangles or indices.')

    blender_script = textwrap.dedent(f"""
        import bpy
        from pathlib import Path
        import bmesh

        in_vertices = {vertices}
        in_triangles = {triangles}
        result = ''

        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete()
        bpy.ops.outliner.orphans_purge()

        # Create a new mesh and object
        mesh = bpy.data.meshes.new("mesh")
        obj = bpy.data.objects.new("MyObject", mesh)
        col = bpy.data.collections["Collection"]
        col.objects.link(obj)
        bpy.context.view_layer.objects.active = obj
        mesh.from_pydata(in_vertices, [], in_triangles)
        """)

    for mod in modifiers:
        blender_script += mod

    decimals = 4
    if not sharp_normals:
        blender_script += textwrap.dedent(f"""
            # Access the updated mesh data
            mesh = obj.data

            verts = [(vertex.co[0], vertex.co[2], vertex.co[1]) for vertex in mesh.vertices]
            triangles = [(face.vertices[0],face.vertices[2],face.vertices[1]) for face in mesh.polygons]
            normals = [(vertex.normal[0],-vertex.normal[2],vertex.normal[1]) for vertex in mesh.vertices]

            uvs = []
            # uv_layer = mesh.uv_layers.active  # Get the active UV layer

            # Collect vertex colors (assumes vertex color layers exist)
            result_colors = []  # No vertex color exists
            # if mesh.vertex_colors.active:
            #     color_layer = mesh.vertex_colors.active.data
            #     colors = [tuple(color_layer[loop.index].color) for loop in mesh.loops]
            # else:

            result = f'''Mesh(
                vertices={{verts}},
                triangles={{triangles}},
                normals={{normals}},
                uvs={{uvs}},
                colors={{result_colors}}
            )'''
            """)
    else:
        blender_script += textwrap.dedent(f"""
            # Access the updated mesh data
            mesh = obj.data

            indices = []
            for poly in mesh.polygons:
                indices.extend(reversed(poly.vertices))

            verts = []
            for idx in indices:
                v = mesh.vertices[idx]
                verts.append((round(v.co[0],{decimals}),round(v.co[2],{decimals}),round(v.co[1],{decimals})))

            triangles = []

            normals = []
            for idx in indices:
                v = mesh.vertices[idx]
                normals.append((v.normal[0], -v.normal[2], v.normal[1]))

            # average the vertex normals to get face normals
            sharp_normals = []
            for i in range(0, len(normals), 3):
                averaged_normal = (
                    round(sum((normals[i][0], normals[i+1][0], normals[i+2][0])) / 3, {decimals}),
                    round(sum((normals[i][1], normals[i+1][1], normals[i+2][1])) / 3, {decimals}),
                    round(sum((normals[i][2], normals[i+1][2], normals[i+2][2])) / 3, {decimals}),
                    )
                for _ in range(3):
                    sharp_normals.append(averaged_normal)

            normals = sharp_normals

            uvs = []
            # uv_layer = mesh.uv_layers.active  # Get the active UV layer

            # Collect vertex colors (assumes vertex color layers exist)
            result_colors = []  # No vertex color exists
            # if mesh.vertex_colors.active:
            #     color_layer = mesh.vertex_colors.active.data
            #     colors = [tuple(color_layer[loop.index].color) for loop in mesh.loops]
            # else:

            result = f'''Mesh(
                vertices={{verts}},
                triangles={{triangles}},
                normals={{normals}},
                uvs={{uvs}},
                colors={{result_colors}}
            )'''
            """)

    # print('--------------------------', blender_script)

    output = run_blender_script(blender_script, temp=True)
    processed_mesh = eval(output)
    processed_mesh.vertices = [Vec3(*v) for v in processed_mesh.vertices]
    return processed_mesh


if __name__ == '__main__':
    from ursina import *
    from ursina.shaders import normals_shader, triplanar_shader
    app = Ursina()

    cube_model = load_model('cube', use_deepcopy=True)

    Entity(model=cube_model, shader=normals_shader)
    modified_model = Mesh(vertices=cube_model.vertices, triangles=cube_model.triangles)

    # modified_model.vertices = [tuple(v) for v in modified_model.vertices]

    modified_model = apply_blender_modifiers(modified_model, [
            BlenderModifiers.merge_overlapping_vertices(),
            BlenderModifiers.subdivide(1),
            BlenderModifiers.triangulate(),
            # BlenderModifiers.decimate(.1),
            BlenderModifiers.calculate_normals(),
            ],
        )
    from voroterra_shader import voroterra_shader
    Entity(model=modified_model, y=2, shader=voroterra_shader)

    EditorCamera()

    app.run()