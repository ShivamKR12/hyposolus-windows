import json
# from pyOpenSubdiv.pysubdivision import pysubdivide
from itertools import chain
from voxelpoke import VoxelEditorBase
from ursina.shaders import normals_shader
from ursina.shaders import lit_with_shadows_shader, colored_lights_shader
from ursina.shaders import unlit_shader
from functools import lru_cache
import builtins

from ursina.shaders import triplanar_shader, lit_with_shadows_shader, matcap_shader
# from .autoblock_mini import directions, tile_mappings, double_voxels, tileset
from pathlib import Path
from ursina import application
application.asset_folder = Path(__file__).parent.parent

from hyposolus.common import *
from ursina import Mesh, Array3D, enumerate_3d, sample_bilinear, Color, Keys, round_to_closest, Button
from hyposolus.voroterra.autoblock_mini import directions, tile_mappings, double_voxels, tileset

from voxelpoke.autoblock import voxels_to_autoblock
from hyposolus.voroterra.voroterra_grid import original_vertices, polys, poly_grid, SIZE
from hyposolus.voroterra.apply_blender_modifiers import apply_blender_modifiers, BlenderModifiers

from hyposolus.sky_generator import SkyGenerator

from pathlib import Path
import time
from copy import deepcopy

if __name__ == '__main__':
    app = Ursina()

    window.color = color.black

class BlueNoise:
    width, height = 64, 64
    pattern = [(40, 1), (47, 1), (22, 2), (8, 3), (16, 3), (58, 4), (29, 6), (51, 6), (38, 7), (45, 8), (15, 9), (4, 10), (23, 10), (34, 12), (9, 13), (53, 13), (60, 13), (42, 14), (19, 16), (3, 17), (31, 17), (51, 18), (12, 19), (24, 19), (38, 19), (45, 21), (61, 21), (6, 23), (16, 24), (29, 24), (55, 25), (36, 26), (21, 27), (49, 27), (42, 28), (61, 28), (4, 29), (12, 30), (33, 31), (25, 32), (52, 33), (2, 34), (45, 34), (59, 34), (38, 35), (11, 37), (28, 37), (19, 38), (4, 39), (34, 39), (48, 40), (54, 41), (61, 41), (22, 44), (29, 44), (8, 45), (37, 45), (42, 45), (14, 46), (1, 47), (51, 47), (58, 50), (25, 51), (32, 51), (46, 51), (5, 52), (19, 52), (12, 54), (38, 54), (54, 55), (28, 57), (62, 57), (6, 58), (41, 58), (48, 58), (20, 59), (13, 61), (56, 62)]


# generate grass model
# if __name__ == '__main__':
#     app = Ursina()
# quad_model = load_model('quad', use_deepcopy=True)
# grass_models = [deepcopy(quad_model) for i in range(4)]
# grass_colors = [color.lime, color.lime.tint(-.05), color.lime.tint(.05)]
grass_colors = [color.hex('#244020'), color.hex('#2f7c29'), color.hex('#327926'), color.hex('#457a2d'), color.hex('#5f9c36')]

from ursina.ursinamath import rotate_around_point_2d
# for i, mesh in enumerate(grass_models):
#     p = Entity()
#     Entity(parent=p, model='quad', rotation_y=i*(360/5), rotation_x=10, origin_y=-.5, scale=1.5)
#     Entity(parent=p, model='quad', rotation_y=(i*(360/5))+90, rotation_x=10, origin_y=-.5, scale=1.5)
#     p.combine()
#     grass_models[i] = p.model


# verts = []
# for x in range(SIZE):
#     for y in range(SIZE):
#         poly = poly_grid[x%8][y%8]
#         tris = []
#         for i in range(len(poly.vertices)):
#             tri = (poly.center, poly.vertices[i], poly.vertices[i+1])
#             verts.extend(tri)
#             tris.append(tri)

        # poly.triangles = tris
        # for tri_verts in poly.vertices:
        #     Entity(model=Mesh(mode='line', thickness=2), color=lerp(color.random_color().tint(.2), color.magenta.tint(-.3), .5), y=.01)


# EditorCamera()
# Entity(model='cube')


# app.run()

# print('-----------------------------', verts)
# print('-----------------------------', len(tris))

# # print(flatten_list(poly_grid))
# # reference_grid = Entity(model=Mesh(mode='line', thickness=2), color=lerp(color.random_color().tint(.2), color.magenta.tint(-.3), .5), y=.01)
# for poly in flatten_list(poly_grid):
#     reference_grid = Entity(model=Mesh(mode='line', thickness=2, vertices=(poly.vertices+[poly.vertices[0], ])), color=lerp(color.random_color().tint(.2), color.magenta.tint(-.3), .5), y=.01, always_on_top=True)
#     # for tri_verts in poly.vertices:
#     #     # print('-', tri_verts)
#     #     reference_grid.model.vertices.extend(f)
# reference_grid.model.generate()

import sys
sys.path.append('..')
from hyposolus.hyposolus_shader import hyposolus_shader


voxel_encoding_map = '0123456789abcdefghijklmopqrstuvwxyz'
def encode_voxels(voxels:Array3D):
    voxels_2d = Array2D(voxels.width, voxels.depth)
    for (x,z), value in enumerate_2d(voxels_2d):
        voxels_2d[x][z] = ''.join([voxel_encoding_map[voxels[x][y][z]] for y in range(voxels.height)])
    return voxels_2d

def decode_voxels(voxels_2d:str):
    voxels_2d = Array2D.from_string(voxels_2d)
    height = len(voxels_2d[0][0])
    voxels = Array3D(voxels_2d.width, height, voxels_2d.height)
    for (x,z), column in enumerate_2d(voxels_2d):
        for y, char in enumerate(column):
            voxels[x][y][z] = voxel_encoding_map.index(char)
    return voxels


default_terrain_material  = dict(shader=hyposolus_shader, texture='grass', texture_scale=Vec2(1/16), side_texture='black_sand_wall_2', side_texture_scale=Vec2(1/16))
default_building_material = dict(shader=hyposolus_shader, texture='grass', texture_scale=Vec2(1/16), side_texture='sand_tiles', side_texture_scale=Vec2(1/16))
default_crystal_material  = dict(shader=matcap_shader, texture='matcap_dall_e')

