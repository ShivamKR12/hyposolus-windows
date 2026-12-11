from ursina import *
import tripy


_mesh = load_blender_scene('square_voronoi', models_only=True,
    # reload=True,
    normals=False, uvs=False, triangulate=False)['voroterra']


original_vertices = [round(Vec3(*v), 2) for v in deepcopy(_mesh.vertices)]
polys = _mesh.triangles
_poly_verts = [[Vec3(_mesh.vertices[idx]) for idx in poly] for poly in _mesh.triangles]
_centers = [sum(verts)/len(verts) for verts in _poly_verts]

class Poly:
    def __init__(self, shape=None, center=Vec3.zero, vertices=None, triangles=None, edges=None):
        self.shape = shape if shape else []
        self.center = center
        self.triangles = triangles if triangles else []
        self.vertices = vertices if vertices else []
        self.edges = edges if edges else []
        self.shared_lines_in_direction = []

        triangulated_shape = tripy.earclip([v.xz for v in vertices])
        # print(triangulated_shape)
        self.faces = []
        for triangle in triangulated_shape:
            self.faces.append([Vec3(e[0], 0, e[1]) for e in triangle])


SIZE = 8

poly_grid = LoopingList([LoopingList([None for y in range(SIZE)]) for x in range(SIZE)])
for poly, pos, in zip(polys, _centers):
    x, z = [int(e) for e in (pos).xz]
    poly = LoopingList(poly)
    poly_grid[x][z] = Poly(
        shape=poly,
        center=Vec3(*pos),
        vertices=LoopingList([Vec3(*original_vertices[idx]) for idx in poly]),
        edges=[(poly[i], poly[i+1]) for i in range(0, len(poly), 1)],
        )
    # debug render grid
    # Entity(model=Mesh(mode='line', vertices=poly_grid[x][z].vertices + [poly_grid[x][z].vertices[0],]), color=lerp(color.random_color().tint(.2), color.magenta.tint(-.3), .5), y=.01)
    # Entity(model=Mesh(vertices=[Vec3(*original_vertices[idx]) for idx in poly]), color=lerp(color.random_color().tint(.2), color.magenta.tint(-.3), .5), y=.01)


directional_colors = [color.green, color.lime, color.blue, color.pink, color.violet, color.turquoise, color.red, color.yellow]
for (x, z), current_poly in enumerate_2d(poly_grid):

    for offset_index, offset in enumerate([(0,1), (1,1), (1,0), (1,-1), (0,-1), (-1,-1), (-1,0), (-1,1)]):
        other = poly_grid[x + offset[0]][z + offset[1]].edges 
        shared_edges = [edge for edge in current_poly.edges if edge in other or edge[::-1] in other]

        if x == 0:
            other_poly = poly_grid[7][z+offset[1]] 
            for edge in current_poly.edges:
                edge_verts = [original_vertices[idx] for idx in edge]
                if round(edge_verts[0]+Vec3(8,0,0),2) in other_poly.vertices and round(edge_verts[1]+Vec3(8,0,0),2) in other_poly.vertices:
                    shared_edges.append(edge) 

        if x == 7:
            other_poly = poly_grid[0][z+offset[1]] 
            for edge in current_poly.edges:
                edge_verts = [original_vertices[idx] for idx in edge]
                if round(edge_verts[0]+Vec3(-8,0,0),2) in other_poly.vertices and round(edge_verts[1]+Vec3(-8,0,0),2) in other_poly.vertices:
                    shared_edges.append(edge) 

        if z == 0:
            other_poly = poly_grid[x+offset[0]][7] 
            for edge in current_poly.edges:
                edge_verts = [original_vertices[idx] for idx in edge]
                if round(edge_verts[0]+Vec3(0,0,8),2) in other_poly.vertices and round(edge_verts[1]+Vec3(0,0,8),2) in other_poly.vertices:
                    shared_edges.append(edge) 

        if z == 7:
            other_poly = poly_grid[x+offset[0]][0] 
            for edge in current_poly.edges:
                edge_verts = [original_vertices[idx] for idx in edge]
                if round(edge_verts[0]+Vec3(0,0,-8),2) in other_poly.vertices and round(edge_verts[1]+Vec3(0,0,-8),2) in other_poly.vertices:
                    shared_edges.append(edge) 

        # corners (just handling bottom right and top left for now. should handle other diagonal too, if those tiles gets changed to have digonal corners)
        if x == 7 and z == 0:
            other_poly = poly_grid[0][7] 
            for edge in current_poly.edges:
                edge_verts = [original_vertices[idx] for idx in edge]
                if round(edge_verts[0]+Vec3(-8,0,8),2) in other_poly.vertices and round(edge_verts[1]+Vec3(-8,0,8),2) in other_poly.vertices:
                    shared_edges.append(edge) 

        if x == 0 and z == 7:
            other_poly = poly_grid[7][0] 
            for edge in current_poly.edges:
                edge_verts = [original_vertices[idx] for idx in edge]
                if round(edge_verts[0]+Vec3(8,0,-8),2) in other_poly.vertices and round(edge_verts[1]+Vec3(8,0,-8),2) in other_poly.vertices:
                    shared_edges.append(edge) 

        
        
        current_poly.shared_lines_in_direction.append(shared_edges)
        if not shared_edges:
            # print('skip')
            continue

        if __name__ == '__main__':
            verts_in_common_with_neighbor = [original_vertices[i] for i in flatten_list(shared_edges)]
            # debug render
            Entity(model=Mesh(mode='line', vertices=[lerp(e, current_poly.center, .1) for e in original_vertices], triangles=shared_edges, thickness=6), color=directional_colors[offset_index], y=.01)


if __name__ == '__main__':
    app = Ursina()
    EditorCamera()

    # poly_grid = LoopingList([LoopingList([None for y in range(SIZE)]) for x in range(SIZE)])
    for poly, pos, in zip(polys, _centers):
        x, z = [int(e) for e in (pos).xz]
        # debug render grid
        Entity(model=Mesh(mode='line', vertices=poly_grid[x][z].vertices + [poly_grid[x][z].vertices[0],]), color=lerp(color.random_color().tint(.2), color.magenta.tint(-.3), .5), y=.01)
        # Entity(model=Mesh(vertices=[Vec3(*original_vertices[idx]) for idx in poly]), color=lerp(color.random_color().tint(.2), color.magenta.tint(-.3), .5), y=.01)

    centers_debug_renderer = Entity(model=Mesh(vertices=_centers, mode='point', thickness=.02), color=color.magenta, y=.1)
    
    for i, v in enumerate(_mesh.vertices):
        Text(parent=scene, position=v, always_on_top=True, scale=2, text=f'{i}', billboard=True, origin=(0,-.5), color=color.black)
    app.run()
