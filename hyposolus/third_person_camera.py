from ursina import *
from ursina.physics import raycast

class ThirdPersonCamera(Entity):

    def __init__(self, **kwargs):
        super().__init__(name='ThirdPersonCamera', eternal=False)

        self.rotation_speed = 200
        self.zoom_speed = 1.25
        self.zoom_lerp_speed = 8
        self.ignore_scroll_on_ui = True

        self.smoothing_helper = Entity(add_to_scene_entities=False)
        self.rotation_smoothing = 4
        self.look_at = self.smoothing_helper.look_at
        self.look_at_2d = self.smoothing_helper.look_at_2d
        self.rotate_key = 'right mouse'

        self.perspective_fov = camera.fov
        self.target_z = camera.z
        self.ignore_list = []

        for key, value in kwargs.items():
            setattr(self, key, value)

    def on_enable(self):
        camera.parent = self
        camera.position = Vec3(0,0,-20)
        camera.rotation = Vec3.zero
        mouse.locked = True
        self.original_fov = camera.fov

    def on_destroy(self):
        destroy(self.smoothing_helper)


    def input(self, key):
        combined_key = ''.join(e+'+' for e in ('control', 'shift', 'alt') if held_keys[e] and not e == key) + key
        if key == 'scroll up':
            if self.ignore_scroll_on_ui and mouse.hovered_entity and mouse.hovered_entity.has_ancestor(camera.ui):
                return
            target_position = self.world_position
            self.target_z += self.zoom_speed * (abs(self.target_z)*.1)

        elif key == 'scroll down':
            if self.ignore_scroll_on_ui and mouse.hovered_entity and mouse.hovered_entity.has_ancestor(camera.ui):
                return

            # camera.world_position += camera.back * self.zoom_speed * 100 * time.dt * (abs(camera.z)*.1)
            self.target_z -= self.zoom_speed * (abs(self.target_z)*.1)

        elif combined_key == 'control++':
            camera.fov += 5
        elif combined_key == 'control+-':
            camera.fov -= 5
        elif combined_key == 'control+0':
            camera.fov = self.original_fov


    def update(self):
        self.smoothing_helper.world_position = self.world_position

        if held_keys['gamepad right stick y'] or held_keys['gamepad right stick x']:
            self.smoothing_helper.rotation_x -= held_keys['gamepad right stick y'] * self.rotation_speed / 100
            self.smoothing_helper.rotation_y += held_keys['gamepad right stick x'] * self.rotation_speed / 100

        elif held_keys[self.rotate_key]:
            self.smoothing_helper.rotation_x -= mouse.velocity[1] * self.rotation_speed

            self.smoothing_helper.rotation_y += mouse.velocity[0] * self.rotation_speed

        if held_keys[self.rotate_key] and held_keys['rotate camera right'] or held_keys['rotate camera left'] or held_keys['rotate camera upwards'] or held_keys['rotate camera down']:
            self.smoothing_helper.rotation_x += (held_keys['rotate camera upwards'] - held_keys['rotate camera down']) * self.rotation_speed / 100
            self.smoothing_helper.rotation_y += (held_keys['rotate camera right'] - held_keys['rotate camera left']) * self.rotation_speed / 100





        back_ray = raycast(self.smoothing_helper.world_position, self.smoothing_helper.back, distance=1000, ignore=self.ignore_list, debug=False)
        # print('bbb', self.target_z, -back_ray.distance, back_ray.entity)
        self.target_z = clamp(self.target_z, -32, -2)
        back_dist = clamp(back_ray.distance-1, 0, 100)
        tar_z = max(self.target_z, -back_dist)
        camera.z = lerp_exponential_decay(camera.z, tar_z, time.dt*self.zoom_lerp_speed)

        if self.rotation_smoothing == 0:
            self.rotation = self.smoothing_helper.rotation
        else:
            self.quaternion = slerp_exponential_decay(self.quaternion, self.smoothing_helper.quaternion, time.dt*self.rotation_smoothing)
            camera.world_rotation_z = 0


    def __setattr__(self, name, value):
        super().__setattr__(name, value)
        if hasattr(self, 'smoothing_helper') and name in ('rotation', 'rotation_x', 'rotation_y', 'rotation_z'):
            setattr(self.smoothing_helper, name, value)



if __name__ == '__main__':
    # window.vsync = False
    from hyposolus import *
    app = Ursina(vsync=False, use_ingame_console=False)
    '''
    Simple camera for debugging.
    Hold right click and move the mouse to rotate around point.
    '''

    e = Entity(model=load_model('cube', use_deepcopy=True), color=color.white)
    e.model.colorize()

    # from ursina.shaders import lit_with_shadows_shader
    # Entity.default_shader = lit_with_shadows_shader
    # ground = Entity(model='plane', scale=(32,32,1), texture='white_cube', texture_scale=(32,32), collider='box')
    # box = Entity(model='cube', collider='box', texture='white_cube', scale=(10,2,2), position=(2,1,5), color=color.light_gray)

    # b = Button(position=window.top_left, scale=.05)
    ec = ThirdPersonCamera(y=.5)

    Entity(model='cube', collider='box', scale=3, color=color.black, z=-10)
    Entity(model='plane', collider='box', scale=100, texture='grass', y=-1)
    # rotation_info = Text(position=window.top_left)

    # def update():
    #     rotation_info.text = str(int(ec.rotation_y)) + '\n' + str(int(ec.rotation_x))
    #
    # from ursina import DirectionalLight
    # sun = DirectionalLight(shadow_map_resolution=(2048,2048))
    # sun.look_at(Vec3(-2,-1,-1))
    # sun.update_bounds()
    # sky = Sky()

    app.run()