from ursina.scripts.property_generator import generate_properties_for_class
@generate_properties_for_class()
class Voroterra(VoxelEditorBase):
    def __init__(self, size, **kwargs):
        super().__init__(size=size, grid_scale=Vec3(1,1,1), **kwargs)

        # self.materials = {
        #     'grassy' : dict(shader=hyposolus_shader, texture='grass', texture_scale=Vec2(.2), side_texture='black_sand_wall_2', side_texture_scale=Vec2(.2)),
        #     'black_sand' : dict(shader=hyposolus_shader, texture='black_sand', texture_scale=Vec2(.2), side_texture='black_sand_wall_2', side_texture_scale=Vec2(.2)),
        #     }
        # texture
        # side_texture
        # texture_scale
        # side_texture_scale
        # self.building_materials = {
        #     'grassy_brick': dict(shader=hyposolus_shader, texture='grass', texture_scale=Vec2(.1), )
        # }
        self.top_texture_names = LoopingList(['grass', 'black_sand', 'sand_tiles', 'sand', 'pink', 'overgrown'])
        self.side_texture_names = LoopingList(['brick', 'black_sand_wall', 'sand_tiles', 'black_sand_wall_2', 'eroded_stones_wall', 'pink', 'overgrown'])
        self.top_texture_names_building = LoopingList(['grass', 'sand_tiles', 'black_sand', 'sand', 'pink', 'overgrown'])
        self.side_texture_names_building = LoopingList(['sand_tiles', 'black_sand', 'pink', 'overgrown'])

        # self.sky_texture_names = LoopingList(['sky_shadowbringers', 'sky_cyberpunk', 'sky_night', 'sky_default', 'sky_sunset'])
        # self.sky = Sky(texture=None)
        # if self.sky_texture_names:
        #     self.sky.texture = self.sky_texture_names[0]
        self.sky_generator = SkyGenerator(parent=self)
        self.sky_generator.gradient_editor.value = {'0': '#f4fcfaff', '15': '#5795dbff', '31': '#1f59afff'}


        self.building_tilesets = ['round', 'default']
        self.building_tileset = 'round'

        # self.state_handler.state = 'controller'
        # self.scale_y = .5
        self.subdivide = False
        self.render_super_simple = False

        self.apply_heightmap = True
        self.strength = 5
        self.model_parent = Entity(parent=self, model=Mesh(), scale_y=1)
        self.building_parent = Entity(parent=self)
        self.crystals_parent = Entity(parent=self)
        self.item_parent = Entity(parent=self)
        self.items = (
            None,   # 0: air
            None,   # 1: terrain
            None,   # 2: buildingvo
            None,   # 3: crystal
            None,   # 4: challenge crystal

            # None,
            # None,
            # None,
            # None,
            # None,
            # None,
            Func(Entity, name='hookshot_point', origin_y=-.5, model='diamond', color=color.pink, scale=.25),
            Func(Entity, name='door', model='diamond', color=color.blue, scale=Vec3(1,1,1)),
            Func(Entity, name='chest', model='cube', color=color.orange, origin_y=-.5, scale=Vec3(.25,.15,.15), target_class=None),

            (Func(Entity, name='vase', model='icosphere', scale=.5, origin_y=-.5, color=color.hex('#705129')), ),

            Func(Button, name='save_point', model='wireframe_cube', color=color.yellow, origin_y=-.5, scale=.25, target_class=None, text='save_point'),
            Func(Entity, name='spawn_point', singleton=True, model='wireframe_cube', color=color.green, origin_y=-.5, scale=.25, target_class=None),

            Func(Entity, name='enemy_0', origin_y=-.5, model='sphere', color=color.cyan, scale=.25),
            Func(Entity, name='enemy_1', origin_y=-.5, model='sphere', color=color.blue, scale=.5),
            Func(Entity, name='enemy_2', origin_y=-.5, model='sphere', color=color.violet, scale=1),

            Func(Entity, name='enemy_spawner_sand', origin_y=-.5, model='diamond', color=color.orange, scale=1),
            Func(Entity, name='enemy_spawner_water', origin_y=-.5, model='diamond', color=color.turquoise, scale=1),
            Func(Entity, name='enemy_spawner_lightning', origin_y=-.5, model='diamond', color=color.violet, scale=1),

            # Func(Button, name='14', origin_y=-.5, model='cube', scale=.5, text='14', text_size=4),
            # Func(Button, name='15', origin_y=-.5, model='cube', scale=.5, text='15', text_size=4),
            # Func(Button, name='16', origin_y=-.5, model='cube', scale=.5, text='16', text_size=4),
            # Func(Button, name='17', origin_y=-.5, model='cube', scale=.5, text='17', text_size=4),
            # Func(Button, name='18', origin_y=-.5, model='cube', scale=.5, text='18', text_size=4),
            # Func(Button, name='19', origin_y=-.5, model='cube', scale=.5, text='19', text_size=4),
            # Func(Button, name='20', origin_y=-.5, model='cube', scale=.5, text='20', text_size=4),
            )

        self.light = DirectionalLight()
        self.light.look_at(Vec3(-1,-1,-1))

        self.ui_parent = Entity(parent=camera.ui)

        self.has_changes = False
        self.new_level_button = Button(position=window.top_left, origin=(-.5,.5), text='new', scale=(.05,.05), color=color.azure)
        def try_new():
            if self.has_changes:
                self.ask_to_save_changes(yes_action=self.new)
            else:
                self.new()

        self.new_level_button.on_click = try_new

        self.item_help_text = Text(parent=self.ui_parent, position=window.top_left, text=dedent('''\
            1: terrain
            2: building
            3: crystal
            4: challenge_crystal
            5: hookshot_point
            6: door
            7: chest
            8: vase
            9: save_point
            0: spawn_point
            !: enemy_1
            ": enemy_2
            #: enemy_3
            '''))
        # for i, e in enumerate(self.items):
        #     self.item_help_text.text += f'{i}) {e}\n'

        self.new(size)
        self.save_menu.file_browser.file_types = ('.voroterra', )
        def _load(paths):
            self.load(paths[0])
        self.save_menu.file_browser.on_submit = _load

        self.render(rerender_all=True)

        self.save_menu.file_browser_save.file_type = '.voroterra'
        self.save_menu.file_browser_save.start_path = application.asset_folder / 'levels'
        self.save_menu.saved_indicator = Entity(parent=camera.ui, model='wireframe_quad', scale=Vec2(window.aspect_ratio, 1)*.99, color=color.clear)
        self.save_menu.saved_indicator.model.thickness = 4
        self.save_menu.saved_indicator.model.generate()

        self.xz_indicator = Entity(model='line', parent=self.mouse_controls.cursor, scale_x=100, origin_x=-.5, color=color.red, rotation_z=-90)

        def save_as_png(path):
            path = path.with_suffix('.png')
            # print('------save as:', path)
            from PIL import Image
            width = len(VOXEL_EDITOR.voxels)
            depth = len(VOXEL_EDITOR.voxels[0][0])
            img = Image.new(mode='RGB', size=(self.size.X, self.size.Z), color=(0,0,0))

            for (x, z), value in enumerate_2d(VOXEL_EDITOR.voxels):
                # print(self.size, x, z)
                column = [VOXEL_EDITOR.voxels[x][y][z] for y in range(self.size.Y)]
                bit_string = ''.join(['1' if bit else '0' for bit in column])
                encoded_value = int(bit_string, 2)

                r = (encoded_value >> 16) & 0xFFFF
                g = (encoded_value >> 8) & 0xFFFF
                b = encoded_value & 0xFFFF

                img.putpixel((x, self.size.Z-1-z), (r, g, b))

            # Create an image from the numpy array
            img.save(path)

            self.save_menu.saved_indicator.color = color.lime
            self.save_menu.saved_indicator.animate_color(color.clear, duration=.25)
            print('saved file:', path)

        self.save_menu.file_browser_save.on_submit = self.save_as_voroterra_file

        def _save_current_file():
            self.save_as_voroterra_file(self.save_menu.current_file)
        self.save_menu.save_current_file = _save_current_file

        for key, value in kwargs.items():
            setattr(self, key, value)

    def top_texture_getter(self):
        return self.chunks_parent.texture.path.stem
    def top_texture_setter(self, value):
        self.chunks_parent.texture = value
        texture_apsect_ratio = self.chunks_parent.texture.width / self.chunks_parent.texture.height
        # self.chunks_parent.texture_scale = Vec2(1/128*8, 1/128*8*texture_apsect_ratio)

        for (x, y), chunk in enumerate_2d(self.chunks):
            chunk.texture = value
            # chunk.texture_scale = Vec2(1/128*8, 1/128*8*texture_apsect_ratio)

    def side_texture_getter(self):
        return self.chunks_parent.get_shader_input('side_texture')
    def side_texture_setter(self, value):
        self.chunks_parent.set_shader_input('side_texture', value)
        for (x, y), chunk in enumerate_2d(self.chunks):
            chunk.set_shader_input('side_texture', value)

    def top_texture_buildings_getter(self):
        return self.building_parent.texture.path.stem
    def top_texture_buildings_setter(self, value):
        self.building_parent.texture = value

    def side_texture_buildings_getter(self):
        return self.building_parent.get_shader_input('side_texture')
    def side_texture_buildings_setter(self, value):
        self.building_parent.set_shader_input('side_texture', value)

    def sky_texture_getter(self):
        return self.sky.texture.path.stem
    def sky_texture_setter(self, value):
        self.sky.texture = value


    def ask_to_save_changes(self, yes_action, no_action=None):
        if not hasattr(self, 'overwrite_dialog'):
            self.overwrite_dialog = WindowPanel(title='Save or Discard?', content=[
                    Text('Save changes?'),
                    Button(text='Save Changes', color=color.black, on_click=yes_action),
                ], parent=self.ui_parent, z=-10, popup=True)
            self.overwrite_dialog.scale *= .5

            def discard():
                self.overwrite_dialog.enabled = False
                if no_action is not None:
                    no_action()
                return

            discard_button = Button(text='Discard', on_click=discard, color=color.black)

            self.overwrite_dialog.content.append(discard_button)
            self.overwrite_dialog.content.append(Button(text='Cancel', on_click=self.overwrite_dialog.disable))
            self.overwrite_dialog.layout()

        self.overwrite_dialog.enabled = True
        return


    def new(self, size=Vec3(32,24,32), render=True):
        print('create new:', self.size, '-->', size)
        super().new(size, render=False)
        self.size = size
        self.heightmap = Array2D(*self.size.xz)
        self.clear()

        self.chunks_parent = Entity(parent=self, scale=self.voxels_scale, material=default_terrain_material)

        self.chunks = Array2D(*(size.xz/2), default_value=None)
        for (x, z), _ in enumerate_2d(self.chunks):
            self.chunks[x][z] = Entity(parent=self.chunks_parent, position=Vec3(x,0,z)*8, model=Mesh(), material=default_terrain_material, color=color.light_gray)
            # self.chunks[x][z].building_parent = Entity(parent=self.chunks[x][z], position=Vec3(x,0,z)*8, model=Mesh(), material=building_material, color=color.turquoise)
        self.dirty_chunks = Array2D(*(size.xz/8), default_value=False)

        if render:
            self.render()


    def load(self, path):
        if path.suffix == '.voroterra':
            # level_data = ppoml.ppoml_to_dict(path)
            # print('loaded level_data:', level_data)


            # voxels = ppoml.decode_voxels(level_data['voxels'])
            with path.open('r') as file:
                text = file.read()
                text = text.split('### LEVEL DATA')[1].split('### LEVEL SPECIFIC')[0]

            from ursina import Color
            scope_vars = dict(
                dict=dict,
                int=int,
                decode_voxels=decode_voxels,
                Array2D=Array2D,
                Vec3=Vec3,
                Color=Color,
                hsv=hsv,

                level_data=None,
                )
            exec(text, {'__builtins__': {}, '__name__':'exec'}, scope_vars)
            level_data = scope_vars['level_data']
            print('loaded new level format. level_info:', level_data)
            voxels = level_data['voxels']

            self.new(Vec3(voxels.width, 24, voxels.depth))
            self.voxels = voxels
            print('aaaaaaaaaaa', voxels.size)

            if 'building_tileset' in level_data:
                self.building_tileset = level_data['building_tileset']
                print('building tileset:', self.building_tileset)

            # load heightmap
            if 'heightmap' in level_data:
                heightmap = level_data['heightmap'].map(lambda x, y, value: value / 255 * 24)
                # assert_Array2D_are_same_size(heightmap, voxels2D, 'heightmap', 'voxels2D', on_error=print_warning)
                VOXEL_EDITOR.heightmap.paste(heightmap, 0, 0)


            VOXEL_EDITOR.render(rerender_all=True)
            VOXEL_EDITOR.undo_handler.record_undo()

            # load textures
            if 'top_texture' in level_data:
                print('--------------load top texture:', level_data['top_texture'])
                self.top_texture = level_data['top_texture']
            if 'side_texture' in level_data:
                self.side_texture = level_data['side_texture']

            if 'top_texture_buildings' in level_data:
                self.top_texture_buildings = level_data['top_texture_buildings']
            if 'side_texture_buildings' in level_data:
                self.side_texture_buildings = level_data['side_texture_buildings']

            # if 'sky_texture' in level_data:
            #     self.sky_texure = level_data['sky_texture'].strip().strip(';')

            if 'sky_seed' in level_data:
                self.sky_generator.seed = level_data['sky_seed']
            if 'sky_gradient' in level_data:
                self.sky_generator.gradient_editor.value = level_data['sky_gradient']
                self.sky_generator.generate()
                hyposolus_shader.sky_color = self.sky_generator.gradient_editor.gradient[-1].tint(.5)
                scene.fog_color = self.sky_generator.gradient_editor.gradient[0]

            if 'sun_direction' in level_data:
                self.light.look_at(level_data['sun_direction'])
            self.light.update_bounds()


            self.save_menu.current_file = path
            print('sucessfully loaded:', path, self.save_menu.current_file, 'size:', self.size, self.voxels.width, self.voxels.height, self.voxels.depth, self.heightmap.width, self.heightmap.height)


        elif path.suffix == '.png':
            from PIL import Image
            img = Image.open(path)
            for x in range(img.width):
                for z in range(img.height-1, 0, -1):
                    r, g, b = img.getpixel((x, z))
                    bool_array = (r << 16) | (g << 8) | b
                    bool_array = [(bool_array >> i) & 1 for i in range(24)]
                    for y in range(24):
                        VOXEL_EDITOR.voxels[x][y][z] = bool_array[y]


    def save_as_voroterra_file(self, path):
        path = path.with_suffix('.voroterra')
        print('------save as:', path, self.size, len(VOXEL_EDITOR.voxels), len(VOXEL_EDITOR.voxels[0]), len(VOXEL_EDITOR.voxels[0][0]))

        # as_np_array = np.array(self.heightmap)
        # heightmap = np.swapaxes(as_np_array, 0, 1)
        # heightmap_as_string = '\n'.join([','.join([f'{int(h/24*255):>3}' for h in line]) for line in heightmap[::-1]])

        def swap_axes(matrix):
            return [list(row) for row in zip(*matrix)]

        heightmap = swap_axes(self.heightmap)
        heightmap_as_string = '\n'.join([','.join([f'{int(h / 24 * 255):>3}' for h in line]) for line in reversed(heightmap)])

        heightmap_as_ints = Array2D(width=self.heightmap.width, height=self.heightmap.height)
        for (x,y), value in enumerate_2d(self.heightmap):
            heightmap_as_ints[x][y] = int(value / 24 * 255)

        level_specific_code = ''
        if path.exists():
            with path.open('r') as f:
                file_content = f.read()
                if '### LEVEL SPECIFIC\n' in file_content and '### RUN LOCAL\n' in file_content:
                    local_specific_code = file_content.split('### LEVEL SPECIFIC\n')[1].split('## RUN LOCAL\n')




        new_file_content = f"""\
### LOCAL IMPORT
if __name__ == '__main__':
    from ursina import Array2D
    from ursina import Color, rotate_2d_list, Vec3
    from hyposolus.voroterra.voroterra import decode_voxels

### LEVEL DATA
level_data = dict(
voxels=decode_voxels('''
{encode_voxels(self.voxels).to_string(separator=',')}
'''),
heightmap=Array2D.from_string('''
{heightmap_as_ints.to_string(separator=',')}
''', convert_to_type=int
),
crystal_islands={self.crystal_islands},
top_texture='{self.top_texture}',
side_texture='{self.side_texture}',
top_texture_buildings='{self.top_texture_buildings}',
side_texture_buildings='{self.side_texture_buildings}',
sky_seed={self.sky_generator.seed},
sky_gradient={self.sky_generator.gradient_editor.value},
sun_direction={self.light.forward},
)
### LEVEL SPECIFIC
{level_specific_code}

### RUN LOCAL
if __name__ == '__main__':
    from ursina import application
    from pathlib import Path
    import sys; sys.path.append('..')
    application.asset_folder = Path(__file__).parent.parent
    print('----------- application.asset_folder:', application.asset_folder)
    from hyposolus import *
    app = Ursina()
    from hyposolus.player import Player
    from hyposolus.level_loader import LevelLoader

    player = Player()
    GOTO_LEVEL(Path(__file__), use_level_coordinates=False)

    app.run()

"""

        # print('-----------', scope_vars['level_data'], '----------')

        # # sky_gradient = {key : Color(*value) for key, value in self.sky_generator.gradient_editor.value.items()}
        # file_content = ppoml.dict_to_ppoml(dict(
        #     voxels=ppoml.encode_voxels(self.voxels),
        #     heightmap=heightmap_as_ints,
        #     crystal_islands=self.crystal_islands,
        #     # items=self.item_grid,
        #     top_texture=self.top_texture,
        #     side_texture=self.side_texture,
        #     top_texture_buildings=self.top_texture_buildings,
        #     side_texture_buildings=self.side_texture_buildings,
        #     sky_seed=self.sky_generator.seed,
        #     sky_gradient=self.sky_generator.gradient_editor.value
        # ))

        with path.open('w') as file:
            file.write(new_file_content)

        # self.save_menu.saved_indicator.color = color.lime
        # self.save_menu.saved_indicator.animate_color(color.clear, duration=.25)
        print('saved file:', path)


    def export(self, name):
        self.render(rerender_all=True, simple=False)
        export_folder = application.asset_folder / 'level_export'
        self.chunks_parent.combine(auto_destroy=False)
        for chunk in self.chunks_parent.children:
            chunk.enabled = False

        from time import perf_counter
        t = perf_counter()

        self.chunks_parent.model = apply_blender_modifiers(self.chunks_parent.model, [
            BlenderModifiers.merge_overlapping_vertices(),
            BlenderModifiers.subdivide(1),
            BlenderModifiers.decimate(.25),
            BlenderModifiers.triangulate(),
            BlenderModifiers.calculate_normals(),
            ],
        )
        self.chunks_parent.model.save(f'{name}_terrain.ursinamesh', folder=export_folder)

        self.building_parent.model = apply_blender_modifiers(self.building_parent.model, [
            BlenderModifiers.merge_overlapping_vertices(),
            # BlenderModifiers.subdivide(1),
            # BlenderModifiers.decimate(.5),
            BlenderModifiers.triangulate(),
            BlenderModifiers.calculate_normals(),
            ],
            sharp_normals=True,
        )
        # self.building_parent.model.generate_normals(smooth=False)
        self.building_parent.model.save(f'{name}_buildings.ursinamesh', folder=export_folder)

        for i, e in enumerate(self.crystals_parent.children):

            # offset the vertices so we can place the crsytal at (0,0,0) and avoid having to save the crystal's position
            e.model.vertices = [v+e.position for v in e.model.vertices]
            e.position = Vec3.zero
            e.model.generate()

            # save simple collider
            e.model.save(f'{name}_crystals_part{i}_collider.bam', folder=export_folder)

            # save nice model
            crystal_model = apply_blender_modifiers(e.model, [
                BlenderModifiers.merge_overlapping_vertices(),
                BlenderModifiers.bevel(.5, 1, bevel_type='VERTICES'),
                BlenderModifiers.decimate(.5),
                BlenderModifiers.bevel(.05, 2),
                BlenderModifiers.decimate(.5),
                BlenderModifiers.triangulate(),
                BlenderModifiers.calculate_normals(),
                ],
                sharp_normals=True
            )
            crystal_model.save(f'{name}_crystals_part{i}.bam', folder=export_folder)

        self.collider_mesh = deepcopy(self.chunks_parent.model)
        # self.collider_mesh = apply_blender_modifiers(self.chunks_parent.model, [
        #     BlenderModifiers.decimate(.2),
        #     BlenderModifiers.triangulate(),

        #     ],
        # )
        # self.collider_mesh.triangles = [tri[::-1] for tri in self.collider_mesh.triangles]
        self.collider_mesh.save(f'{name}_collider.ursinamesh', folder=export_folder)

        print('exported level to', export_folder / name)


    def expand(self, direction, amount):
        current_voxels = copy(self.voxels)
        current_heightmap = copy(self.heightmap)
        # current_item_grid = copy(self.item_grid)

        new_size = self.size + (abs(direction) * amount)
        self.new(new_size)

        # add offset if expanding left or back
        offset = Vec3(*[abs(e) * amount * int(sum(direction) < 0) for e in direction])

        for (x, y, z), value in enumerate_3d(current_voxels):
            self.voxels[x+offset.X][y][z+offset.Z] = value

        for (x, z), value in enumerate_2d(current_heightmap):
            self.heightmap[x+offset.X][z+offset.Z]= value

        # for (x, z), value in enumerate_2d(current_item_grid):
        #     self.item_grid[x+offset.X][z+offset.Z]= value

        self.render(rerender_all=True)

    def clear(self):
        if hasattr(self, 'chunks_parent'):
            destroy(self.chunks_parent)
        self.chunks_parent = Entity(parent=self, scale=self.voxels_scale, material=default_terrain_material)

        if self.building_parent.model:
            self.building_parent.model.clear()
        destroy(self.crystals_parent)


    def render(self, rerender_all=False, simple=True):
        # print('---------------------- render, rerender_all:', rerender_all)
        super().render()

        self.gizmo.wireframe = not self.render_super_simple
        self.gizmo.shader = unlit_shader if not self.render_super_simple else normals_shader
        if self.render_super_simple:
            self.clear()
            return

        t = time.perf_counter()

        part_names = ('terrain', 'buildings', 'crystals', 'crystals_2')
        if not hasattr(self, 'parts'):
            self.parts = {name: None for name in part_names}

        # changed_parts = []
        for i, name in enumerate(part_names):
            part = Array3D(*self.size)
            for (x,y,z), value in enumerate_3d(self.voxels):
                if value == i+1:
                    part[x][y][z] = 1

            # if part != self.parts[name]:
            #     changed_parts.append(name)

            self.parts[name] = part

        # print('changed parts:', changed_parts)

        if rerender_all:
            for (chunk_x, chunk_z), _ in enumerate_2d(self.dirty_chunks):
                self.dirty_chunks[chunk_x][chunk_z] = True

        # terrain
        for (chunk_x, chunk_z), _ in enumerate_2d(self.dirty_chunks):
            if self.dirty_chunks[chunk_x][chunk_z]:
                self.dirty_chunks[chunk_x][chunk_z] = False
                self.render_terrain_chunk(self.parts['terrain'], chunk_x, chunk_z, simple=simple)


        # buildings
        original_shader_input = self.building_parent.shader_input
        destroy(self.building_parent)
        self.building_parent = Entity(parent=self, scale=1, material=default_building_material, texture_scale=Vec2(1/8), shader_input=original_shader_input)
        # building_voxels = Array3D(*self.voxels.size)
        # for (x,y,z), value in enumerate_3d(self.voxels):
        #     if value == 2:
        #         building_voxels[x][y][z] = 1

        doubled_voxels = double_voxels(self.parts['buildings'])

        self.building_parent.model = voxels_to_autoblock(doubled_voxels, tileset, directions, tile_mappings, tileset_prefix=self.building_tileset+'_', fallback_model=load_model('cube', use_deepcopy=True))
        # self.building_parent.model = Mesh(mode='point', vertices=[Vec3(x,y,z) for (x,y,z), value in enumerate_3d(doubled_voxels) if value], thickness=.2)
        for i, v in enumerate(self.building_parent.model.vertices):
            self.building_parent.model.vertices[i] *= .5

        if self.apply_heightmap:
            for i, v in enumerate(self.building_parent.model.vertices):
                if v.x >= self.heightmap.width or v.z >= self.heightmap.height:
                    continue
                self.building_parent.model.vertices[i] += Vec3.up * sample_bilinear(self.heightmap, v.x, v.z)

        # if self.building_parent.model.vertices:
        #     self.building_parent.model.generate_normals(smooth=False, regenerate=False)
        self.building_parent.model.generate()


        # crystals
        # split into separate pieces/islands
        original_shader_input = self.crystals_parent.shader_input
        destroy(self.crystals_parent)

        # crystal_voxels = Array3D(*self.voxels.size)
        # for (x, y, z), value in enumerate_3d(self.voxels):
        #     if value == 3:
        #         crystal_voxels[x][y][z] = 1

        from voxels_to_islands import voxels_to_islands
        from voxelpoke.voxels_to_mesh import voxels_to_mesh
        self.crystal_islands = voxels_to_islands(self.parts['crystals'])
        self.crystals_parent = Entity(parent=self)

        for island in self.crystal_islands:
            crystal_model = voxels_to_mesh(island['pattern'], add_normals=True)
            crystal_model.vertices = [Vec3(*v)*2 for v in crystal_model.vertices]
            # crystal_model.generate()
            if not simple:
                crystal_model = apply_blender_modifiers(crystal_model, [
                    BlenderModifiers.merge_overlapping_vertices(),
                    BlenderModifiers.bevel(.5, 1, bevel_type='VERTICES'),
                    BlenderModifiers.decimate(.5),
                    BlenderModifiers.bevel(.05, 2),
                    BlenderModifiers.decimate(.5),
                    BlenderModifiers.triangulate(),
                    BlenderModifiers.calculate_normals(),
                    ],
                    sharp_normals=True
                )

            crystal_part = Entity(parent=self.crystals_parent, model=crystal_model, position=island['position'],
                material=default_crystal_material,
                shader_input=original_shader_input
                )
            for i, v in enumerate(crystal_part.model.vertices):
                crystal_part.model.vertices[i] *= .5

            if self.apply_heightmap:
                for i, v in enumerate(crystal_part.model.vertices):
                    crystal_part.model.vertices[i] += Vec3.up * sample_bilinear(self.heightmap, v.x+crystal_part.x, v.z+crystal_part.z)

            crystal_part.model.generate()

            # also save the enemies on top of the crystal
            island['enemies'] = []
            for coord, value in enumerate_3d(island['pattern']):
                wpos = Vec3(*island['position']) + Vec3(*coord)
                item_at_coord = self.voxels.get(*(wpos + Vec3.up))
                if item_at_coord:
                    island['enemies'].append(item_at_coord)
                # item_at_coord = self.item_grid[wpos.X][wpos.Z]
                # if item_at_coord:
                #     island['enemies'].append(item_at_coord)

        self.render_items()

        for e in self.chunks_parent.children:
            e.texture_scale = Vec2(1/8)
            e.set_shader_input('side_texture_scale', Vec2(1/8))
        self.building_parent.texture_scale = Vec2(1/8)
        self.building_parent.set_shader_input('side_texture_scale', Vec2(1/8))



    def render_items(self):
        destroy(self.item_parent)
        self.item_parent = Entity(parent=self)
        items = place_items(self.voxels, self.heightmap, self.items)
        for e in items:
            e.parent = self.item_parent


    def add_fake(self, x, y, z, on_air_only=True):
        chunk_coord_x, chunk_coord_z = x//8, z//8
        try:
            self.dirty_chunks[chunk_coord_x][chunk_coord_z] = True
            super().add_fake(x,y,z, on_air_only)
        except:
            print('cant add, out of range')


    def render_terrain_chunk(self, voxels, chunk_x, chunk_z, simple=0):
        # print('update chunk:', chunk_x, chunk_z)
        chunk = self.chunks[chunk_z][chunk_x]
        chunk.model.clear()

        t = time.perf_counter()
        for x in range(chunk_x*8, (chunk_x*8)+8):
            for z in range(chunk_z*8, (chunk_z*8)+8):
                for y in range(self.size.Y):
                    if not voxels[x][y][z]:
                        continue

                    major_grid_offset = Vec3(int(x/SIZE)*SIZE, 0, int(z/SIZE)*SIZE)
                    # is_overhang_south = not voxels[x][y-1][z] and not voxels[x][y][z-1]
                    is_overhang_south = False
                    verts = []
                    building_verts = []
                    # normals = []

                    if not voxels.get(x, y+1, z):
                        # add top
                        for tri in poly_grid[x][z].faces:
                            verts_to_add = [v+Vec3(0,(y+1),0) for v in tri]
                            verts.extend(verts_to_add)
                            # normals.extend([Vec3.right for v in tri])

                    if not voxels.get(x, y-1, z):
                        # add bottom
                        if not is_overhang_south:
                            for tri in poly_grid[x][z].faces:
                                verts_to_add = [v+Vec3(0,y,0) for v in tri][::-1]
                                verts.extend(verts_to_add)
                                # normals.extend([Vec3.right for _ in verts_to_add])
                        else:
                            # overhang, so move the bottom verts in
                            for tri in poly_grid[x][z].faces:
                                for v in tri[::-1]:
                                    if v.z < poly_grid[x][z].center.z:
                                        verts.append(v+Vec3(x,y,z+.5))
                                        # normals.append(Vec3.down)
                                    else:
                                        verts.append(v+Vec3(x,y,z))
                                        # normals.append(Vec3.down)
                                # verts.extend([v+Vec3(0,y+self.heightmap[x][z],0)  for v in tri][::-1])

                        # self.chunks[chunk_z][chunk_x].model.vertices.extend([v+major_grid_offset for v in verts])

                    # add sides

                    for offset_index, offset in enumerate([(0,1), (1,1), (1,0), (1,-1), (0,-1), (-1,-1), (-1,0), (-1,1)]):
                        neighbor = voxels.get(x+offset[0], y, z+offset[1])
                        if neighbor:
                            continue

                        verts_to_add = []
                        for shared_edge in poly_grid[x%8][z%8].shared_lines_in_direction[offset_index]:
                            current_vert = original_vertices[shared_edge[0]] + ((Vec3.up)*y)
                            next_vert = original_vertices[shared_edge[1]] + ((Vec3.up)*y)

                            verts_to_add.extend((current_vert, current_vert+(Vec3.up), next_vert)[::-1])
                            verts_to_add.extend((next_vert, current_vert+(Vec3.up), next_vert+(Vec3.up))[::-1])

                        verts.extend(verts_to_add)
                        # normals.extend([Vec3.right for e in verts_to_add])

                    chunk.model.vertices.extend([v+major_grid_offset for v in verts])
                    # chunk.model.normals.extend(normals)


        # print('--', time.perf_counter() - t)
        chunk.position = Vec3.zero

        unique_vertices = list(set(chunk.model.vertices))
        chunk.model.triangles = [unique_vertices.index(v) for v in chunk.model.vertices]
        chunk.model.vertices = [v for v in unique_vertices]
        # normals = [n for n in chunk.model.normals]
        # chunk.model.normals = [normals[idx] for idx in chunk.model.triangles]
        if not chunk.model.vertices:
            print('no vertices in chunk, skipping')
            return

        # print(self.control_mode == 'gamepad', self.gamepad_controls.x, self.gamepad_controls.y)
        # apply height offset
        if self.apply_heightmap:
            # print('apply heightmap')
            heightmap = deepcopy(self.heightmap)
            # for (x,y,z), value in enumerate_3d(voxels):
            #     if value in ('')


            for i, v in enumerate(chunk.model.vertices):
                chunk.model.vertices[i] += Vec3.up * sample_bilinear(heightmap, v.x, v.z)

        # if not simple:
        #     chunk.model.triangles = list(chunk_list(chunk.model.triangles, 3))
        #     chunk.model = apply_blender_modifiers(chunk.model, [
        #         BlenderModifiers.merge_overlapping_vertices(),
        #         BlenderModifiers.subdivide(1),
        #         BlenderModifiers.decimate(.25),
        #         BlenderModifiers.triangulate(),
        #         BlenderModifiers.calculate_normals(),
        #         ],
        #     )
        #     # subdivide
        #     # if self.subdivide:
        #     print('subdivide')
        #     faces = tuple(chunk_list(chunk.model.indices, 3))
        #     subdivided_mesh = pysubdivide(1, chunk.model.vertices, faces, list(chain.from_iterable(faces)), [len(face) for face in faces], verbose=False)
        #     chunk.model.vertices = subdivided_mesh['vertices']
        #     chunk.model.triangles = subdivided_mesh['faces']


        # split faces again for hard edges
        # print('splitting')
        chunk.model.vertices = [chunk.model.vertices[idx] for idx in chunk.model.indices]
        chunk.model.triangles = []
        if chunk.model.vertices:
            chunk.model.generate_normals(smooth=0, regenerate=False)


        MAKE_GRASS = False
        if MAKE_GRASS:
            print('make grass')
            if not hasattr(chunk, 'grass_parents'):
                gp_textures = ['grass_lump_flipped', 'grass_lump_flipped_2']
                chunk.grass_parents = [Entity(parent=chunk, model=Mesh(mode='point', thickness=20), texture=gp_textures[i]) for i in range(2)]
                # gp_textures = ['grass_lump', 'grass_lump']
                # chunk.grass_parents = [Entity(loose_parent=chunk, model=Mesh(), texture=gp_textures[i]) for i in range(2)]

            [gp.model.clear() for gp in chunk.grass_parents]

            # chunk.grass_parent.model.vertices.clear()
            # chunk.grass_parent.model.colors.clear()
            # add grass

            grass_density = .25
            # # chunk.model.generated_vertices = chunk.model.generated_vertices[::-1]
            # print('add collider')
            chunk.collider = 'mesh'
            # print('added collider')
            #
            #
            for x in range(chunk_x*8, (chunk_x*8)+8):
                for z in range(chunk_z*8, (chunk_z*8)+8):
                    for y in range(self.size.Y-1):
                        if not voxels[x][y][z]:
                            continue
                        if voxels[x][y+1][z]:
                            continue

                        for pos in BlueNoise.pattern:
                            if random.random() < 1-grass_density:
                                continue

                            point_x = ((x*BlueNoise.width)  + pos[0]) * .125 /8
                            point_z = ((z*BlueNoise.height) + pos[1]) * .125 /8
                            # print(point_x, y, point_z)
                            # point_x = ((x*BlueNoise.width)  + pos[0]) * .125
                            # point_z = ((z*BlueNoise.height) + pos[1]) * .125
                            hit_info = raycast(Vec3(point_x, (y*1)+1, point_z), direction=Vec3.down, distance=.7*2, traverse_target=chunk)
                            if hit_info.hit and hit_info.world_normal.y > .75:
                                print('place grass at:', x,y,z)
                                gp = random.choice(chunk.grass_parents)
                                # add point
                                gp.model.vertices.append(Vec3(point_x, hit_info.world_point.y+gp.model.thickness, point_z))
                                gp.model.colors.append(random.choice(grass_colors))

            #                     # add grass model
            #                     # gp.model.vertices.extend([(v*.1) + hit_info.world_point for v in random.choice(grass_models).vertices])
            #                     # gp.model.colors.extend([random.choice(grass_colors), ] * len(grass_models[0].vertices))
            #                     # gp.model.uvs.extend(grass_models[0].uvs)

            # for i in range(0, len(chunk.model.vertices), 3):
            #     if chunk.model.normals[int(i)][1] > .99:
            #         face_center = (Vec3(*chunk.model.vertices[i]) + Vec3(*chunk.model.vertices[i+1]) + Vec3(*chunk.model.vertices[i+2])) / 3
            #         chunk.grass_parent.model.vertices.extend([(v*.1)+face_center for v in random.choice(grass_models).vertices])
            #         chunk.grass_parent.model.colors.extend([random.choice(grass_colors), ] * len(grass_models[0].vertices))
            #         chunk.grass_parent.model.uvs.extend(grass_models[0].uvs)

            #     # print(chunk.model.normals[int(i//3)])
            #     if chunk.model.normals[int(i)][1] > .99:
            #         chunk.grass_parent.model.vertices.append(
            #             (Vec3(*chunk.model.vertices[i]) + Vec3(*chunk.model.vertices[i+1]) + Vec3(*chunk.model.vertices[i+2])) / 3
            #         )

            [gp.model.generate() for gp in chunk.grass_parents]
            [print(len(gp.model.vertices)) for gp in chunk.grass_parents]
            chunk.collider = None
            # chunk.grass_parent.texture = 'grass_lump_flipped'
            # chunk.grass_parent.texture = 'circle'

        # print('added grass')
        chunk.model.generate()

        # chunk.building_parent.model.vertices = [chunk.building_parent.model.vertices[idx] for idx in chunk.building_parent.model.indices]
        # chunk.building_parent.model.triangles = []
        # if chunk.building_parent.model.vertices:
        #     chunk.building_parent.model.generate_normals(smooth=False)
        # chunk.building_parent.model.generate()
        # print('generated chunk model in:', time.perf_counter() - t)
        # print('-------', time.perf_counter() - t)
        # print('----', len(self.model.vertices))

    @lru_cache(999999)
    def vert_to_grid_pos(self, v):
        for y in range(len(poly_grid)):
            for x in range(len(poly_grid[0])):
                v = Vec3(v.x,0,v.z)
                if v == poly_grid[y][x].center or v in poly_grid[y][x].vertices or v+Vec3(0,0,-.5) in poly_grid[y][x].vertices: # last checks for opposite side so chunks will always fit together
                    return (x, y)
        return (0, 0)


    def input(self, key):
        if key not in (Keys.right_arrow, Keys.left_arrow, Keys.up_arrow, Keys.down_arrow):
            super().input(key)

        for num in '1234567890':
            if key == num + ' up':
                self.render_items()

        combined_key = input_handler.get_combined_key(key)
        # print(combined_key)

        if combined_key == 'f':
            self.subdivide = not self.subdivide
            current_x = self.gamepad_controls.X // 8
            current_z = self.gamepad_controls.Z // 8
            print('render nice:', current_x, current_z)
            self.render_terrain_chunk(current_x, current_z, simple=False)
            print('finished render nice:', current_x, current_z)
            # self.dirty_chunks[current_x][current_y] = True
            # self.render()


        elif combined_key == 'h':
            self.apply_heightmap = not self.apply_heightmap
            print('set apply_heightmap to:', self.apply_heightmap)
            self.render(rerender_all=True)

        elif combined_key == 'control+h':
            self.gizmo.enabled = not self.gizmo.enabled

        elif combined_key == 'control+e' and self.save_menu.current_file:
            self.export(self.save_menu.current_file.stem)

        elif combined_key == 'control+u' or key == 'space':
            self.render(rerender_all=True, simple=True)

        elif combined_key == 'control+shift+u':
            print(self.heightmap)
            self.render(rerender_all=True, simple=False)

        elif combined_key == 'control+l':
            self.render_super_simple = not self.render_super_simple
            self.render(rerender_all=True, simple=True)


        # elif combined_key in '|123456789':
        #     x, y, z = [int(e) for e in (self.mouse_controls.cursor.world_position / VOXEL_EDITOR.voxels_scale) - (self.mouse_controls.arrow.right*(.5-0))]
        #     index = '|123456789'.index(key)

        #     if index > 0 and self.items[index].get('singleton', None):
        #         for (_x,_z), value in enumerate_2d(self.item_grid):
        #             if value == index:
        #                 self.item_grid[_x][_z] = 0

        #     self.item_grid[x][z] = index
        #     print('place item at', x, z)
        #     print(self.item_grid)
        #     # self.dirty_chunks[x//8][z//8] = True
        #     self.render()


        # elif held_keys['control'] and key == 'left mouse up':
        #     self.render()
        # elif combined_key == 'gamepad left shoulder+y':
        #     pass
        elif combined_key == 'g up':
        #     self.mouse_controls.fill(render=False)
            self.render(rerender_all=True)

        # change top texture
        elif key in (Keys.up_arrow, Keys.down_arrow):
            target_entity = self.chunks_parent
            target_texture_list = self.top_texture_names
            if held_keys['shift']:
                target_entity = self.building_parent
                target_texture_list = self.top_texture_names_building
            elif held_keys['alt']:
                target_entity = self.sky
                target_texture_list = self.sky_texture_names

            index = 0
            if target_entity.texture.path.stem in target_texture_list:
                index = target_texture_list.index(target_entity.texture.path.stem)
            if key == Keys.up_arrow:
                index += 1
            elif key == Keys.down_arrow:
                index -= 1

            print(f'change top texture: {target_entity}: {target_entity.texture.path.stem} --> {target_texture_list[index]}')
            target_entity.texture = target_texture_list[index]
            for chunk in target_entity.children:
                chunk.texture = target_texture_list[index]

        # change side texture
        elif key in (Keys.right_arrow, Keys.left_arrow):
            target_entity = self.chunks_parent
            target_texture_list = self.side_texture_names
            if held_keys['shift']:
                target_entity = self.building_parent
                target_texture_list = self.side_texture_names_building

            index = 0
            if target_entity.shader_input['side_texture'] in target_texture_list:
                index = target_texture_list.index(target_entity.shader_input['side_texture'])
            if key == Keys.right_arrow:
                index += 1
            elif key == Keys.left_arrow:
                index -= 1

            print(f'change side texture: {target_entity.shader_input['side_texture']} --> {target_texture_list[index]}')
            target_entity.set_shader_input('side_texture', target_texture_list[index])
            for chunk in target_entity.children:
                chunk.set_shader_input('side_texture', target_texture_list[index])


    def update(self):
        if not held_keys['control'] and held_keys['shift'] and not mouse.right and (held_keys['q'] or held_keys['w'] or held_keys['e']):
            # x, y, z = [int(e) for e in self.gamepad_controls.get_position(relative_to=VOXEL_EDITOR)]
            # x, y, z = [int(e) for e in self.mouse_controls.get_position(relative_to=VOXEL_EDITOR)*Vec3(1,2,1)]
            x, y, z = [int(e) for e in self.mouse_controls.cursor.world_position]
            print(x,y,z)

            heights = []
            for x_offset in range(-3, 3):
                for z_offset in range(-3, 3):
                    true_x, true_z = x+x_offset, z+z_offset
                    if true_x < 0 or true_x+1 >= self.heightmap.width or true_z < 0 or true_z+1 >= self.heightmap.height:
                        print(true_x, true_z, 'not in range', self.heightmap.width, self.heightmap.height)
                    else:
                        heights.append(self.heightmap[true_x][true_z])

            if not heights:
                return

            average_height = sum(heights) / len(heights)
            print('average:', average_height)
            for z_offset in range(-3, 3):
                for x_offset in range(-3, 3):
                    true_x, true_z = x+x_offset, z+z_offset
                    brush_falloff = 1 - (distance_2d((0,0), (x_offset, z_offset)) / 4)

                    if true_x >= 0 and true_x+1 < self.size.X and true_z >= 0 and true_z+1 < self.size.Z:
                        if held_keys['e']:  # rise
                            self.heightmap[true_x][true_z] += self.strength * brush_falloff * time.dt
                            self.dirty_chunks[true_x//8][true_z//8] = True
                        elif held_keys['q']:    # lower
                            self.heightmap[true_x][true_z] -= self.strength * brush_falloff * time.dt
                            self.dirty_chunks[true_x//8][true_z//8] = True
                        elif held_keys['w']:   # smooth
                            self.heightmap[true_x][true_z] = lerp(self.heightmap[true_x][true_z], average_height, self.strength * brush_falloff * time.dt)
                            self.dirty_chunks[true_x//8][true_z//8] = True

                        self.heightmap[true_x][true_z] = clamp(self.heightmap[true_x][true_z], 0, 24)
            self.render()



def assert_Array2D_are_same_size(a, b, a_name='a', b_name='b', on_error=Exception):
    if on_error is Exception:
        def _raise_exception(error_message:str):
            raise Exception(error_message)
        on_error = _raise_exception

    if a.width != b.width or a.height != b.height:
        on_error(f'{a_name} and {b_name} are not same size: {a_name}:{a.width}x{a.height} {b_name}:{b.width}x{b.height}.')
    if a.width > b.width or a.height < b.height:
        on_error(f'cropping {a_name}, so might lose data')


def place_items(voxels, heightmap, item_list):
    instances = []
    for (x, y, z), value in enumerate_3d(voxels):
        if value <= 3:
            continue

        if value >= len(item_list):
            raise IndexError('value out of range:', value)

        if item_list[value] is None:
            continue

        if voxels.get(x, y-1, z) == 1:
            major_grid_offset = Vec3(int(x/SIZE)*SIZE, 0, int(z/SIZE)*SIZE)
            pos = major_grid_offset + Vec3(poly_grid[x][z].center.x, y, poly_grid[x][z].center.z)
        else:
            pos = Vec3(x+.5, y, z+.5)

        pos[1] += sample_bilinear(heightmap, pos.x, pos.z)

        if value == 8: # vase
            vase_list = item_list[value]
            r_index = item_instance.x * item_instance.y * item_instance.z
            item_index = math.floor(r_index%len(vase_list))
            item_instance = vase_list[item_index]()
            item_instance.rotation_y = r_index * 360
            item_instance.rotation_x = math.floor(item_instance.x%3) * 5
            item_instance.rotation_z = math.floor(item_instance.z%3) * 5
            pos[1] -= .04
        else:
            item_instance = item_list[value]()

        item_instance.position = pos
        instances.append(item_instance)

        if value == 6: # door, so face cardinal direction
            item_instance.look_at_xz(pos + (Vec3(x,pos.y,z)-Vec3(voxels.width/2, 0, voxels.depth/2)))
            item_instance.rotation_y = round_to_closest(item_instance.rotation_y, 90)

    return instances




if __name__ == '__main__':
    # exit()

    application.asset_folder = Path(__file__).parent.parent
    print('-----------------', 'current file', Path(__file__).parent.parent)
    print('------------', 'new asset folder:', application.asset_folder)

    app = Ursina(borderless=False)

    editor = Voroterra(Vec3(8,24,16))
    from voroterra_level_menu import LevelMenu
    level_menu = LevelMenu(level_folder=Path(__file__).parent.parent / 'levels', load_function=editor.load, new_function=editor.new)

    original_save_function = editor.save_as_voroterra_file
    def save_as_voroterra_file_and_save_coordinates(path):
        original_save_function(path)
        level_menu.levels[level_menu.current_coordinates.X][level_menu.current_coordinates.Y] = editor.save_menu.current_file.stem
        level_menu.save_coordinates()
    editor.save_as_voroterra_file = save_as_voroterra_file_and_save_coordinates

    def new_level():    # make a new level and automatically name it and save it
        editor.new()
        new_path = level_menu.level_folder / f'unnamed_{level_menu.current_coordinates.X}_{level_menu.current_coordinates.Y}.voroterra'
        editor.save_menu.current_file = new_path
        # editor.save_as_voroterra_file(new_path)

    level_menu.new_function = new_level
    # level_menu.goto_scene(3,2)


    import sys
    sys.path.append(str(Path(__file__).parent.parent.resolve()))
    from hyposolus.common import *


    from hyposolus.third_person_controller_old import ThirdPersonController
    player = ThirdPersonController(gravity=1, enabled=False, y=4.5, x=8, z=8, speed=10)
    # from ursina.scripts.noclip_mode import NoclipMode
    # player.add_script(NoclipMode())
    mouse.locked = False

    app.level_geometry = Entity(scale=4)

    from ursina.input_handler import get_combined_key
    def input(key):
        combined_key = get_combined_key(key)
        if key == 'tab':
            editor.edit_mode = not editor.edit_mode
            editor.scale = 1 if editor.edit_mode else 4
            player.enabled = not player.enabled
            editor.enabled = not editor.enabled

            destroy(app.level_geometry)
            app.level_geometry = Entity(scale=8)
            if player.enabled:
                buildings_clone = duplicate(editor.building_parent, parent=app.level_geometry)
                buildings_clone.collider = 'mesh'
                for c in editor.crystals_parent.children:
                    crystals_clone = duplicate(c, parent=app.level_geometry)
                # crystals_clone.collider = 'mesh'
                duplicate(editor.item_parent, parent=app.level_geometry)
                player.position = (VOXEL_EDITOR.mouse_controls.cursor.world_position*2) + Vec3(0,2,0)
                player.gravity = 0
                print('move player to:', VOXEL_EDITOR.mouse_controls.cursor.world_position)

                terrain_clone = duplicate(editor.chunks_parent, parent=app.level_geometry)
                editor.light.update_bounds()

                TEX_SCALE = Vec2(1/8/4)
                buildings_clone.texture_scale = TEX_SCALE
                buildings_clone.set_shader_input('side_texture_scale', TEX_SCALE)
                for e in terrain_clone.children:
                    e.texture_scale = TEX_SCALE
                    e.set_shader_input('side_texture_scale', TEX_SCALE)

                # # for chunk in terrain_clone.children:
                # #     duplicate(chunk, parent=terrain_clone)
                #     # if hasattr(chunk, 'grass_parents'):
                #     #     for grass in chunk.grass_parents:
                #     #         duplicate(grass, parent=terrain_clone, shader=grass.shader, texture=grass.texture)

                # # terrain_clone.scale *= 2
                # for e in terrain_clone.children:
                #     e.collider = 'mesh'
                #     texture_apsect_ratio = e.texture.width / e.texture.height
                #     e.texture_scale = Vec2(1/128, 1/128*texture_apsect_ratio)

            app.level_geometry.enabled = not editor.enabled

        if combined_key == 'control+d':
            destroy(editor.building_parent)
            editor.building_parent = None

    app.run()
