from ursina import *
import json
import ppoml


class LevelMenu(Entity):
    def __init__(self, level_folder, load_function, new_function, **kwargs):
        super().__init__(parent=camera.ui, **kwargs)
        self.level_folder = level_folder
        self.load_function = load_function
        self.new_function = new_function
        self.current_coordinates = None

        self.menu = Entity(parent=self, model=Quad(radius=.05), color=color.black,
            scale=.2,
            origin=(.5,0),
            position=window.right,
            collider='box')
        self.menu.grid = Entity(parent=self.menu, model=Grid(8,8), z=-1, origin=self.menu.origin, color=color.dark_gray)
        self.content_renderer = Entity(parent=self.menu, scale=1/8, position=(-1,-.5,-1), model=Mesh(), color='#222222') # scales the content so I can set the position as (x,y) instead of (-1+(x/8),-.5+(y/8))
        self.cursor = Entity(parent=self.content_renderer, model='quad', color=color.lime, origin=(-.5,-.5), z=-2, alpha=.5)
        self.hover_text = Text(parent=self.cursor, origin=(.5,-.5), text='0123456789', world_scale=15, position=(1,1,-1), color=color.magenta)
        self.current_scene_indicator = Entity(parent=self.content_renderer, model='circle', color=color.azure, origin=(-.5,-.5), z=-1, enabled=False)
        self.current_scene_label = Text(parent=self.menu, x=-1, y=-.5, text='current scene:', z=-10, scale=2.5)

        self.drag_from = None
        self.dragging_indicator = Entity(parent=self.content_renderer, model='quad', color=color.azure, origin=(-.5,-.5), z=-1, scale=(.2,1), origin_y=-.5, enabled=1)
        # self.tabs = [Button(parent=self.menu, scale=(1/4,1/8), position=(-1+(i/4),.5), origin=(-.5,-.5), color=color.hsv(90*i,.5,.3)) for i in range(4)]

        self.rename_handler = Entity()
        def _input(key):
            if not self.rename_menu.enabled and key == 'f2':
                self.rename_menu.enabled = True
            elif self.rename_menu.enabled and key == 'escape':
                self.rename_menu.enabled = False
                return True
        self.rename_handler.input = _input

        self.rename_menu = WindowPanel(loose_parent=self, title='Rename Level', y=.1, popup=True, enabled=False)
        # self.rename_menu.name_field = InputField(parent=self.rename_menu, enabled=False, default_value='enter name')
        self.rename_menu.name_field = InputField(default_value='', character_limit=40, submit_on=['enter', ], on_submit=Func(self.rename_current_level), color=color.black, add_to_scene_entities=False)
        scene.entities.insert(0, self.rename_menu.name_field)   # add input field to the start of the enitty list, so it can eat inputs before triggering other actions, like when typing 'g'

        self.rename_menu.confirm_button = Button(parent=self.rename_menu, text='Rename', color=color.azure, on_click=self.rename_menu.name_field.on_submit)
        self.rename_menu.content = [self.rename_menu.name_field, self.rename_menu.confirm_button]
        self.rename_menu.layout()

        self.levels = Array2D(8,8, default_value=None)
        self.load_scenes()
        self.draw()


    @property
    def current_level(self):
        if not self.current_coordinates:
            return None
        current_level_name = self.levels[self.current_coordinates.X][self.current_coordinates.Y]
        file_path = self.level_folder / f'{current_level_name}.voroterra'
        return file_path


    def rename_current_level(self):
        if not self.current_coordinates:
            print('cant rename, no current coordinates, so cant get current level')
            return
        if not self.rename_menu.name_field.text:
            print('cant rename, name is empty')
            return


        original_file_path = self.current_level
        new_file_path = self.level_folder / f'{self.rename_menu.name_field.text}.voroterra'

        print('rename level:', original_file_path, '->', new_file_path)
        original_file_path.rename(new_file_path)
        self.levels[self.current_coordinates.X][self.current_coordinates.Y] = new_file_path.stem
        self.save_coordinates()


    def load_scenes(self):
        print('level_folder:', self.level_folder)
        level_coordinates_file = self.level_folder / 'level_coordinates.py'
        if level_coordinates_file.exists():
            with level_coordinates_file.open('r') as file:
                text = file.read()
            scope_vars = dict(
                Array2D=Array2D,
                str=str,
                level_coordinates=None,
                )
            exec(text, {'__builtins__': {}, '__name__':'exec'}, scope_vars)
            self.levels = scope_vars['level_coordinates']
        for (x, y), level_name in enumerate_2d(self.levels):
            if level_name == 'None':
                self.levels[x][y] = None


    def save_coordinates(self):
        new_file_content = f"""\
level_coordinates = Array2D.from_string('''\\
{self.levels.to_string(separator=', ')}
''', split_lines_on=',', convert_to_type=str)
"""
        print('save coords:', new_file_content)
        with (self.level_folder / 'level_coordinates.py').open('w') as file:
            file.write(new_file_content)


    def draw(self):
        if not hasattr(self, 'quad_vertices'):
            self.quad_vertices = load_model('quad', application.internal_models_compressed_folder, use_deepcopy=True).vertices
            self.quad_vertices = [Vec3(*e)*.75 for e in self.quad_vertices]

        self.content_renderer.model.clear()
        for x in range(8):
            for y in range(8):
                if self.levels[x][y] is not None:
                    self.content_renderer.model.vertices += [Vec3(*v)+Vec3(x+.5,y+.5,0) for v in self.quad_vertices]

        self.content_renderer.model.generate()


    def update(self):
        self.cursor.enabled = self.menu.hovered
        if self.menu.hovered:
            grid_pos = Vec2(*[floor((mouse.point.x+1) * 8), floor((mouse.point.y+.5) * 8)])
            self.cursor.position = grid_pos
            if self.levels[grid_pos.X][grid_pos.Y] is not None:
                self.hover_text.text = self.levels[grid_pos.X][grid_pos.Y]
                self.hover_text.enabled = True
            else:
                self.hover_text.enabled = False

            if self.drag_from is not None:
                self.dragging_indicator.position = self.drag_from
                self.dragging_indicator.scale_y = distance_2d(self.drag_from, grid_pos)
                self.dragging_indicator.look_at_xy(grid_pos)

    def input(self, key):
        combined_key = input_handler.get_combined_key(key)
        if combined_key == 'shift+m':
            self.menu.enabled = not self.menu.enabled

        if combined_key == 'shift+s':
            print('SSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS')
            self.save_coordinates()


        # if key == 'left mouse down' and self.menu.hovered:
        #     self.click_start_pos = [int((mouse.point.x+1) * 8), int((mouse.point.y+.5) * 8)]

        if self.menu.hovered:
            x, y = [int((mouse.point.x+1) * 8), int((mouse.point.y+.5) * 8)]
            # start_x, start_y = self.click_start_pos
            #
            # if x != start_x or y != start_y: # move scene
            #     print(f'move scene at {start_x},{start_y} to {x},{y}')
            #     scene_a = LEVEL_EDITOR.scenes[start_x][start_y]
            #     scene_a.coordinates = (x,y)
            #     scene_a.name = scene_a.name.split('[')[0] + f'[{x},{y}]'
            #     if scene_a.path:
            #         scene_a.path = scene_a.path.parent / (scene_a.name + '.py')
            #
            #     scene_b = LEVEL_EDITOR.scenes[x][y]
            #     scene_b.coordinates = (start_x, start_y)
            #     scene_b.name = scene_a.name.split('[')[0] + f'[{start_x},{start_y}]'
            #     if scene_b.path:
            #         scene_b.path = scene_b.path.parent / (scene_b.name + '.py')
            #
            #     # swap scenes
            #     LEVEL_EDITOR.scenes[self.click_start_pos[0]][self.click_start_pos[1]], LEVEL_EDITOR.scenes[x][y] = LEVEL_EDITOR.scenes[x][y], LEVEL_EDITOR.scenes[self.click_start_pos[0]][self.click_start_pos[1]]
            #
            #     self.draw()
            #     return
            # print(x, y)
            if combined_key == 'left mouse down':
                self.goto_scene(x, y)


            elif combined_key == 'control+left mouse down': # append
                LEVEL_EDITOR.scenes[x][y].load()

            elif combined_key == 'alt+left mouse down': # remove
                LEVEL_EDITOR.scenes[x][y].unload()

            elif combined_key == 'shift+left mouse down': # move
                print('move from', x, y)
                self.dragging_indicator.position = (x,y)
                self.dragging_indicator.enabled = True
                self.drag_from = Vec2(x, y)

            elif key == 'left mouse up' and self.drag_from is not None:
                print('move to', x, y)
                self.levels[self.drag_from.X][self.drag_from.Y], self.levels[x][y] = self.levels[x][y], self.levels[self.drag_from.X][self.drag_from.Y] # swap
                self.drag_from = None
                self.draw()

        # hotkeys for loading neighbour levels
        if held_keys['shift'] and held_keys['alt'] and key in 'wasd':
            if self.current_coordinates is None:
                print('current_coordinates is:', self.current_coordinates)
                return

            coords = copy(self.current_coordinates)

            if key == 'd': coords[0] += 1
            if key == 'a': coords[0] -= 1
            if key == 'w': coords[1] += 1
            if key == 's': coords[1] -= 1
            coords[0] = clamp(coords[0], 0, 8)
            coords[1] = clamp(coords[1], 0, 8)
            self.goto_scene(coords.X, coords.Y)


    def goto_scene(self, x, y):
        self.current_coordinates = Vec2(x, y)
        self.current_scene_indicator.enabled = True
        self.current_scene_indicator.position = (x,y)
        self.current_scene_label.text = self.levels[x][y] if self.levels[x][y] else 'None'
        self.draw()
        if self.levels[x][y] is not None:
            try:
                self.load_function(self.level_folder / f'{self.levels[x][y]}.voroterra')
            except Exception as e:
                print(f'Error in scene: {self.levels[x][y]}.voroterra:')
                raise e
        else:
            self.new_function()

        return self.levels[x][y]

