import math

from ursina import Vec3
from copy import copy
import math
from sunsnaker import sunsnaker

# @sunsnaker
# def decimate_mesh_by_angle():
#     # print('DDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD')
#     return ['YESASSSSS', 'osifjsoeijf']

# @sunsnaker
def decimate_mesh_by_angle(vertices, triangles, angle_threshold):

    def cross(v1, v2):
        return [v1[1] * v2[2] - v1[2] * v2[1],
            v1[2] * v2[0] - v1[0] * v2[2],
            v1[0] * v2[1] - v1[1] * v2[0]]

    def normalize(v):
        length = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        if length > 0:
            return [v[0] / length, v[1] / length, v[2] / length]
        else:
            return [0, 0, 0]


    def dot(v1, v2):
        return v1[0] * v2[0] + v1[1] * v2[1] + v1[2] * v2[2]

    def compute_face_normal(vertices, tri):
        v1 = subtract(vertices[tri[1]], vertices[tri[0]])
        v2 = subtract(vertices[tri[2]], vertices[tri[0]])
        return normalize(cross(v1, v2))

    def compute_dihedral_angle(normal1, normal2):
        # import math
        dot_product = dot(normal1, normal2)
        dot_product = max(-1.0, min(1.0, dot_product))  # Clamp to avoid errors
        angle_radians = math.acos(dot_product)
        # print('-rrrr', angle_radians)
        return math.degrees(angle_radians)

    def edge_to_triangles_map(triangles):
        edge_map = dict()
        for i, tri in enumerate(triangles):
            for j in range(3):
                edge = tuple(sorted([tri[j], tri[(j + 1) % 3]]))
                if not edge in edge_map:
                    edge_map[edge] = []
                edge_map[edge].append(i)

        return edge_map

    def subtract(v1, v2):
        result = [v1[0] - v2[0], v1[1] - v2[1], v1[2] - v2[2]]
        return result

    # Ensure all vertices are tuples
    # vertices = [tuple(v) for v in vertices]

    # Precompute normals
    normals = [compute_face_normal(vertices, tri) for tri in triangles]

    # Map edges to triangles
    edge_map = edge_to_triangles_map(triangles)

    # List of edges to collapse
    collapsible_edges = []

    for key, value in edge_map.items():
        edge = key
        tri_indices = value
        if len(tri_indices) == 2: # Only consider edges shared by two triangles
            tri1, tri2 = tri_indices
            angle = compute_dihedral_angle(normals[tri1], normals[tri2])
            if angle <= angle_threshold:
                collapsible_edges.append(edge)

    # Perform edge collapses
    new_vertices = [e for e in vertices]
    new_triangles = [e for e in triangles]
    # new_vertex = []
    # new_triangles = []

    for edge in collapsible_edges:
        v1, v2 = edge

        # Compute midpoint of the edge
        # new_vertex = tuple((new_vertices[v1][i] + new_vertices[v2][i]) / 2 for i in range(3))
        edge_midpoint = [(new_vertices[v1][0] + new_vertices[v2][0]) / 2,
            (new_vertices[v1][1] + new_vertices[v2][1]) / 2,
            (new_vertices[v1][2] + new_vertices[v2][2]) / 2,
            ]
        new_vertex_idx = len(new_vertices)
        # print(new_vertex_idx)

        new_vertices.append(edge_midpoint)

        # Update triangles
        updated_triangles = []
        for tri in new_triangles:
            if v1 in tri or v2 in tri:
                # Replace v1 and v2 with the new vertex index
                new_tri = [new_vertex_idx if v == v1 or v == v2 else v for v in tri]
                # new_tri = []
                # for v in tri:
                #     if v == v1 or v == v2:
                #         new_tri.append(new_vertex_idx)
                #     else:
                #         new_tri.append(v)

                if len(set(new_tri)) == 3:  # Keep only valid triangles
                    updated_triangles.append(new_tri)
            else:
                updated_triangles.append(tri)
        new_triangles = updated_triangles

    # print('-----------------:', compiled, perf_counter() - t)
    return [new_vertices, new_triangles]
    # return []


if __name__ == '__main__':
    # compiled: 0.014
    # python:   0.0117
    # cythonizer.__autocythonize__ = False

    from ursina import *
    from time import perf_counter

    app = Ursina()

    noise = Array2D(width=64, height=32)
    for (x,z), value in enumerate_2d(noise):
        noise[x][z] = random.randint(0,128)

    m = Terrain(height_values=noise)
    m.colors = [hsv(0,0,e.y) for e in m.vertices]
    original_terrain_entity = Entity(model=m, scale=(noise.width,2,noise.height))
    EditorCamera()
    m.triangles = list(chunk_list(m.indices, 3))
    # print(m.triangles)
    m.generate()

    m_low = Mesh()
    terrain = Entity(model=m_low, scale=original_terrain_entity.scale, z=noise.height, color=color.azure)
    wireframe = Entity(model=copy(terrain.model), wireframe=True, color=color.green, parent=terrain, y=.01)

    slider = Slider(min=0, max=180, step=1, default=85, dynamic=False)
    def _on_value_changed():
        org_vertex_count = len(m.vertices)
        # from time import perf_counter
        t = perf_counter()
        # print(m.vertices)
        verts = [tuple(v) for v in m.vertices]
        tris = list(chunk_list(m.indices, 3))

        # verts = [[0,0,0], [1,1,0], [2,2,0], [3,3,0], [4,4,0], [5,5,0]]
        # tris = [[0,1,2], [3,4,5]]
        # print(tris)
        # m_low.vertices, m_low.triangles = 
        result = decimate_mesh_by_angle(verts, tris, slider.value)
        # print(result[1])
        m_low.vertices, m_low.triangles = result
        print('----', perf_counter() - t)
        # print(len(result), len(result[0]), len(result[1]))
        m_low.colors = [hsv(0,0,e[1]) for e in m_low.vertices]
        m_low.generate()
        wireframe.model = copy(m_low)
        print('finished decimating', org_vertex_count, '-->', len(m_low.vertices))
    slider.on_value_changed = _on_value_changed

    slider.on_value_changed()


    app.run()