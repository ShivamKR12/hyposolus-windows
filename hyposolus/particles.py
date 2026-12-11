from ursina import *
from ursina.shaders.matcap_shader import matcap_shader
from ursina.prefabs.particle_system import ParticleSystem


if __name__ == '__main__':
    from ursina.ursinamath import rotate_around_point_2d
    app = Ursina()

    player = Entity(model='wireframe_cube', color=color.magenta, origin_y=-.5, alpha=1)
    run_particles = ParticleSystem(
        parent=player,
        scale=1,
        speed=1,
        spawn_interval=.05,
        num_particles=1,
        mesh='icosphere',
        world_space=True,
        end_color = color.red,
        end_size=0,
        direction_randomness=Vec3(360),
        loop_every=.1,
        # name='run particles',
    )
    EditorCamera()
    window.color = color.black

    hit_impact_particles = dict(position=player.position+Vec3.up, scale=.5,
        speed=4,
        lifetime=.15,
        num_particles=5,
        direction_randomness=Vec3(0,0,360),
        move_directions='up',
        billboard=True,
        start_size=Vec3(1,2,1),
        end_size=Vec3(.5,.25,.5),
        name='hit_impact', seed=0,
    )
    burst_particles = dict(position=player.position, scale=.5,
        speed=3,
        lifetime=.125,
        num_particles=6,
        direction_randomness=Vec3(360,360,360),
        move_directions='up',
        mesh=Cone(3, radius=.3),
        start_size=(1,1.5,1),
        end_size=0,
        size_curve = curve.linear,
        start_color = (color.gray, color.light_gray),
        end_color = (color.gray, color.light_gray),
        name='burst', seed=0,
    )
    power_up_particles = dict(position=player.position+Vec3(0,.5,0), scale=(.5,1.5,.5),
        speed=2,
        lifetime=.2,
        # direction_randomness=Vec3(360,360,360),
        move_directions='up',
        mesh='diamond',
        start_size=.5,
        end_size=.5,
        size_curve = curve.linear,
        start_color = (color.gray, color.light_gray),
        end_color = (color.gray, color.light_gray),

        num_particles=0,
        spawn_points = [v.xzy for v in Circle(radius=3).vertices][::-1],
        spawn_type = 'random',
        spawn_interval=.0125,
        # loop=True
        name='power_up_particles', seed=0,
    )
    heal_particles = (
        dict(position=player.position + Vec3(0,.5,0), scale=.5,
            start_size = Vec3(1,4,1)* .5,
            end_size = Vec3(0,5,0) * .5,
            speed=4,
            lifetime=.5,
            direction_randomness=Vec3(0,360,0),
            move_directions='up',
            mesh='diamond',
            size_curve = curve.linear,
            start_color = (color.cyan, hsv(300,.5,1)),
            end_color = (color.lime, color.magenta),
            color_curve=curve.linear,
            num_particles=0,
            spawn_points = [v.xzy for v in Circle(radius=3).vertices][::-1],
            spawn_type = 'random',
            spawn_interval=.0125,
            name='heal', seed=0,
        )
        ,
        dict(position=player.position+Vec3(0,.5,0), scale=(.5,.5,.5),
            speed=1,
            lifetime=.5,
            direction_randomness=Vec3(360,360,360),
            move_directions='up',
            mesh='icosphere',
            start_size=.5,
            end_size=0,
            size_curve = curve.linear,
            start_color = color.cyan,
            end_color = color.blue,
            color_curve=curve.linear,
            num_particles=0,
            spawn_points = [v.xzy for v in Circle(radius=3).vertices][::-1],
            spawn_type = 'random',
            spawn_interval=.0125,
            name='heal_dust', seed=0,
        )
    )

    if not load_model('coin.ursinamesh'):
        coin = Cylinder(direction=(0,0,1), height=.1)
        coin.save('coin.ursinamesh')

    gold_particles = dict(position=player.position+Vec3(0,1,0), scale=.5,
        end_size = Vec3(1),
        speed=5,
        lifetime=1,
        direction_randomness=Vec3(0,360,0),
        spin=Vec3(0,15,0) * 10,
        # spin_curve=curve.linear,
        mesh='coin',
        start_color = (color.yellow, color.white),
        # end_color = (color.gold, hsv(40,.9,.9)),
        end_color = (color.gold, hsv(40,.9,.9)),
        color_curve=curve.out_expo,
        num_particles=0,
        spawn_points = [v.xzy for v in Circle(radius=3).vertices][::-1],
        move_directions=[v.xzy.normalized() for v in Circle(radius=3).vertices][::-1],
        spawn_type = 'sequential',
        spawn_interval=.01,

        origin_y=-.5,
        bounce=-2,
        name='gold_particles', seed=0
    )

    landing_dust_particles = dict(position=player.position+Vec3(0,.5,0), scale=1,
        end_size = Vec3(0),
        size_curve=curve.linear,
        speed=4,
        speed_curve=curve.out_circ,
        lifetime=.75,
        direction_randomness=Vec3(0,360,0),
        spin=Vec3(0,15,0) * 10,
        # spin_curve=curve.linear,
        mesh='icosphere',
        start_color = (color.white, color.white),
        end_color = (color.light_gray, color.light_gray),
        color_curve=curve.out_expo,
        num_particles=10,
        spawn_type = 'burst',
        name='landing_dust', seed=0,
    )


    jump_effects = (
        dict(position=player.position+Vec3(0,.25,0), scale=.5,
            start_size = Vec3(.25,2,.25),
            end_size = Vec3(0,8,0),
            speed=8,
            lifetime=.25,
            direction_randomness=Vec3(0,360,0),
            move_directions='up',
            mesh='diamond',
            size_curve = curve.in_expo,
            start_color = (color.smoke, hsv(0,0,.9)),
            end_color = (color.gray, ),
            color_curve=curve.in_expo,
            num_particles=0,
            spawn_points = [v.xzy for v in Circle(radius=3, resolution=6).vertices][::-1],
            spawn_type = 'random',
            spawn_interval=.0125,

            name='jump_lines',
            seed=0,
        )
        ,
        dict(position=player.position + Vec3(0,.5,0), scale=1,
            start_size = Vec3(.25),
            end_size = Vec3(0),
            size_curve=curve.linear,
            speed=(1.5,2.5),
            speed_curve=curve.out_circ,
            lifetime=1,
            direction_randomness=Vec3(0,360,0),
            rotation_randomness=Vec3(360,360,360),
            spin=Vec3(15) * 20,
            mesh='diamond',
            start_color = (color.white, color.white),
            end_color = (color.light_gray, color.light_gray),
            color_curve=curve.out_expo,
            num_particles=10,
            spawn_type = 'burst',
            spawn_interval=.005,
            bounce=-1,

            name='jump_dust',
            seed=0,
        )
    )

    spawn_gems = (
        # dict(
        #     position=player.position+Vec3(0,.5,0), scale=.5,
        #     start_size = Vec3(1,1.5,1) * .5,
        #     end_size = Vec3(1,1.5,1) * .0,
        #     speed_curve=curve.combine(curve.zero, curve.out_circ, .2),
        #     auto_play=False,
        #     # direction_randomness=Vec3(100,360,0),
        #     # move_directions='up',
        #     mesh='diamond',
        #     # mesh=Cone(4),
        #     size_curve = curve.combine(curve.in_back, curve.linear, .3),
        #     start_color = (color.white),
        #     # end_color = (color.azure, ),
        #     # color_curve=curve.in_expo,
        #     spin=Vec3(200,200,200),
        #     rotation_randomness=Vec3(360),
        #     # spawn_points = [v.xzy for v in Circle(radius=3, resolution=5).vertices],
        #     # num_particles=4,
        #     # spawn_type = 'burst',
        #     num_particles=0,
        #     spawn_points = [v.xzy for v in Circle(radius=.75, resolution=5).vertices][::-1],
        #     # move_directions = [(v.xzy+Vec3.up).normalized() for v in Circle(resolution=5).vertices][::-1],
        #     move_directions='forward',
        #     spawn_type = 'sequential',
        #     speed=5,
        #     lifetime=2,
        #     delay=.1,

        #     spawn_interval=.05,
        #     shader=matcap_shader,
        #     texture='matcap_crystal_small',
        #     unlit=True,
        #     bounce=2,
        #     bounce_curve=curve.combine(curve.out_expo, curve.reverse(curve.linear), .2),

        #     name='spawn_gems',
        #     seed=0,
        # ),
        dict(
            position=player.position+Vec3(0,.5,0), scale=.5,
            start_size = Vec3(1,1.5,1) * .5,
            end_size = Vec3(1,1.5,1) * .2,
            # speed_curve=curve.combine(curve.zero, curve.out_circ, .2),
            mesh='diamond',
            size_curve=curve.in_bounce,
            start_color=(color.white),
            spin=Vec3(200,200,200),
            rotation_randomness=Vec3(360),
            num_particles=0,
            spawn_points = [v.xzy for v in Circle(radius=.75, resolution=5).vertices][::-1],
            move_directions='forward',
            spawn_type = 'random',
            # speed=5,
            lifetime=1,
            delay=.1,
            spawn_interval=.05,
            shader=matcap_shader,
            texture='matcap_dall_e',
            unlit=True,
            bounce=2,
            bounce_curve=curve.out_expo,
            name='spawn_gems',
            seed=0,
        ),

        dict(
            position=player.position+Vec3(0,.5,0), scale=.5,
            speed=1,
            lifetime=.4,
            num_particles=6,
            direction_randomness=Vec3(360,360,360),
            move_directions='up',
            mesh=Cone(3, radius=.3),
            start_size=(1,1.5,1),
            end_size=0,
            size_curve = curve.linear,
            start_color = (color.white, ),
            end_color = (color.azure, color.cyan),
            color_curve=curve.out_expo,
            name='burst', 
            seed=0,
        )
    )
    jump_dust_2 = (
        dict(position=player.position + Vec3(0,.5,0), scale=1,
            start_size = Vec3(.25),
            end_size = Vec3(0),
            size_curve=curve.linear,
            speed=(1.5,2.5),
            speed_curve=curve.out_circ,
            lifetime=1,
            direction_randomness=Vec3(0,360,0),
            rotation_randomness=Vec3(360,360,360),
            spin=Vec3(15) * 20,
            mesh='diamond',
            start_color = (color.white, color.white),
            end_color = (color.light_gray, color.light_gray),
            color_curve=curve.out_expo,
            num_particles=10,
            spawn_type = 'burst',
            spawn_interval=.005,
            bounce=-1,

            name='jump_dust_2',
            seed=0,
        )
    )

    def update():
        h = max((held_keys['gamepad left stick x'], held_keys['d']-held_keys['a']), key=lambda x: abs(x))
        v = max((held_keys['gamepad left stick y'], held_keys['w']-held_keys['s']), key=lambda x: abs(x))
        move_speed = 5
        input_direction = Vec3(h,0,v).normalized()
        input_strength = min(Vec3(h,0,v).length(), 1)
        player.look_at_xz(player.position + input_direction)
        player.position += player.forward * time.dt * move_speed * input_strength
        run_particles.ignore = input_strength < .01


    test_particles = ParticleSystem(
        position=(0,.5,0),
        scale=1,
        start_size=Vec3(.25),
        end_size=Vec3(0),
        size_curve=curve.linear,
        speed=(1.5,2.5),
        speed_curve=curve.out_circ,
        lifetime=1,
        auto_play=False,
        direction_randomness=Vec3(0,360,0),
        rotation_randomness=Vec3(360,360,360),
        spin=Vec3(15) * 20,
        mesh='diamond',
        start_color=(color.white, color.white),
        end_color=(color.light_gray, color.light_gray),
        color_curve=curve.out_expo,
        num_particles=10,
        spawn_type='burst',
        spawn_interval=.005,
        bounce=-1,

        name='test_particles',
        seed=0,
        )

    particles = dict(
        position=player.position + Vec3(0,1,0),
        scale=.5,
        end_size = Vec3(1),
        speed=5,
        lifetime=1,
        direction_randomness=Vec3(0,360,0),
        spin=Vec3(0,15,0) * 10,
        # spin_curve=curve.linear,
        mesh='coin',
        start_color = (color.yellow, color.white),
        # end_color = (color.gold, hsv(40,.9,.9)),
        end_color = (color.gold, hsv(40,.9,.9)),
        color_curve=curve.out_expo,
        num_particles=0,
        spawn_points = [v.xzy for v in Circle(radius=3).vertices][::-1],
        move_directions=[v.xzy.normalized() for v in Circle(radius=3).vertices][::-1],
        spawn_type = 'sequential',
        spawn_interval=.01,

        origin_y=-.5,
        bounce=-2,
        name='gold_particles',
        seed=0,
        auto_play=False,
        auto_destroy=False,
        parent=player,
    )
    ground = Entity(model='plane', scale=8, texture='grass', texture_scale=Vec2(1), color=color.dark_gray)

    from ursina.prefabs.particle_system import ParticleSystemUI
    particle_system_ui = ParticleSystemUI()
    particle_system_ui.render_particle_system_list()


    app.run()
