from ursina import *
from voxel_pathfinding import *


def lerp_path(path, t):
    if t <= 0:
        return path[0]
    if t >= 1:
        return path[-1]

    # Compute segment lengths
    lengths = []
    for i in range(len(path) - 1):
        lengths.append(distance(path[i], path[i+1]))
    total_length = sum(lengths)

    # Find where along the path `t` maps to
    dist = t * total_length
    acc = 0
    for i, seg_len in enumerate(lengths):
        if acc + seg_len >= dist:
            local_t = (dist - acc) / seg_len
            return lerp(path[i], path[i+1], local_t)
        acc += seg_len

    return path[-1]  # fallback

def ramp_curve(t):
    if t < 0.1:
        return t / 0.1
    elif t <= 0.9:
        return 1.0
    elif t <= 1.0:
        return (1.0 - t) / 0.1
    else:
        return 0.0  # fallback if t > 1.0



def simulate_wind(level_data):
    # random.seed(0)
    voxels = level_data['voxels']
    heightmap = level_data['heightmap']
    # voxels = apply_minimum_filter(voxels)
    # voxels = apply_minimum_filter(voxels)

    bounds = voxels.bounds
    # Entity(model='wireframe_cube', position=voxels.bounds.center, scale=bounds.size)
    # new_voxels = Array3D(*(bounds.size + Vec3(4)))
    # new_voxels.paste(voxels, 2,2,2,)
    # voxels = new_voxels

    bounds = voxels.bounds
    from time import perf_counter
    possible_starting_points = [Vec3(0, y+bounds.start.y, z+bounds.start.z) for
        (y,z), _ in enumerate_2d(Array2D(bounds.size.y, bounds.size.z))
        if voxels.get(0,y,z) == 0
        ]

    print('num possible_starting_points:', len(possible_starting_points))
    # starting_points = random.sample(possible_starting_points, min(25, len(possible_starting_points)))
    starting_points = possible_starting_points
    # starting_points = [e+Vec3(0,random.uniform(-.5,.5),random.uniform(-.5,.5)) for e in possible_starting_points]
    end_points = [e + Vec3(bounds.size.x,0,0)
        # +Vec3(0,random.randint(-1,1),random.randint(-1,1))     # add random offset to end point
        for e in starting_points]
    # Entity(model=Mesh(vertices=starting_points, mode=MeshModes.point, thickness=.1), color=color.orange)
    # Entity(model=Mesh(vertices=end_points, mode=MeshModes.point, thickness=.1), color=color.azure)

    paths = []

    for start, end in zip(starting_points, end_points):
        # Entity(model='diamond', color=color.azure, position=random_point)
        t = perf_counter()
        # print(f'finding path from', start, '-->', end )
        path = a_star(voxels, start, end)
        # print('new path')
        if not path:
            print('point is too close')
            continue
        paths.append([Vec3(*e) for e in path])

    # remove straight paths
    paths = [path for path in paths if len(set([path[i+1]-path[i] for i in range(len(path)-1)])) > 1]

    # paths = random.sample(paths, min(25, len(paths)))


    leylines = []
    for path in paths:
        smooth_path = []
        for i in range(1, len(path)-3, 1):
            smooth_path.append((path[i-1]+path[i]+path[i+1]) / 3)
        path = smooth_path
        # path.append(end)

        if len(path) <= 2:
            continue

        gradient = [lerp(hsv(210, 1, 1,1), color.white, 1-(i/len(path))) for i in range(len(path))]
        gradient.append(hsv(0,0,1,0))
        # thickness = []
        # thicknesses = [lerp(1, .1, i/len(path)) *.1 for i in range(len(path))]

        # add randomness
        # path = [e+(Vec3(0,random.random(),random.random())*.25) for e in path]


        checkerboard_transparent = load_texture('checkerboard_transparent', filtering=None)
        for p in path:
            p.y += sample_bilinear(heightmap, p.x, p.z) / 255 * 24

        from ursina.shaders import triplanar_shader
        leyline = Entity(model=Pipe(base_shape=Quad(segments=0), path=path, thicknesses=(Vec2(0.01),)),
            texture='wind_noise', texture_scale=Vec2(1,1), texture_offset=Vec2(0,path[0].z/100),
            color=color.hex('#aae1eb'),
            alpha=.25,
        )
        leylines.append(leyline)

    return leylines


if __name__ == '__main__':
    app = Ursina()
    path = Path('.') / 'levels/sword.voroterra'
    with path.open('r') as f:
        text = f.read()

    from ursina import Color
    from voroterra.voroterra import decode_voxels
    scope_vars = dict(dict=dict, int=int, decode_voxels=decode_voxels, Array2D=Array2D, Vec3=Vec3, Color=Color, hsv=hsv, level_data=None)
    exec(text, {'__builtins__': {}, '__name__':'exec'}, scope_vars)
    level_data = scope_vars['level_data']

    lines = simulate_wind(level_data)

    def update():
        for e in lines:
            e.texture_offset += Vec2(-.033,.01) * time.dt


    Sky(color=color.dark_gray)
    EditorCamera()
    camera.fov = 100
    from ursina.shaders import fxaa_shader
    camera.clip_plane_far = 200
    camera.shader = fxaa_shader

    from ursina.shaders import colored_lights_shader
    terrain_mesh = Entity(model='sword_terrain.ursinamesh', shader=colored_lights_shader, color=color.dark_gray)
    buildings_mesh = Entity(model='sword_buildings.ursinamesh', shader=colored_lights_shader, color=color.dark_gray)


    app.run()