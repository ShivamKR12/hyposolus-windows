from hyposolus import *
from ursina import Animator
from ursina.shaders import matcap_shader
from hyposolus.third_person_camera import ThirdPersonCamera
from ursina.prefabs.particle_system import ParticleSystem, play_particle_system
from ursina.scripts.property_generator import generate_properties_for_class
from ursina.physics import RigidBody, CapsuleCollider, physics_handler, raycast, PhysicsEntity
physics_handler.gravity = 50

# from ursina.physics import raycast
@generate_properties_for_class()
class ThirdPersonController(PhysicsEntity):
    def __init__(self, **kwargs):
        self.speed = 5
        self.speed_multiplier = 1
        self.speed_multiplier_air = 1.5
        self.input_strength = 0
        self.can_move = True
        self.slerp_graphics_speed = 12  # can be disabled by setting to 0 or False, if you need to override the rotation temporarily
        self.lerp_graphics_position_speed = 50  # can be disabled by setting to 0 or False, if you need to override the rotation temporarily

        self.gliding = False
        self.glide_fall_speed = 3
        super().__init__(model='wireframe_cube', visible_self=False, collider=CapsuleCollider(), mass=1, friction=1, lock_axis=Vec3(0,0,0),lock_rotation=Vec3(1,1,1))

        # self.rb = RigidBody(shape=CapsuleCollider(height=1.5, radius=.3, center=(0,-.5,0)), entity=self, mass=1, kinematic=False, friction=1)
        # self.rb = RigidBody(shape=CapsuleCollider(), entity=self, mass=1, kinematic=False, friction=1)

        # self.rb.setLinearFactor(Vec3(1,1,1))
        # self.rb.lock_rotation = Vec3(1,0,1)
        # self.rb.y = .5


        self.shadow = Entity(loose_parent=self, model='plane', texture='radial_gradient', scale=1, y=.005, color=color.black)
        def shadow_update():
            ray_origin = self.rb.position
            hit_info = raycast(ray_origin, self.down, distance=10)
            self.shadow.visible = hit_info.hit
            if hit_info.point:
                hit_info.distance = distance(ray_origin, hit_info.point)
                self.shadow.position = hit_info.point + (self.up*.01)
                self.shadow.look_at(self.shadow.position + hit_info.normal, Vec3.up)
                self.shadow.scale = lerp(1.5, 0, (hit_info.distance-1)/5)
                self.shadow.alpha = lerp(.7, 0, (hit_info.distance-1)/3)

        self.shadow.update = shadow_update

        camera.z = -13
        camera.fov = 90
        self.camera_controller = ThirdPersonCamera(loose_parent=self, rotation=(25,0,0), rotate_key='rotate_key', ignore_list=[self, ], rotation_smoothing=1.5)
        self.camera_offset = Vec3(0,1.5,0)

        self.traverse_target = scene
        self.ignore_list = [self, ]
        self.prev_position = self.position

        held_keys['rotate_key'] = True      # hack for making the editor camera always rotate
        self.camera_smoothing = Vec3(5,5,5)

        self.rotation_helper = Entity()
        def rotation_helper_update():
            self.rotation_helper.position = self.camera_controller.position
            self.rotation_helper.rotation_y = self.camera_controller.rotation_y
        self.rotation_helper.update = rotation_helper_update

        self.direction_helper = Entity(parent=self.rotation_helper, scale=.1, model='sphere', always_on_top=True, enabled=1)
        self.helper = Entity(parent=self)

        mouse.locked = True
        mouse.visible = False
        self.graphics = Entity(loose_parent=self, model=Cone(8, radius=.4), origin_y=-.5, y=-.5, color=color.hex('#121024'))
        # Entity(model=Cone(3), color=color.green, parent=self)
        # self.graphics = Entity(loose_parent=self, model='cube', color=color.hex('#121024'))
        self.graphics.model.generate_normals(smooth=False)

        self.animator = Animator({
            'run' :  FrameAnimation3d('catboy_run_000', fps=16/2.083, shader=matcap_shader, texture='cyberpunk_catboy', parent=self.graphics),
            'idle' : FrameAnimation3d('catboy_run_000001', shader=matcap_shader, texture='cyberpunk_catboy', parent=self.graphics),
            'jump' : FrameAnimation3d('catboy_run_000001', shader=matcap_shader, texture='cyberpunk_catboy', parent=self.graphics),
        })

        self.height = 2
        self.max_step_height = 1.5
        self.gravity = 1
        self.grounded = False
        self.jump_heights = (3, 5)
        self.jump_up_durations = (.5,.7)
        self.jump_sounds = ('jump_0', )
        self.fall_after = .4 # will interrupt jump up
        self.jumping = False
        self.air_time = 0
        self.max_jumps = 2
        self.jumps_left = self.max_jumps
        self.jump_on_cooldown = False
        self.jump_cooldown = .05

        self.interrupters = set()

        for key, value in kwargs.items():
            setattr(self, key, value)



    def position_getter(self):
        return self.rb.position
    def world_position_getter(self):
        if hasattr(self, 'rb'):
            return self.rb.world_position
        else:
            return super().world_position_getter()
    def forward_getter(self):
        return self.rb.forward
    def x_getter(self):
        return self.rb.x
    def y_getter(self):
        return self.rb.y
    def z_getter(self):
        return self.rb.z
    # def input(self, key):
    #     if key == 'jump':
    #         self.jump()

    #     if key == 'jump' and not self.jumping:
    #         self.gliding = True
    #     elif key == 'jump up':
    #         self.gliding = False

    def input(self, key):
        if key in 'wasd ':
            self.physics_update()

        if key == 'jump':
            self.jump()

        if key == 'jump' and not self.jumping:
            self.gliding = True
        elif key == 'jump up':
            self.gliding = False



    def reset_graphics(self):
        self.graphics.position = self.position
        self.graphics.rotation = self.rotation
        self.camera_controller.position = self.rb.position + self.camera_offset
        self.camera_controller.rotation = Vec3.zero
        self.animator.state = 'idle'


    @every(1/30)
    def physics_update(self):
        h = max((held_keys['gamepad left stick x'], held_keys['d']-held_keys['a']), key=lambda x: abs(x))
        v = max((held_keys['gamepad left stick y'], held_keys['w']-held_keys['s']), key=lambda x: abs(x))
        self.direction = Vec3(h,0,v).normalized()

        self.input_strength = min(Vec3(h,0,v).length(), 1)
        self.animator.state = 'run' if self.grounded and self.input_strength and self.can_move else 'idle'
        limit = 10
        self.friction = 10 if self.direction.length() <.1 or not self.can_move else .5

        if self.input_strength and self.can_move:
            self.direction_helper.position = self.direction * 3
            self.helper.look_at_2d(self.direction_helper.world_position, 'y')

            vel = self.velocity
            xz_vel = (self.helper.forward * 100 * self.input_strength).xz
            speed = xz_vel.length()
            if speed > limit:
                xz_vel.normalize()
                xz_vel *= limit
            vel.x = xz_vel.x
            vel.z = xz_vel.y
            self.velocity = vel

        prev_grounded = self.grounded
        # grounded_ray = raycast(self.rb.position+(Vec3.up*.1), Vec3.down, distance=.2, debug=True)
        grounded_ray = raycast(self.position+(Vec3.down*.9), Vec3.down, distance=.2)
        self.grounded = grounded_ray.hit
        # print(self.grounded)
        self.graphics.color = color.green if self.grounded else color.azure

        if not self.grounded:   # prevent sticking to walls
            self.friction = 0
        else:
            self.jumps_left = self.max_jumps

        if not prev_grounded and self.grounded:
            self.land(grounded_ray.world_normal)


    def update(self):
        self.camera_controller.ignore = not mouse.locked

        self.camera_controller.x = lerp_exponential_decay(self.camera_controller.x, self.x + self.camera_offset.x, time.dt*self.camera_smoothing.x)
        self.graphics.rotation_x = lerp_exponential_decay(self.graphics.rotation_x, self.input_strength * 25, time.dt*8)  # tilt in direction you're moving
        self.camera_controller.z = lerp_exponential_decay(self.camera_controller.z, self.z + self.camera_offset.z, time.dt*self.camera_smoothing.z)
        self.camera_controller.y = lerp_exponential_decay(self.camera_controller.y, self.y + self.camera_offset.y, time.dt*self.camera_smoothing.y)
        # self.camera_controller.rotation_y += (held_keys['e'] - held_keys['q']) * time.dt * 35

        if self.slerp_graphics_speed:
            self.graphics.quaternion = slerp_exponential_decay(self.graphics.quaternion, self.helper.quaternion, time.dt*self.slerp_graphics_speed)
        if self.lerp_graphics_position_speed:
            self.graphics.position = lerp_exponential_decay(self.graphics.position, self.rb.position+Vec3(0,-1,0), time.dt*self.lerp_graphics_position_speed)
        else:
            self.graphics.position = self.position


    def fall(self, ray_distance):
        # print('fall')
        # self.grounded = False
        if not self.gliding:
            self.y -= min(self.air_time, ray_distance-.05) * time.dt * 100
            self.air_time += time.dt * .25 * self.gravity
        else:   # glide
            self.y -= time.dt * self.glide_fall_speed



    def jump(self):
        print('jjjjjjjjjjjjjjjjjj', self.jump_on_cooldown, self.jumps_left)
        if (not self.grounded and self.jumps_left <= 0) or self.jump_on_cooldown or not self.can_move:
            return

        self.velocity = Vec3.zero
        self.apply_impulse(Vec3.up * 18)

        play_particle_system('jump', position=self.position)

        jump_index = self.max_jumps - self.jumps_left
        self.jumps_left -= 1
        self.jumping = True
        # self.grounded = False
        self.jump_on_cooldown = True
        invoke(setattr, self, 'jump_on_cooldown', False, delay=self.jump_cooldown)
        Audio(random.choice(self.jump_sounds), volume=random.uniform(.3,.4), pitch=random.uniform(.9,1.1))



    def land(self, world_normal):
        print('land')
        self.jumps_left = self.max_jumps
        # self.grounded = True

        play_particle_system('landing_dust', position=self.position)
        Audio('land', pitch=random.uniform(.5,.6), volume=.2)


    def stop_movement(self, source, duration=0):
        self.graphics.color = color.black
        self.can_move = False
        # self.ignore = True
        self.interrupters.add(source)

        if duration:
            invoke(self.try_resume_movement, source, delay=duration)


    def try_resume_movement(self, source):
        self.interrupters.discard(source)
        if not self.interrupters:
            self.can_move = True
            self.ignore = False


if __name__ == '__main__':
    from ursina.physics import PhysicsEntity, physics_handler
    app = Ursina(vsync=False)
    input_handler.bind('space', 'jump')
    ground = PhysicsEntity(model='plane', scale=10, collider='box', name='ground', color=color.gray)
    ground = PhysicsEntity(model='plane', collider='box', scale=10, z=10, rotation_x=-30, y=2, color=color.gray, name='ground')
    player = ThirdPersonController(max_jumps=2, y=2)

    def input(key):
        print(key)
        if key == 'f':
            mouse.locked = False
        elif key == 'f up':
            mouse.locked = True

        if key == 'tab':
            player.enabled = not player.enabled

        if key == 'l':
            player.can_move = not player.can_move


    physics_handler.show_debug = True
    # physics_handler.gravity = 0

    app.run()
