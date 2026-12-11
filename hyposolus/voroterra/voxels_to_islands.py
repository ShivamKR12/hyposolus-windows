from collections import deque
from ursina import Vec3
from ursina.array_tools import Array3D, enumerate_3d

def voxels_to_islands(voxels:Array3D):
    def is_valid(x, y, z):
        return 0 <= x < len(voxels) and 0 <= y < len(voxels[0]) and 0 <= z < len(voxels[0][0])

    def bfs(start_x, start_y, start_z):
        """ Flood-fill using BFS to find all connected voxels """
        queue = deque([(start_x, start_y, start_z)])
        component_voxels = []
        voxels[start_x][start_y][start_z] = 0  # Mark as visited

        while queue:
            x, y, z = queue.popleft()
            component_voxels.append((x, y, z))

            # Check all 26 possible neighbors (full connectivity)
            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    for dz in [-1, 0, 1]:
                        if dx == dy == dz == 0:  # Skip self
                            continue
                        nx, ny, nz = x + dx, y + dy, z + dz
                        if is_valid(nx, ny, nz) and voxels[nx][ny][nz] == 1:
                            voxels[nx][ny][nz] = 0  # Mark visited
                            queue.append((nx, ny, nz))

        return component_voxels

    components = []

    for (x,y,z), value in enumerate_3d(voxels):
        if not value:
            continue
        component_voxels = bfs(x, y, z)

        # Get bounding box
        min_x = min(v[0] for v in component_voxels)
        min_y = min(v[1] for v in component_voxels)
        min_z = min(v[2] for v in component_voxels)
        max_x = max(v[0] for v in component_voxels)
        max_y = max(v[1] for v in component_voxels)
        max_z = max(v[2] for v in component_voxels)

        size = Vec3(max_x - min_x + 1, max_y - min_y + 1, max_z - min_z + 1)

        # Create local chunk
        pattern = Array3D(width=size.X, height=size.Y, depth=size.Z)
        for vx, vy, vz in component_voxels:
            pattern[vx - min_x][vy - min_y][vz - min_z] = 1  # Map to local space

        components.append({
            "position": (min_x, min_y, min_z),
            "size": size,
            "pattern": pattern
        })

    return components

if __name__ == '__main__':
    from ursina import *
    app = Ursina()
    voxels = [
        [[1, 1, 0, 0, 1], [1, 0, 0, 0, 1], [0, 0, 0, 1, 1]],
        [[1, 1, 0, 0, 1], [0, 0, 0, 0, 1], [0, 0, 0, 1, 1]],
        [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 1, 1, 1, 0]],
    ]
    # preview voxels
    Entity(model=Mesh(vertices=[Vec3(x,y,z) for (x,y,z), value in enumerate_3d(voxels) if value], mode='point', thickness=.2), texture='circle', color=color.gray)
    for (x,y,z), value in enumerate_3d(voxels):
        Entity(model='wireframe_cube', position=Vec3(x,y,z), alpha=.025)

    def input(key):
        if key == 'space':
            islands = voxels_to_islands(voxels)

            for i, island in enumerate(islands):
                Entity(position=island['position'], model=Mesh([Vec3(x,y,z) for (x,y,z), value in enumerate_3d(island['pattern']) if value], mode='point', thickness=.2), texture='circle', color=hsv(i*30,1,1), always_on_top=True)
                print(f"Component {i+1}:")
                print(f"  Start XYZ: {island['position']}")
                print(f"  Size: {island['size']}")
                print(f"  Data Chunk: {island['pattern']}")

    EditorCamera()
    window.color = color._16

    app.run()
