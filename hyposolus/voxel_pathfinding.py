import heapq

# Define a Node class to store voxel coordinates and costs
class Node:
    def __init__(self, x, y, z, g=0, h=0):
        self.x = x
        self.y = y
        self.z = z
        self.g = g  # Cost from start to this node
        self.h = h  # Heuristic cost from this node to goal
        self.f = g + h  # Total cost
        self.parent = None  # Parent node for path reconstruction

    def __lt__(self, other):
        return self.f < other.f

def heuristic(node, goal):
    # Use Manhattan distance as heuristic
    return abs(node.x - goal.x) + abs(node.y - goal.y) + abs(node.z - goal.z)

def get_neighbors(node, grid):
    # 3D grid directions: left, right, up, down, forward, back
    directions = [
        (1, 0, 0), (-1, 0, 0),
        (0, 1, 0), (0, -1, 0),
        (0, 0, 1), (0, 0, -1)
    ]
    neighbors = []
    max_x, max_y, max_z = grid.size

    for dx, dy, dz in directions:
        nx, ny, nz = node.x + dx, node.y + dy, node.z + dz
        # Check if neighbor is within grid bounds and walkable
        # if 0 <= nx < max_x and 0 <= ny < max_y and 0 <= nz < max_z:
        if grid.get(nx,ny,nz, 0) == 0:  # Only add if the voxel is walkable
            neighbors.append(Node(nx, ny, nz))
    return neighbors

def reconstruct_path(current):
    path = []
    while current:
        path.append((current.x, current.y, current.z))
        current = current.parent
    path.reverse()  # Reverse the path to get it from start to goal
    return path

def a_star(grid, start, goal, max_iterations=1024*4):
    start_node = Node(*start)
    goal_node = Node(*goal)

    open_list = []
    heapq.heappush(open_list, (start_node.f, start_node))
    visited = set()
    visited.add((start_node.x, start_node.y, start_node.z))

    iterations = 0

    while open_list:
        iterations += 1
        if iterations > max_iterations:
            print("A* terminated: reached max_iterations limit.")
            return []

        _, current = heapq.heappop(open_list)

        if (current.x, current.y, current.z) == (goal_node.x, goal_node.y, goal_node.z):
            return reconstruct_path(current)

        for neighbor in get_neighbors(current, grid):
            neighbor.g = current.g + 1
            neighbor.h = heuristic(neighbor, goal_node)
            neighbor.f = neighbor.g + neighbor.h
            neighbor.parent = current

            if (neighbor.x, neighbor.y, neighbor.z) not in visited:
                visited.add((neighbor.x, neighbor.y, neighbor.z))
                heapq.heappush(open_list, (neighbor.f, neighbor))

    return []



def catmull_rom_spline(p0, p1, p2, p3, num_points=100):
    import numpy as np
    """
    Calculate Catmull-Rom spline points.

    Args:
        p0, p1, p2, p3: Control points of the spline.
        num_points: Number of points to generate between p1 and p2.

    Returns:
        numpy array of interpolated points.
    """
    points = []
    for t in np.linspace(0, 1, num_points):
        # Catmull-Rom spline formula
        x = 0.5 * ((2 * p1[0]) +
                   (-p0[0] + p2[0]) * t +
                   (2*p0[0] - 5*p1[0] + 4*p2[0] - p3[0]) * t**2 +
                   (-p0[0] + 3*p1[0] - 3*p2[0] + p3[0]) * t**3)

        y = 0.5 * ((2 * p1[1]) +
                   (-p0[1] + p2[1]) * t +
                   (2*p0[1] - 5*p1[1] + 4*p2[1] - p3[1]) * t**2 +
                   (-p0[1] + 3*p1[1] - 3*p2[1] + p3[1]) * t**3)

        z = 0.5 * ((2 * p1[2]) +
                   (-p0[2] + p2[2]) * t +
                   (2*p0[2] - 5*p1[2] + 4*p2[2] - p3[2]) * t**2 +
                   (-p0[2] + 3*p1[2] - 3*p2[2] + p3[2]) * t**3)

        points.append((x, y, z))
    return np.array(points)

def apply_smooth_to_path(path):
    if len(path) < 4:
        return path  # Not enough points to create a spline

    smoothed_points = []

    # Iterate over the path with a sliding window of 4 points
    for i in range(len(path) - 3):
        p0 = path[i]
        p1 = path[i + 1]
        p2 = path[i + 2]
        p3 = path[i + 3]

        # Generate points from Catmull-Rom spline
        segment_points = catmull_rom_spline(p0, p1, p2, p3, num_points=8)
        smoothed_points.extend(segment_points)

    return smoothed_points


def apply_minimum_filter(voxels):
    from copy import deepcopy
    from ursina import enumerate_3d
    expanded_voxels = deepcopy(voxels)
    # Directions for the 26 neighbors in 3D space (including diagonals)
    directions = [(dx, dy, dz) for dx in [-1, 0, 1] for dy in [-1, 0, 1] for dz in [-1, 0, 1] if (dx, dy, dz) != (0, 0, 0)]

    for (x,y,z), value in enumerate_3d(voxels):
        if value == 0:  # Only check if the voxel is walkable
            for dx, dy, dz in directions:   # Check all neighbors
                nx, ny, nz = x + dx, y + dy, z + dz
                if 0 <= nx < voxels.width and 0 <= ny < voxels.height and 0 <= nz < voxels.depth:
                    if voxels[nx][ny][nz] == 1:
                        expanded_voxels[x][y][z] = 1
                        break

    return expanded_voxels

