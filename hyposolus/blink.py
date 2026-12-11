from hyposolus.common import *
from ursina import generate_properties_for_class
from ursina import SmoothFollow

@generate_properties_for_class()
class Blink:
    def on_script_added(self):
        self.blink_distance = 8
        self.blink_duration = .05
        self.cooldown = .2
        self.max_blinks = 3
        self.blinks_left = self.max_blinks
        self.recharge_interval = 2
        self.is_on_cooldown = False
        # self.entity.animator.animations['blink'] = Entity(parent=PLAYER.graphics, model='sphere', shader=portal_shader, texture='stars', y=1, enabled=False)


        # following stars
        triangle = Entity(model=Circle(3), parent=self.entity, position=Vec3(0,1.25,-.35), wireframe=True, visible_self=False)
        triangle.animate_rotation_z(360, duration=10, curve=curve.linear, loop=True)
        self.stars = []
        for pos, scale, speed in zip(
            # (Vec3(-.3,1.5,-.05), Vec3(.3,1,-.2), Vec3(0,0,0)),
            triangle.model.vertices,
            [e*.6 for e in (Vec3(.1,.2,.1), Vec3(.1,.2,.1), Vec3(.1,.2,.1))],
            (16, 8, 4)
            ,
            strict=True):
            target = Entity(parent=triangle, position=pos)
            star_parent = Entity(loose_parent=triangle, position=pos, )
            self.stars.append(star_parent)
            star = Entity(parent=star_parent, model='diamond', scale=scale*Vec3(1,.5,1)*3.5, shader=matcap_shader, texture='matcap_temporal_crystal', color=color.hex('#ffffff'))
            star.set_shader_input('matcap_texture', 'matcap_star_white')
            star.animate_rotation_y(360, duration=speed*2, curve=curve.linear, loop=True)
            # Entity(parent=star, model='quad', texture='radial_gradient', billboard=True, alpha=.3, world_scale=.25, color=color.hex("#D58FBD"))
            star_parent.add_script(SmoothFollow(target=target, speed=speed))

        self.recharge() # loops


    def max_blinks_setter(self, value):
        self._max_blinks = value
        print('set max_blinks:', value)
        if hasattr(self, 'ui_parent'):
            print('destroy ui patrent')
            [e.enable() for e in self.ui_parent.children]
            destroy(self.ui_parent)
        self.ui_parent = Entity(loose_parent=self.entity, parent=camera.ui, position=Vec2(.4,-.48), scale=.01)
        for i in range(self.max_blinks):
            Entity(parent=self.ui_parent, model='quad', texture='circle', color=color.light_gray, unlit=True)
        grid_layout(self.ui_parent.children, origin=(0,-.5), spacing=Vec2(.2,0))


    def input(self, key):
        # print('key:', key)
        if key == 'blink' and ((not self.is_on_cooldown and self.blinks_left) or application.development_mode and held_keys['control']):
            print('blink!!')
            self.is_on_cooldown = True
            blink_distance_check = raycast(self.entity.position+Vec3(0,.5,0), distance=self.blink_distance, direction=self.entity.forward, ignore=PLAYER.ignore_list)
            if not blink_distance_check.hit:
                blink_dist = self.blink_distance
            elif blink_distance_check.distance < .5:
                return
            else:
               blink_dist = blink_distance_check.distance - .5

            # print('----', .1)
            # PLAYER.lerp_graphics_position_speed
            PLAYER.stop_movement(self, self.blink_duration)
            PLAYER.animator.state = 'blink'
            Audio('blink_2', pitch=random.uniform(1,1.1), volume=.3)
            # PLAYER.camera_smoothing *= .2
            # @after(.5)
            # def _():
            #     PLAYER.camera_smoothing /= .2

            # @after(blink_distance_check*.1):
            # def _reset_animation():
            #     PLAYER.animator.state=

            @after(self.cooldown)
            def _():
                self.is_on_cooldown = False

            self.blinks_left -= 1
            self.blinks_left = max(self.blinks_left, 0)
            self.update_blink_ui()

            blink_particles = play_particle_system('blink_particles', position=self.entity.position+Vec3(0,1,0))
            blink_particles.look_at_xz(blink_particles.position+self.entity.forward)

            # do blink
            t = (blink_dist / self.blink_distance)
            print(t)
            # self.entity.animate_position(self.entity.position + (self.entity.forward * blink_dist), duration=self.blink_duration * (blink_dist / self.blink_distance))
            self.entity.position = self.entity.position + (self.entity.forward * blink_dist)
            # self.entity.position += self.entity.forward * blink_dist

            # particle_instance = duplicate(self.particle_effect, enabled=True, world_position=self.entity.world_position, origin_z=.5)
            # particle_instance.look_at(self.entity.world_position + self.entity.forward)
            # particle_instance.fade_out(duration=.5)
            # destroy(particle_instance, delay=.5)

    def recharge(self):
        if self.blinks_left < self.max_blinks:
            # print('R¤ECHARGE§')
            self.blinks_left += 1
            # particle = Entity(model='sphere', position=self.entity.position, scale=2)
            # particle.animate_scale(.01, duration=.1, curve=curve.linear)
            # particle.fade_out(duration=.1)
            # destroy(particle, delay=.1)

        self.update_blink_ui()
        invoke(self.recharge, delay=self.recharge_interval)


    def update_blink_ui(self):
        # pass
        # [e.disable() for e in self.ui_parent.children]
        # for i in range(self.blinks_left):
        #     self.ui_parent.children[i].enabled = True

        for i, e in enumerate(self.stars):
            e.enabled = i < self.blinks_left



if __name__ == '__main__':
    app = Ursina()
    from ursina.physics import PhysicsEntity
    input_handler.bind('right mouse down', 'blink')
    input_handler.bind('gamepad right shoulder', 'blink')
    # from player import Player
    PhysicsEntity(model='plane', scale=32, collider='box', texture='grass')
    from player import Player
    player = Player()
    # blink = player.add_script(Blink())

    def input(key):
        if key == '+':
            blink.max_blinks += 1

    # EditorCamera()
    app.run()
