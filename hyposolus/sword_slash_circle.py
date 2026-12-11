from ursina import *
from ursina.ursinamath import rotate_around_point_2d

class SwordSlashCircle(Mesh):
    '''A hollow circle'''

    def __init__(self, resolution=12, radius=.5, inner_radius=.25):
        verts = []
        outer_points = (Vec3(rotate_around_point_2d(Vec3(0,radius,0),       Vec3.zero, 360* i/(resolution)), 0) for i in range(resolution+1))
        inner_points = (Vec3(rotate_around_point_2d(Vec3(0,inner_radius,0), Vec3.zero, 360* i/(resolution)), 0) for i in range(resolution+1))
        alternating_points = [point for pair in zip(outer_points, inner_points) for point in pair]

        uvs = []
        for i in range(resolution+1):
            uvs.extend((
                Vec2(i/(resolution), 1), 
                Vec2(i/(resolution), 0)
                ))

        super().__init__(vertices=alternating_points, mode='tristrip', uvs=uvs)


if __name__ == '__main__':
    from ursina.shaders import transition_shader
    app = Ursina()

    sword_slash = Entity(model=SwordSlashCircle(inner_radius=.1), texture='stars', double_sided=True, shader=transition_shader,
        shader_input=dict(min_cutoff=0, mask_texture=load_texture('sword_slash'))
    )

    seq = Sequence(auto_play=False)
    for i in range(32+1):
        seq.append(Func(sword_slash.set_shader_input, 'min_cutoff', i/32))
        # seq.append(Func(sword_slash.set_shader_input, 'max_cutoff', lerp(.8, 1, i/32)))
        seq.append(Wait(1/32*.5))

    def input(key):
        if key == 'space':
            seq.start()
            sword_slash.rotation_z = 0
            sword_slash.animate('rotation_z', 180, duration=.5, curve=curve.out_expo)

    # sword_slash_parent = Entity(rotation_x=90)
    # sword_slash.parent=sword_slash_parent
    # sword_slash.rotation_y=-15
    sword_slash.rotate((90,0,0))
    sword_slash.rotate((0,-15,0))
    # sword_slash.rotation = (90,-15,0)

    # sword_slash.look_at(Vec3(0.418228, -0.009049, 0),Vec3.back)
    # def update():
    #     sword_slash.rotate(Vec3(100*time.dt,0,0))
    window.color=color.white
    EditorCamera()

    app.run()