def simplify_path(path):
    from ursina import distance
    simplified_path = [path[0], ]
    prev_direction = None
    for i in range(len(path)-1):
        current_point = path[i]
        next_point = path[i+1]
        direction = next_point - current_point
        if direction != prev_direction or distance(simplified_path[-1],next_point) > 8:
            simplified_path.append(next_point)
            prev_direction = direction
    return simplified_path


if __name__ == '__main__':
    from ursina import *
    app = Ursina()
    application.asset_folder = Path(__file__).parent.parent
    from voroterra.voroterra import decode_voxels
    from hyposolus import level_folder
    path = (level_folder / 'sword.voroterra').resolve()
    with path.open('r') as f:
        text = f.read()

    from ursina import Color
    scope_vars = dict(dict=dict, int=int, decode_voxels=decode_voxels, Array2D=Array2D, Vec3=Vec3, Color=Color, hsv=hsv, level_data=None)
    exec(text, {'__builtins__': {}, '__name__':'exec'}, scope_vars)
    level_data = scope_vars['level_data']
    voxels = level_data['voxels']
    print('size:', voxels.size)
    voxels = level_data['voxels']
    voxels = apply_minimum_filter(voxels)
    voxels = apply_minimum_filter(voxels)


    import random
    # random.seed(0)
    converging_point = Vec3(12, 12, 12)
    from hyposolus import matcap_shader
    center_crystal = Entity(model='magic_crystal', shader=matcap_shader, texture='shiny_rainbow', position=converging_point, scale=Vec3(1,1,1)*.5)
    center_crystal.animate('rotation_y', 360, duration=60, loop=True, curve=curve.linear)

    EditorCamera()
    possible_starting_points = [Vec3(*pos) for pos, value in enumerate_3d(voxels) if value == 0]
    starting_points = random.sample(possible_starting_points, 20)
    # for random_point in starting_points:
    #     Entity(model='cube', scale=.1, position=random_point)

    leylines = []
    for random_point in starting_points:
        # Entity(model='diamond', color=color.azure, position=random_point)

        path = a_star(voxels, random_point, converging_point)
        if not path:
            print('point is too close')
            continue
        path = [Vec3(*e) for e in path]
        path = simplify_path(path)

        # path = [Vec3(e[0],e[1],e[2]) for e in apply_smooth_to_path(path)]
        smooth_path = []
        for i, e in enumerate(LoopingList(path[:-1])):
            smooth_path.append(lerp(path[i],path[i+1],.5))
        path=smooth_path

        # print
        # smooth_path = smooth_path(simplified_path)]
        # print('------------', smooth_path[0])
        # print('----------------', len(smoothed_path))

        # smooth_path = []
        # smooth_path = path
        # for i in range(1, len(simplified_path)-2, 1):
        #     smooth_path.append((simplified_path[i-1]+simplified_path[i]+simplified_path[i+1]) / 3)

        if not path:
            continue
        # print(smooth_path)
        gradient = [lerp(hsv(210, 1, 1,0), color.white, i/len(path)) for i in range(len(path))]
        path.append(converging_point)
        gradient.append(hsv(0,0,1,0))
        # thickness = []
        thicknesses = [lerp(1, .1, i/len(path)) *.1 for i in range(len(path))]
        leyline = Entity(model=Pipe(base_shape=Quad(segments=0), path=path,
            color_gradient=gradient,
            thicknesses=thicknesses
            ),
            # texture='grass'
            texture='radial_gradient', texture_scale=Vec2(10,.001), texture_offset=Vec2(0,.5)
        )
        leylines.append(leyline)

        thicknesses = [lerp(1, .1, i/len(path)) *.3 for i in range(len(path))]
        leyline = Entity(model=Pipe(base_shape=Quad(segments=0), path=path,
            color_gradient=gradient,
            thicknesses=thicknesses
            ),
            # texture='grass'
            texture='radial_gradient', texture_scale=Vec2(2,.001), texture_offset=Vec2(0,.5), alpha=.5
        )
        leylines.append(leyline)
        # Entity(model=Pipe(path=smooth_path), color=color.red, wireframe=True)
        # for p in smoothed_path[::50]:
        #     Entity(model='diamond', color=color.azure, position=p, alpha=.5)
        # print(path)

    def update():
        for e in leylines:
            e.texture_offset += Vec2(1,0) * time.dt * -1 *.5

    from hyposolus import hyposolus_shader
    terrain_mesh = Entity(model='sword_terrain.ursinamesh', shader=hyposolus_shader, texture='grass')
    buildings_mesh = Entity(model='sword_buildings.ursinamesh', shader=hyposolus_shader, texture='grass')
    # Sky(texture='sky_shadowbringers', color=color.gray)
    from hyposolus.sky_generator import SkyGenerator
    sky_generator = SkyGenerator(generate_on_init=False)
    sky_generator.gradient_editor.value_setter({'0': '#2a2515ff', '30': '#f1d586ff', '31': '#f1d586ff'}, False)      # sandstorm
    sky_generator.generate()
    app.run()