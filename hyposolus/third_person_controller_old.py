from hyposolus import *
from ursina import Animator
from ursina.shaders import matcap_shader
from hyposolus.third_person_camera import ThirdPersonCamera
from ursina.prefabs.particle_system import play_particle_system
from ursina.scripts.property_generator import generate_properties_for_class
from ursina.physics import raycast, PhysicsEntity
physics_update_interval = 1/50
@generate_properties_for_class()
class ThirdPersonController(Entity):
    def __init__(self, **kwargs):
        self.speed = 5
        self.speed_multiplier = 1
        self.speed_multiplier_air = 1.5
        self.velocity = Vec3(0,0,0)
        self.current_speed = 0
        self.input_strength = 0
        self.can_move = True
        self.slerp_graphics_speed = 12
        self.lerp_graphics_position_speed = 15
        self.prev_land_timestamp = 0
        self.gliding = False
        self.glide_fall_speed = 3
        super().__init__(model='wireframe_cube', visible_self=False)

        self.shadow = Entity(loose_parent=self, model='plane', texture='radial_gradient', scale=1, y=.001, color=color.black, shader=unlit_shader)
        def shadow_update():
            hit_info = raycast(self.graphics.position+(Vec3.up), self.down, distance=10, ignore=(self,))
            self.shadow.visible = hit_info.hit
            if hit_info.hit:
                self.shadow.position = hit_info.world_point + (self.up*.001)
                self.shadow.look_at(self.shadow.position + hit_info.world_normal, Vec3.up)
                self.shadow.scale = lerp(1.5, 0, (hit_info.distance-1)/5)
                self.shadow.alpha = lerp(.9, 0, (hit_info.distance-1)/3)
        self.shadow.update = shadow_update

        camera.z = -13
        camera.fov = 90
        self.camera_controller = ThirdPersonCamera(loose_parent=self, rotation=(25,0,0), rotate_key='rotate_key', ignore_list=[self, ], rotation_smoothing=1.5)
        self.camera_offset = Vec3(0,1.5,0)

        self.traverse_target = scene
        self.ignore_list = [self, ]
        self.prev_position = self.position

        held_keys['rotate_key'] = True
        self.camera_smoothing = Vec3(5,5,5)

        self.rotation_helper = Entity()
        def rotation_helper_update():
            self.rotation_helper.position = self.camera_controller.position
            self.rotation_helper.rotation_y = self.camera_controller.rotation_y
        self.rotation_helper.update = rotation_helper_update

        self.direction_helper = Entity(parent=self.rotation_helper, scale=.1, model='wireframe_cube', always_on_top=True, enabled=1)
        mouse.locked = True
        mouse.visible = False
        self.graphics = Entity(loose_parent=self, model=Cone(8, radius=.4), origin_y=-.5, color=color.hex('#121024'))
        # self.graphics.model.generate_normals(smooth=False)

        self.animator = Animator({
            'run' :  FrameAnimation3d('catboy_run_000', fps=16/2.083, shader=matcap_shader, texture='cyberpunk_catboy', parent=self.graphics),
            'idle' : FrameAnimation3d('catboy_run_000001', shader=matcap_shader, texture='cyberpunk_catboy', parent=self.graphics),
            'jump' : FrameAnimation3d('catboy_run_000001', shader=matcap_shader, texture='cyberpunk_catboy', parent=self.graphics),
        })

        self.height = 2
        self.max_step_height = 1.5
        self.collision_radius = .75
        self.gravity = 1
        self.grounded = False
        self.jump_heights = (3.5, 5.5)
        self.jump_up_durations = (.5,.7)
        self.jump_sounds = ('jump_silent', )
        self.fall_after = .4
        self.jumping = False
        self.air_time = 0
        self.max_jumps = 2
        self.jumps_left = self.max_jumps
        self.jump_on_cooldown = False
        self.jump_cooldown = .05
        self.interrupters = set()

        for key, value in kwargs.items():
            setattr(self, key, value)


    def input(self, key):
        if key in ('jump', 'w', 'a', 's', 'd'):
            self.physics_update()   # force physics_update on input to make it feel more responsive

        if key == 'jump':
            self.jump()
        if key == 'jump' and not self.jumping:
            self.gliding = True
        elif key == 'jump up':
            self.gliding = False


    @every(physics_update_interval)
    def physics_update(self):
        # mouse.velocity = [clamp(e, -self.max_mouse_vel,self.max_mouse_vel) for e in mouse.velocity]
        # mouse.right = True
        h = max((held_keys['gamepad left stick x'], held_keys['d']-held_keys['a']), key=lambda x: abs(x))
        v = max((held_keys['gamepad left stick y'], held_keys['w']-held_keys['s']), key=lambda x: abs(x))
        self.direction = Vec3(h,0,v).normalized()
        self.input_strength = min(Vec3(h,0,v).length(), 1) * self.can_move

        ray = raycast(self.position+Vec3(0,self.collision_radius,0), self.forward, traverse_target=self.traverse_target, ignore=self.ignore_list, distance=.5)
        if self.input_strength and not ray.hit:
            self.velocity = self.forward * physics_update_interval * self.speed * self.input_strength * self.speed_multiplier * (1 if self.grounded else self.speed_multiplier_air)

            # avoid walls
            if raycast(self.position+Vec3(-.0,1,0), Vec3(1,0,0), distance=self.collision_radius, traverse_target=self.traverse_target, ignore=self.ignore_list).hit:
                self.velocity[0] = min(self.velocity[0], 0)
            if raycast(self.position+Vec3(-.0,1,0), Vec3(-1,0,0), distance=self.collision_radius, traverse_target=self.traverse_target, ignore=self.ignore_list).hit:
                self.velocity[0] = max(self.velocity[0], 0)
            if raycast(self.position+Vec3(-.0,1,0), Vec3(0,0,1), distance=self.collision_radius, traverse_target=self.traverse_target, ignore=self.ignore_list).hit:
                self.velocity[2] = min(self.velocity[2], 0)
            if raycast(self.position+Vec3(-.0,1,0), Vec3(0,0,-1), distance=self.collision_radius, traverse_target=self.traverse_target, ignore=self.ignore_list).hit:
                self.velocity[2] = max(self.velocity[2], 0)

            self.position += self.velocity
            self.current_speed = self.velocity.length()

        if self.grounded:
            if self.input_strength and self.can_move:
                self.direction_helper.position = self.direction * 3 * self.speed_multiplier
                self.look_at_2d(self.direction_helper.world_position, 'y')

                self.animator.state = 'run'
            elif self.can_move:
                self.animator.state = 'idle'
        else: # in_air
            self.animator.state = 'jump'
            self.direction_helper.position = self.direction * 3
            self.look_at_2d(self.direction_helper.world_position, 'y')


        if self.gravity:
            # gravity
            ray = raycast(self.world_position+(0,self.height,0), self.down, distance=20, ignore=self.ignore_list)

            if ray.hit:
                y_diff = ray.world_point.y - self.y
                if y_diff < -.1:
                    self.fall(ray.distance)

                elif y_diff < 0 or ray.distance < self.height+.1: # walk down / snap to ground from fall
                    # print('walk down')
                    self.y = ray.world_point[1]
                    if not self.grounded:
                        self.land(ray.world_normal)
                    self.grounded = True

                elif y_diff < self.max_step_height and ray.normal.y > .7:     # walk up slope if it's not a wall and that the point is not too far up
                    # print('walk up')
                    self.y = ray.world_point[1]

                # slide off almost vertical walls
                if ray.normal.y < .5:
                    slide_dir = -ray.normal.cross(Vec3.up).cross(ray.normal)
                    self.position += slide_dir.normalized() * physics_update_interval * self.speed
                    self.grounded = False

            else:
                # if not on ground and not on way up in jump, fall
                self.fall(ray.distance)


    def update(self):
        self.camera_controller.ignore = not mouse.locked
        self.camera_controller.x = lerp_exponential_decay(self.camera_controller.x, self.x + self.camera_offset.x, time.dt*self.camera_smoothing.x)
        self.graphics.rotation_x = lerp_exponential_decay(self.graphics.rotation_x, self.input_strength * 25, time.dt*8)
        self.camera_controller.z = lerp_exponential_decay(self.camera_controller.z, self.z + self.camera_offset.z, time.dt*self.camera_smoothing.z)
        self.camera_controller.y = lerp_exponential_decay(self.camera_controller.y, self.y + self.camera_offset.y, time.dt*self.camera_smoothing.y)
        if self.slerp_graphics_speed:
            self.graphics.quaternion = slerp_exponential_decay(self.graphics.quaternion, self.quaternion, time.dt*self.slerp_graphics_speed)
        if self.lerp_graphics_position_speed:
            self.graphics.position = lerp_exponential_decay(self.graphics.position, self.position, time.dt*self.lerp_graphics_position_speed)
        else:
            self.graphics.position = self.position


    def fall(self, ray_distance):
        self.grounded = False
        if not self.gliding:
            self.y -= min(self.air_time, ray_distance-.05) * physics_update_interval * 100
            self.air_time += physics_update_interval * .25 * self.gravity
        else:
            self.y -= physics_update_interval * self.glide_fall_speed


    def jump(self):
        if (not self.grounded and self.jumps_left <= 0) or self.jump_on_cooldown:
            return
        if hasattr(self, '_start_fall_sequence') and self._start_fall_sequence:
            self._start_fall_sequence.kill()
        if hasattr(self, 'y_animator'):
            self.y_animator.kill()

        play_particle_system('jump', position=self.position)
        jump_index = self.max_jumps - self.jumps_left
        self.jumps_left -= 1
        self.jumping = True
        self.grounded = False
        ceiling_check = raycast(self.position+(Vec3.up*self.height), Vec3.up, distance=self.jump_heights[jump_index], ignore=self.ignore_list)
        jump_height = ceiling_check.distance-2 if ceiling_check.hit else self.jump_heights[jump_index]
        self.y += .11
        self.animate_y(self.y+jump_height-.11, duration=self.jump_up_durations[jump_index], resolution=int(1/time.dt), curve=curve.out_expo)
        self._start_fall_sequence = invoke(self.start_fall, delay=self.fall_after)
        self.jump_on_cooldown = True
        invoke(setattr, self, 'jump_on_cooldown', False, delay=self.jump_cooldown)
        Audio(random.choice(self.jump_sounds), volume=random.uniform(.2,.3), pitch=random.uniform(.9,1.1))


    def start_fall(self):
        if hasattr(self, 'y_animator'):
            self.y_animator.pause()
        self.jumping = False


    def land(self, world_normal):
        self.air_time = 0
        self.jumps_left = self.max_jumps
        self.grounded = True
        if time.time() - self.prev_land_timestamp > .2:
            self.prev_land_timestamp = time.time()
            play_particle_system('landing_dust', position=self.position)
            Audio('land', pitch=random.uniform(.5,.6), volume=.2)


    def stop_movement(self, source, duration=0):
        self.can_move = False
        self.ignore = True
        self.interrupters.add(source)
        if duration:
            invoke(self.try_resume_movement, source, delay=duration)

    def reset_graphics(self):
        self.graphics.position = self.position
        self.graphics.quaternion = self.quaternion
        self.camera_controller.position = self.position + self.camera_offset
        self.camera_controller.rotation = Vec3.zero
        self.animator.state = 'idle'


    def try_resume_movement(self, source):
        self.interrupters.discard(source)
        if not self.interrupters:
            self.can_move = True
            self.ignore = False


if __name__ == '__main__':
    app = Ursina(vsync=False)
    input_handler.bind('space', 'jump')
    ground = PhysicsEntity(model='plane', scale=10, collider='box', name='ground', color=color.gray)
    PhysicsEntity(model='plane', scale=10, collider='box', z=10, rotation_x=-30, y=2, color=color.gray, name='ground')
    player = ThirdPersonController(max_jumps=2, y=2)
    def input(key):
        if key == 'f':
            mouse.locked = False
        elif key == 'f up':
            mouse.locked = True
        if key == 'tab':
            player.enabled = not player.enabled
    app.run()
