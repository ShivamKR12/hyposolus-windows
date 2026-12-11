import subprocess
import textwrap
from pathlib import Path


def run_blender_script(blender_script:str, outpath=None, variable_to_return='result', temp=True):
    if outpath is None:
        outpath = (Path('.') / '~blender_bridge_result.temp').resolve()

    blender_script += textwrap.dedent(f'''
        with Path('{str(outpath)}').open('w') as f:
            f.write({variable_to_return})
        ''')

    # save string to a temp file to avoid subprocess input limit
    temp_input_file = (Path('.') / '~blender_bridge_input.temp').resolve()
    with temp_input_file.open('w') as f:
        f.write(blender_script)

    process = subprocess.run([
            "blender",
            "--background",
            "--python",
            temp_input_file
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    # since blender supresses stdout, make the blender script write the result to a temp file and read it after.
    if not outpath.exists():
        raise Exception(f'Blender process failed: {process}')

    # print('ran blender script:\n', blender_script)
    print('ran blender script:\n', process)

    output = None
    with outpath.open('r') as f:
        output = f.read()

    temp_input_file.unlink()
    if temp:
        outpath.unlink()

    if not output:
        raise Exception(f'blender_bridge error:\n{process}')

    print('blender_bridge: ran blender script', outpath)
    # print('-----------', output)
    return output



if __name__ == '__main__':
    from ursina import *
    app = Ursina()

    org_m = load_model('cube', use_deepcopy=True)
    vertices = [tuple(v) for v in org_m.vertices]
    triangles = org_m.triangles
    if not triangles:
        triangles = tuple(chunk_list(org_m.indices, 3))

    # The Blender script as a string
    example_blender_script = textwrap.dedent(f"""
        import bpy
        from pathlib import Path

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


        # merge overlapping
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.remove_doubles(threshold=.0001)
        bpy.ops.object.mode_set(mode='OBJECT')

        # subdivide
        modifier = obj.modifiers.new(name="Subdivide", type="SUBSURF")
        modifier.levels = 2
        modifier.render_levels = 2
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier="Subdivide")

        # decimate
        modifier = obj.modifiers.new(name="Decimate", type="DECIMATE")
        modifier.ratio = .5
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier="Decimate")

        # triangulate
        tri_mod = obj.modifiers.new(name="Triangulate", type='TRIANGULATE')
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=tri_mod.name)

        # normals
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.normals_make_consistent(inside=True)
        bpy.ops.object.editmode_toggle()

        # Access the updated mesh data
        mesh = obj.data

        verts = [(vertex.co[0], vertex.co[2], vertex.co[1]) for vertex in mesh.vertices]
        triangles = [(face.vertices[0],face.vertices[2],face.vertices[1]) for face in mesh.polygons]
        normals = [(vertex.normal[0],-vertex.normal[2],vertex.normal[1]) for vertex in mesh.vertices]

        uvs = []
        uv_layer = mesh.uv_layers.active  # Get the active UV layer


        # Collect vertex colors (assumes vertex color layers exist)
        result_colors = []  # No vertex color exists
        if mesh.vertex_colors.active:
            color_layer = mesh.vertex_colors.active.data
            colors = [tuple(color_layer[loop.index].color) for loop in mesh.loops]

        result = f'''Mesh(
            vertices={{verts}},
            triangles={{triangles}},
            normals={{normals}},
            uvs={{uvs}},
            colors={{result_colors}}
        )'''
        """)

    output = run_blender_script(example_blender_script)
    m = eval(output)
    m.vertices = [Vec3(*v) for v in m.vertices]
    from ursina.shaders import normals_shader
    Entity(model=m, shader=normals_shader)
    EditorCamera()

    app.run()