import random
import math
from ursina.prefabs.gradient_editor import GradientEditor
from ursina import Entity, sample_gradient, Sky, scene, Vec2, Vec3, color, grid_layout, input_handler, camera, Mesh, load_model, destroy, time, application
from ursina.scripts.singleton_decorator import singleton
from ursina.shaders.unlit_shader import unlit_shader

def generate_hemisphere_points(radius, density, randomness=0.0, y_limit=1):
    points = []
    offset = 2.0 / density
    increment = math.pi * (3.0 - math.sqrt(5.0))  # Fibonacci increment

    for i in range(density):
        y = i * offset - 1 + (offset / 2)
        r = math.sqrt(1 - y * y)

        phi = i * increment

        x = math.cos(phi) * r
        z = math.sin(phi) * r

        # Scale to the desired radius
        x *= radius
        y *= radius
        z *= radius

        # Add randomness
        x += random.uniform(-randomness, randomness)
        y += random.uniform(-randomness, randomness)
        z += random.uniform(-randomness, randomness)

        # Rotate by -90 degrees around the x-axis to match Ursina's coordinate system
        rotated_x = x
        rotated_y = z
        rotated_z = -y

        if rotated_y < y_limit:
            points.append(Vec3(rotated_x, rotated_y, rotated_z))

    return points

@singleton
class SkyGenerator(Entity):
    def __init__(self, generate_on_init=True, show_ui=False, **kwargs):
        super().__init__(**kwargs)
        self.sky = Sky(texture='cloud_test_fill')
        Sky.instances.append(self) # to make sure it doesn't get included when calculating shadow bounds for DirecitonalLight

        self.cloud_parent = Entity(parent=self, y=500)
        self.seed = 0
        # random.seed(0)
        # self.cloud_plane_1 = Entity(parent=self.cloud_parent, model='plane', double_sided=True, scale=10000, texture_scale=Vec2(2), texture='perlin_noise', rotation_y=45, alpha=.5)
        # self.cloud_plane_2 = Entity(parent=self.cloud_parent, model='plane', double_sided=True, scale=10000, texture_scale=Vec2(2), texture='perlin_noise', y=10, alpha=.5, texture_offset=Vec2(random.random(), random.random()))
        # self.sky_dome_verts = tuple(set(self.sky.model.vertices))
        # self.sky_dome_verts = generate_hemisphere_points(.5, density=100, randomness=0)
        self.blob_parent = Entity(parent=self, model=None, scale=1_000)
        Sky.instances.append(self.blob_parent)
        camera.clip_plane_far = 10000
        # self.blob_parent.add_script(SmoothFollow(target=camera, speed=100))
        self.gradient_editor = GradientEditor(position=(-.5,0), enabled=show_ui)
        self.gradient_editor.on_value_changed = self.generate
        if generate_on_init:
            self.generate()

    def generate_meshes(self, seed) -> list[Mesh]:
        cached_mesh = load_model(f'sky_generator_sky_seed{seed}', application.models_compressed_folder)
        if cached_mesh:
            print('load cahcjed sky mesh')
            return [load_model(f'sky_generator_sky_seed{seed}_{i}', application.models_compressed_folder, use_deepcopy=True) for i in range(3)]

        # random.seed(seed)
        gradient = self.gradient_editor.gradient
        # sky_dome = Sky(parent=combine_parent)
        parts = []

        for i, (point_layer, scale) in enumerate((
            (generate_hemisphere_points(.75, density=120, randomness=.1, y_limit=.6), .5),
            (generate_hemisphere_points(.6, density=50, randomness=.1, y_limit=.3), .2*1.5),
            (generate_hemisphere_points(.5, density=50, randomness=.1, y_limit=.3), .25),
        )):

            # combine_parent = Entity()
            cloud_layer_parent = Entity(model=None, scale=5_000, shader=unlit_shader)

            for point in point_layer:

                # if random.random() < .05:
                #     continue
                if point.y < -.1:
                    continue

                # textures = ('cloud_test_0','cloud_test_1','cloud_test_2')
                # tex = random.choice(textures)
                # tex = textures[i]
                plane = Entity(parent=cloud_layer_parent, model='quad', scale=scale, color=color.white, position=point)
                if i == 0:
                    plane.rotation_z = random.random() * 360

                plane.color = sample_gradient(gradient, abs(point.y)).tint(.1)

                plane.look_at(Vec3.zero, Vec3.back)
                plane.rotation_z = 0
                plane.world_parent = cloud_layer_parent

            parts.append(cloud_layer_parent.combine())
            destroy(cloud_layer_parent)

        return parts


    def generate(self):
        print('generating sky...')
        max_v_y = max(v.y for v in self.sky.model.vertices)
        gradient = self.gradient_editor.gradient
        scene.fog_color = gradient[0]
        self.sky.model.colors = [sample_gradient(gradient, clamp(abs(v.y*32),0,32)/32) for v in self.sky.model.vertices]
        self.sky.model.generate()
        self.sky.unlit = True
        [destroy(c) for c in self.blob_parent.children]

        # sun = random.choice(self.blob_parent.children)
        # sun.color = color.gold
        # for e in self.blob_parent.children:
        #     e.color = lerp(sun.color, e.color, distance(sun.world_position, e.world_position)/5000)


        textures = ('cloud_test_0','cloud_test_1','cloud_test_2')
        # textures = ('crystal_cutout','radial_gradient','radial_gradient')
        self.parts = [Entity(parent=self.blob_parent, model=m, texture=textures[i], unlit=True, shader=unlit_shader) for i, m in enumerate(self.generate_meshes(seed=self.seed))]
        # print('num layers:', len(self.parts))
        # for e in self.parts:
        #     e.model.colors = [sample_gradient(gradient, abs(v.y)).tint(.1) for v in e.model.vertices]
        #     e.model.generate()

        self.sky.texture = 'cloud_test_fill_2'
        self.sky.texture_scale = Vec2(2)


    def update(self):
        if hasattr(self, 'parts'):
            for i, e in enumerate(self.parts):
                alternate_pos_neg = (-1) ** i
                alternate_pos_neg = 1
                # e.rotation_y += time.dt * .1

    #     self.cloud_plane_1.texture_offset += Vec2(1,1) * time.dt *.01
    #     self.cloud_plane_2.texture_offset += Vec2(.5,-.3) * time.dt *.01

    def input(self, key):
        combined_key = input_handler.get_combined_key(key)

        if __name__ == '__main__':
            if key in '0123456789':
                self.seed = int(key)
                self.generate()

        if combined_key == 'control+shift+r':
            # org_seed = self.seed
            # random.seed(None)
            for slider in self.gradient_editor.sliders:
                slider.knob.color = color.random_color()

            self.gradient_editor.value_getter()
            self.gradient_editor.value = self.gradient_editor.value




