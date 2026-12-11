from ursina import *
import tripy
from pyOpenSubdiv.pysubdivision import pysubdivide
from itertools import chain


app = Ursina()
window.color = color.black
mesh = load_blender_scene('square_voronoi', models_only=True, reload=True, normals=False, uvs=False, triangulate=False)['voroterra']

original_vertices = deepcopy(mesh.vertices)
polys = mesh.triangles
# print(polys)
_poly_verts = [[Vec3(mesh.vertices[idx]) for idx in poly] for poly in mesh.triangles]
centers = [sum(verts)/len(verts) for verts in _poly_verts]
# print(centers)
# Entity(model=Mesh(vertices=centers, mode='point', thickness=.02), color=color.magenta, y=.1)

class Poly:
    def __init__(self, shape=None, center=Vec3.zero, vertices=None, triangles=None):
        self.shape = shape if shape else []
        self.center = center
        self.triangles = triangles if triangles else []
        self.vertices = vertices if vertices else []

poly_grid = LoopingList([LoopingList([None for y in range(8)]) for x in range(8)])
for poly, pos in zip(polys, centers):
    x, y = [int(e) for e in (pos+Vec3(0,0,0)).xz]
    print(x,y)
    poly_grid[x][y] = Poly(
        shape=LoopingList(poly),
        center=Vec3(*pos),
        vertices=LoopingList([Vec3(*original_vertices[idx]) for idx in poly])
        )
    # Text(parent=scene, position=pos, always_on_top=True, scale=5, text=f'{[x,y]}', billboard=True, origin=(0,-.5), color=color.black)


Entity(model=Grid(8,8), scale=8, y=.01, alpha=.2, rotation_x=90)
# for i, v in enumerate(mesh.vertices):
#     Text(parent=scene, position=v, always_on_top=True, scale=2, text=f'{i}', billboard=True, origin=(0,-.5), color=color.black)

verts = []
for x in range(8):
    for y in range(8):
        poly = poly_grid[x][y]
        tris = []
        for i in range(len(poly.vertices)):
            tri = (poly.center, poly.vertices[i], poly.vertices[i+1])
            verts.extend(tri)
            tris.append(tri)

        poly.triangles = tris

# print('-----------------------------', verts)
# print('-----------------------------', len(tris))




mesh.vertices = []
mesh.triangles = []
# print(flatten_list(poly_grid))
for poly in flatten_list(poly_grid):
    verts = []
    for tri_verts in poly.triangles:
        print('-', tri_verts)
        verts.extend(tri_verts)
#
#     mesh.vertices.extend(verts)

    # Entity(model=Mesh(vertices=verts), color=lerp(color.random_color().tint(.2), color.magenta.tint(-.3), .5), y=.01)

mesh.vertices = []
mesh.generate()

voxels = [[[0 for z in range(8)]for y in range(8)] for x in range(8)]
for x in range(8):
    for z in range(8):
        voxels[x][0][z] = 1

voxels[3][1][1] = 1
voxels[4][1][3] = 1
voxels[4][1][2] = 1
voxels[4][2][3] = 1
voxels[4][3][3] = 1
voxels[3][3][3] = 1
voxels[2][3][3] = 1
voxels[2][2][3] = 1
voxels[2][1][3] = 1
voxels[6][2][5] = 1
voxels[5][2][5] = 1
voxels[5][2][6] = 1
voxels[6][2][6] = 1

# x, y = 3, 1
def get_voxel(voxels, x, y, z, default=0):
    try:
        return voxels[x][y][z]
    except:
        return default


