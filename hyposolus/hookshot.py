from hyposolus.common import *
from hyposolus.matcap_with_shadows_shader import matcap_shader
from ursina.prefabs.particle_system import ParticleSystem
from ursina.physics import PhysicsEntity


class HookshotTarget(PhysicsEntity):
    instances = []
    defaults = dict(rotation_x=180, collider='mesh', color=color.white, shader=matcap_shader, texture='matcap_crystal_small')

    def __init__(self, **kwargs):
        super().__init__(model=copy(effect_primitives['pyramid']), **(__class__.defaults | kwargs))
        __class__.instances.append(self)
        self.ui_icon = Entity(parent=camera.ui, loose_parent=self, model='quad', texture='circle_hollow', color=color.pink, alpha=.5, scale=.1, enabled=False)

    def update(self):
        self.rotation_y += time.dt * -100 * .001


class Hookshot:
    def __init__(self, **kwargs):

        self.closest_target = None
        self.range = 40
        self.hookshot_start_sounds = ('jump_0', 'jump_1', 'jump_2', 'jump_3')

        for key ,value in kwargs.items():
            setattr(self, key, value)

    def update(self):
        # for e in HookshotTarget.instances:
        #     print('----', e.screen_position, Vec2.zero())
        distances = [(distance_2d(Vec2.zero, e.screen_position.xy), e) for e in HookshotTarget.instances]
        distances.sort(key=lambda x: x[0])
        self.closest_target = None
        # print(distances)
        [target.ui_icon.disable() for target in HookshotTarget.instances]

        for distance_to_screen_center, target in distances:
            world_distance = distance(self.entity, target)

            if distance_to_screen_center < .2 and world_distance <= self.range:
                if not self.closest_target:
                    self.closest_target = target
                    # target.color = hsv(220,1,1)
                    target.ui_icon.enabled = True
                    target.ui_icon.position = target.screen_position

            # elif world_distance <= self.range:  # in range, but not center of screen
            #     target.scale = 1
            #     # target.color = hsv(250,1,1)

            # else:   # out of range
            #     # target.color = hsv(280,1,1)
            #     target.scale = .5


    def input(self, key):
        if key == 'hookshot' and self.closest_target:
            DURATION = .3
            landing_pos = self.closest_target.world_position + Vec3.up
            PLAYER.gravity = 0
            PLAYER.stop_movement(source=self, duration=DURATION)
            PLAYER.animate_position(landing_pos, duration=DURATION, curve=curve.linear)
            PLAYER.look_at_xz(self.closest_target.position)
            org_slerp_speed = PLAYER.slerp_graphics_speed
            PLAYER.slerp_graphics_speed = 0
            PLAYER.graphics.look_at(landing_pos, Vec3.up)
            invoke(setattr, PLAYER, 'slerp_graphics_speed', org_slerp_speed, delay=DURATION)

            Audio(random.choice(self.hookshot_start_sounds), pitch=.75)
            # invoke(setattr, player.)

            if not hasattr(PLAYER, 'hookshot_particle_system_parent'):
                PLAYER.hookshot_particle_system_parent = Entity(parent=PLAYER)
                # ParticleSystem(parent=PLAYER.hookshot_particle_system_parent, position=Vec3.right)
                for e in (
                    (Vec3.right, color.violet, color.red),
                    (Vec3.left, color.gold, color.orange),
                    ):
                    pos, start_col, end_col = e
                    ParticleSystem(parent=PLAYER.hookshot_particle_system_parent, position=pos,
                        mesh='icosphere',
                        world_space=True,
                        loop_every=1/120,
                        start_size=.2,
                        forward_axis='up',
                        speed=2,
                        start_color=start_col,
                        end_color = end_col,
                        end_size=0,)
            PLAYER.hookshot_particle_system_parent.look_at(landing_pos)
            PLAYER.hookshot_particle_system_parent.animate_rotation_z(360*DURATION*3, duration=DURATION, curve=curve.linear)
            PLAYER.hookshot_particle_system_parent.enabled = True

            @after(DURATION)
            def _():
                PLAYER.air_time = 0
                PLAYER.try_resume_movement(source=self)
                PLAYER.animate('gravity', 1, duration=1, curve=curve.linear)
                PLAYER.hookshot_particle_system_parent.enabled = False
                Audio(random.choice(self.hookshot_start_sounds), pitch=1.75, volume=.25)



if __name__ == '__main__':
    app = Ursina()

    from player import Player
    player = Player()
    PhysicsEntity(model='plane', scale=100, collider='box', texture='grass')

    HookshotTarget(position=(10,20,40))
    HookshotTarget(position=(0,20,40))
    HookshotTarget(position=(-10,10,40))
    HookshotTarget(position=(-20,30,30))
    player.add_script(Hookshot())
    # apply_rebinds()
    Sky(texture='stars')
    # music_system.play('north_star.mp3')
    from ursina.physics import physics_handler
    physics_handler.show_debug = True
    app.run()
