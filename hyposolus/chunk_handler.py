from ursina import *


class ChunkHandler(Entity):
    def __init__(self, chunks:Array2D, chunk_size, player, margin:int=1, **kwargs):
        super().__init__(**kwargs)
        self.chunks = chunks
        self.chunk_size = chunk_size
        self.player = player
        self.prev_coordinate = Vec3(0,0,0)
        self.margin = margin

        # self.chunk_visualizers = Array2D(width=chunks.width, height=chunks.height)
        # for (x,z), _ in enumerate_2d(self.chunks):
        #     self.chunk_visualizers[x][z] = Entity(parent=self, model='wireframe_cube', position=Vec3(x,0,z)*chunk_size, origin=(-.5,-.5,-.5), scale=chunk_size, color=color.azure)

        self.goto_chunk(Vec3.zero)

    @every(1/20)
    def _update(self):
        if not self.chunks:
            return

        curr_coord = Vec3(*[round_to_closest(int(e)-(self.chunk_size/2), self.chunk_size) / self.chunk_size for e in self.player.position])

        # for (x, z), chunk_viz in enumerate_2d(self.chunk_visualizers):
        #     if x == curr_coord.X and z == curr_coord.Z:
        #         chunk_viz.color = color.red
        #     else:
        #         chunk_viz.color = color.azure

        # print(self.prev_coordinate, curr_coord)
        if curr_coord != self.prev_coordinate:
            self.goto_chunk(curr_coord)


    def goto_chunk(self, coordinate):
        if coordinate.x < 0 or coordinate.z < 0 or coordinate.x >= self.chunks.width or coordinate.z >= self.chunks.height:
            for (x, z), chunk in enumerate_2d(self.chunks):
                chunk.enabled = False
            return
        prev_chunk = self.chunks[self.prev_coordinate.X][self.prev_coordinate.Z]

        for (x, z), chunk in enumerate_2d(self.chunks):
            chunk.enabled = x >= coordinate.x-self.margin and z >= coordinate.z-self.margin and x <= coordinate.x+self.margin and z <= coordinate.z+self.margin

        self.prev_coordinate = coordinate
        if self.chunks[coordinate.X][coordinate.Y].model:
            print('goto chunk:', coordinate, 'num tris:', len(self.chunks[coordinate.X][coordinate.Y].model.vertices)/3)


if __name__ == '__main__':
    app = Ursina()

    # chunks = Array2D(width=8, height=8)
    # for (x,y), value in enumerate_2d(chunks):
    #     print(Vec3(x,0,y)*8)
    #     chunks[x][y] = Entity(model='cube', color=color.random_color(), scale=8, origin=(-.5,-.5,-.5), position=Vec3(x,0,y)*8)



    # size, chunk_size
    def chunk_mesh(mesh, num_chunks, chunk_size=1/8):
        # bounds_helper = Entity(model=mesh)
        # print(bounds_helper.model_bounds.start, bounds_helper.model_bounds.end)
        chunks = Array2D(width=num_chunks[0], height=num_chunks[1])
        for (x,z), value in enumerate_2d(chunks):
            chunks[x][z] = []

        polys = list(chunk_list(mesh.generated_vertices, 3))
        # print(polys)

        for i, tri in enumerate(polys):
            # print(f'{i}/{len(polys)}')
            # if any of the triangles vertices is inside a rectangle, add it to that chunk.
            if chunk_size >= 1:
                min_x = floor(min(v.x for v in tri) / chunk_size)
                min_y = floor(min(v.z for v in tri) / chunk_size)
                max_x = ceil(max(v.x for v in tri) / chunk_size)
                max_y = ceil(max(v.z for v in tri) / chunk_size)
            else:
                min_x = floor(min(v.x for v in tri) / chunk_size)
                min_y = floor(min(v.z for v in tri) / chunk_size)
                max_x = ceil(max(v.x for v in tri) / chunk_size)
                max_y = ceil(max(v.z for v in tri) / chunk_size)

            min_x = clamp(min_x, 0, chunks.width)
            max_x = clamp(max_x, 0, chunks.width)
            min_y = clamp(min_y, 0, chunks.height)
            max_y = clamp(max_y, 0, chunks.height)

            # print(min_x, max_x, min_y, max_y)
            for x in range(min_x, max_x):
                for y in range(min_y, max_y):
                    # print('append tri', i, 'to chunk', x, y)
                    chunks[x][y].append(tri)

        return chunks

    reference = Entity(x=-1, model=Terrain('heightmap_1', skip=4), texture='grass', texture_scale=(3,3), origin=(-.5,0,-.5), wireframe=True, color=color.green)
    target_mesh = reference.model
    target_mesh.vertices = [v+Vec3(.5,0,.5) for v in target_mesh.vertices]
    chunk_size = 1/8
    num_chunks = Vec2(8,8)
    chunks = chunk_mesh(target_mesh, num_chunks, chunk_size)
    grid = Entity(x=-1, model=Grid(*num_chunks), rotation_x=90, color=color.red, scale=num_chunks*chunk_size, origin=(-.5,-.5))

    for (x,z), value in enumerate_2d(chunks):
        if not value:
            chunks[x][z] = Entity(model='cube', color=color.random_color(), position=Vec3(x-1,0,z)*chunk_size, origin=(-.5,-.5,-.5), scale=chunk_size)
            continue
        chunks[x][z] = Entity(x=-1, model=Mesh(vertices=flatten_list(value)), color=color.random_color())


    target_mesh = load_model('tower_collider.ursinamesh')
    reference = Entity(model=target_mesh, wireframe=True)
    chunk_size = 8
    num_chunks = Vec2(5,7)
    chunks = chunk_mesh(target_mesh, num_chunks, chunk_size)
    grid = Entity(model=Grid(*num_chunks), rotation_x=90, color=color.red, scale=num_chunks*chunk_size, origin=(-.5,-.5))

    for (x,z), value in enumerate_2d(chunks):
        if not value:
            chunks[x][z] = Entity(model='wireframe_cube', color=color.random_color(), position=Vec3(x,0,z)*chunk_size, origin=(-.5,-.5,-.5), scale=chunk_size)
            continue
        chunks[x][z] = Entity(model=Mesh(vertices=flatten_list(value)), color=color.random_color())



    # from ursina.scripts.chunk_mesh import chunk_mesh

    # chunks = chunk_mesh(grid_parent.model, Vec2(8,8))
    # for (x,z), chunk in enumerate_2d(chunks):
    #     chunk.color = color.random_color()

    player = Entity(model='cube', color=color.orange, origin_y=-.5, position=(4,0,4), scale_y=10)
    from ursina.scripts.noclip_mode import NoclipMode
    player.add_script(NoclipMode(speed=20, require_key=None))
    EditorCamera()

    chunk_handler = ChunkHandler(chunks, 8, player, margin=1)

    app.run()