def render():
    mesh.vertices = []

    for x in range(8):
        for y in range(8):
            for z in range(8):
                if not voxels[x][y][z]:
                    continue

                if not get_voxel(voxels, x, y+1, z):
                    # add top
                    verts = []
                    for tri in poly_grid[x][z].triangles:
                        verts.extend([v+Vec3(0,y+1,0) for v in tri])

                    mesh.vertices.extend(verts)

                if not get_voxel(voxels, x, y-1, z):
                    # add bottom
                    verts = []
                    for tri in poly_grid[x][z].triangles:
                        verts.extend([v+Vec3(0,y,0) for v in tri][::-1])

                    mesh.vertices.extend(verts)

                # continue
                # add sides
                for offset in [(0,1), (1,1), (1,0), (1,-1), (0,-1), (-1,-1), (-1,0), (-1,1)]:

                    neighbor = get_voxel(voxels, x+offset[0], y, z+offset[1])
                    if neighbor:
                        continue

                    verts_in_common_with_neighbor = [e for e in poly_grid[x][z].vertices if e in poly_grid[x+offset[0]][z+offset[1]].vertices]
                    if len(verts_in_common_with_neighbor) <= 1:
                        continue

                    if offset == (0,1):
                        verts_in_common_with_neighbor.sort(key=lambda v: v.x)
                    elif offset == (0,-1):
                        verts_in_common_with_neighbor.sort(key=lambda v: -v.x)
                    elif offset == (-1,0):
                        verts_in_common_with_neighbor.sort(key=lambda v: v.z)
                    elif offset == (1,0):
                        verts_in_common_with_neighbor.sort(key=lambda v: -v.z)

                    elif offset == (1,1):
                        verts_in_common_with_neighbor.sort(key=lambda v: -v.z*v.x)
                    elif offset == (1,-1):
                        verts_in_common_with_neighbor.sort(key=lambda v: -v.x)
                    elif offset == (-1,-1):
                        verts_in_common_with_neighbor.sort(key=lambda v: -v.x)
                    elif offset == (-1,1):
                        verts_in_common_with_neighbor.sort(key=lambda v: v.x)

                    for i in range(len(verts_in_common_with_neighbor)-1):
                        current_vert = verts_in_common_with_neighbor[i]+(Vec3.up*y)
                        next_vert = verts_in_common_with_neighbor[i+1]+(Vec3.up*y)

                        mesh.vertices.extend((current_vert, current_vert+Vec3.up, next_vert))
                        mesh.vertices.extend((next_vert, current_vert+Vec3.up, next_vert+Vec3.up))


    # # print('---------------', mesh.vertices)

    unique_vertices = list(set(mesh.vertices))
    mesh.triangles = [unique_vertices.index(v) for v in mesh.vertices]
    mesh.vertices = unique_vertices


    # subdivide

    verts = mesh.vertices
    faces = tuple(chunk_list(mesh.indices, 3))
    subdivided_mesh = pysubdivide(1, verts, faces, list(chain.from_iterable(faces)), [len(face) for face in faces], verbose=False)
    mesh.vertices = subdivided_mesh['vertices']
    mesh.triangles = subdivided_mesh['faces']


    # mesh.save('exported_mesh.obj')
    # mesh.triangles = list(range(len(mesh.vertices)))

    mesh.generate_normals(smooth=False, regenerate=False)
    # Entity(model=Mesh(vertices=mesh.vertices, mode='point', thickness=.01), always_on_top=True, color=color.lime)
    mesh.generate()
render()
# mesh.save('exported_mesh.ursinamesh')
# mesh.save('exported_mesh.obj')
from ursina.shaders import normals_shader, lit_with_shadows_shader
e = Entity(model=mesh, shader=normals_shader, scale_y=.75, color=color.hsv(100,.1,.5))

# wireframe = Entity(model=copy(mesh), wireframe=True, color=e.color.tint(-.05), unlit=True, scale=e.scale)
# DirectionalLight().look_at(Vec3(.5,-1,.5))
# Sky(unlit=True)

from ursina.shaders import fxaa_shader
camera.shader = fxaa_shader
EditorCamera(rotation_x=45, rotation_smoothing=10)

def input(key):
    if key == 'h':
        e.enabled = not e.enabled


# window.size = Vec2(1920, 1080)
# window.position = (0,0)
app.run()