if __name__ == '__main__':
    from ursina import Ursina, camera, EditorCamera, Text, window, texture_importer, DirectionalLight
    from ursina.shaders import lit_with_shadows_shader
    # texture_importer.use_thumbhash = True

    app = Ursina()

    sky_generator = SkyGenerator(generate_on_init=False, show_ui=True)

    ground = Entity(model='plane', scale=100, texture='grass', shader=lit_with_shadows_shader)

    editor_camera = EditorCamera(enabled=1)
    sky_generator.gradient_editor.loose_parent = editor_camera
    from ursina.prefabs.first_person_controller import FirstPersonController
    player = FirstPersonController(gravity=0, enabled=not editor_camera.enabled)
    camera.fov = 130
    # ground = Entity(model='plane', scale=Vec3(1000,1,1000), texture='grass')

    # sky_generator.gradient_editor.value_setter({'0': '#8a4d1bff', '16': '#fefed8ff', '31': '#71bae8ff'}, False)      # desert blue sky
    # sky_generator.gradient_editor.value_setter({'0': '#e712afff', '5': '#af5ecfff', '30': '#30f5edff'}, False)       # cyberpunk
    # sky_generator.gradient_editor.value_setter({'0': '#1d71a1ff', '5': '#6c4c56ff', '30': '#94f6e0ff'}, False)
    # sky_generator.gradient_editor.value_setter({'16': '#1d71a1ff', '31': '#6c4c56ff', '5': '#94f6e0ff'}, False)
    # sky_generator.gradient_editor.value_setter({'0': '#eab87cff', '5': '#ecda30ff', '30': '#9e68d4ff'}, False)       # golden. 2nd level when exiting the temple?
    # sky_generator.gradient_editor.value_setter({'0': '#4b5887ff', '30': '#bfe7f3ff', '31': '#bfe7f3ff'}, False)      # stormy
    sky_generator.gradient_editor.value_setter({'0': '#2a2515ff', '30': '#f1d586ff', '31': '#f1d586ff'}, False)      # sandstorm
    # sky_generator.gradient_editor.value_setter({'0': '#5794dbff', '15': '#bc6c9dff', '31': '#f5fcfaff'}, False)      # ??
    # sky_generator.gradient_editor.value_setter({'0': '#f4fcfaff', '15': '#5795dbff', '31': '#1f59afff'}, False)      # blue sky
    # sky_generator.gradient_editor.value_setter({'3': '#f4fcfaff', '4': '#1f5bafff', '31': '#1eacffff'}, False)       # blue sky 2
    # sky_generator.gradient_editor.value_setter({'0': '#424e66ff', '16': '#e874a4ff', '29': '#e26ca7ff'}, False)       # stormy pink


    # sky_generator.gradient_editor.value_setter({'0': '#ffffffff', '27': '#8faaaaff', '31': '#7bbee0ff'}, False)       # white
    # sky_generator.gradient_editor.value_setter({'0': '#bf61cbff', '18': '#4057a1ff', '30': '#8a573fff'}, False)
    sky_generator.generate()

    def input(key):
        combined_key = input_handler.get_combined_key(key)
        if key == 'tab':
            if player.enabled:
                player.enabled = False
                editor_camera.enabled = True
            else:
                editor_camera.enabled = False
                player.enabled = True

        if combined_key == 'control+g':
            for seed in range(10):
                sky_generator.seed = seed
                meshes = sky_generator.generate_meshes(seed)
                for sky_layer_index, mesh in enumerate(meshes):
                    mesh.save(f'sky_generator_sky_seed{seed}_{sky_layer_index}.ursinamesh')


    # sky_generator.enabled = False

    Text(position=window.top, origin=(0,.5), text='Press Control+G to save meshes for seed 0-9')

    cubes = [Entity(model='cube', scale=(3,5,3), texture='brick', shader=lit_with_shadows_shader) for i in range(16)]
    grid_layout(cubes, spacing=(4,4), origin=(0,-.5))

    sun = DirectionalLight()
    sun.look_at(Vec3(.5,-1,1))

    app.run()