if __name__ == '__main__':
    app = Ursina()
    from voroterra import Voroterra
    application.asset_folder = Path(__file__).parent.parent
    editor = Voroterra(Vec3(16))


    level_menu = LevelMenu(level_folder=Path(__file__).parent.parent / 'levels', load_function=editor.load, new_function=None)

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

    def input(key):
        combined_key = input_handler.get_combined_key(key)
        if combined_key == 'control+c':
            current_level = level_menu.current_level
            if current_level is None:
                return

            print('current_level')
            data = ppoml.ppoml_to_dict(current_level)

            if 'voxels' in data:
                # print(data)
                voxels = ppoml.decode_voxels(data['voxels'])
                print(voxels.width, voxels.height, voxels.depth)

                buildings_grid = data.get('buildings_grid', None)
                if buildings_grid:
                    buildings_grid = ppoml.decode_voxels(buildings_grid)
                    for (x,y,z), value in enumerate_3d(buildings_grid):
                        if value and voxels[x][y][z]:
                            voxels[x][y][z] = 2

                crystals_grid = data.get('crystals_grid', None)
                if crystals_grid:
                    crystals_grid = ppoml.decode_voxels(crystals_grid)
                    for (x,y,z), value in enumerate_3d(crystals_grid):
                        if value and voxels[x][y][z]:
                            voxels[x][y][z] = 3
                # del data['buildings_grid']
                voxels = ppoml.encode_voxels(voxels)
                data['voxels'] = voxels

            for key in ('voxels', 'buildings_grid', 'crystals_grid'):
                if key in data:
                    del data[key]


            with current_level.open('w') as f:
                upgraded_file = ppoml.dict_to_ppoml(data)
                print(upgraded_file)
                f.write(upgraded_file)



    app.run()