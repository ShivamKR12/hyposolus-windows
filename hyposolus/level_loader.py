import builtins
from hyposolus.common import *
from hyposolus import level_folder, hyposolus_shader
from ursina import ButtonList, Color
from hyposolus.arena import TemporalCrystal
from hyposolus.enemy import Enemy
from hyposolus import enemies
from hyposolus.enemies import PinkSlime
from hyposolus.door import Door
from hyposolus.sky_generator import SkyGenerator
from hyposolus import items
from hyposolus.hookshot import HookshotTarget
from ursina.physics import PhysicsEntity, MeshCollider

SCALE = 8
TEX_SCALE = Vec2(1/8/4)

class LevelLoader(Entity):
    def __init__(self):
        super().__init__()
        self.load_menu = ButtonList({path.name : Func(self.goto_level, path.stem) for path in application.asset_folder.glob('**/*.voroterra')}, enabled=False)
        self.current_level = None
        self.current_coordinates:Vec2 = None
        self.level_parent = Entity(name='goto_level.level_parent', scale=SCALE)

        self.levels_grid:Array2D = None
        level_coordinates_file = level_folder / 'level_coordinates.py'
        if level_coordinates_file.exists():
            with level_coordinates_file.open('r') as file:
                text = file.read()
            scope_vars = dict(
                Array2D=Array2D,
                str=str,
                level_coordinates=None,
                )
            exec(text, {'__builtins__': {}, '__name__':'exec'}, scope_vars)
            self.levels_grid = scope_vars['level_coordinates']
        #     self.levels_grid = ppoml.load_Array2D(ppoml.ppoml_to_dict(level_folder / 'level_coordinates.ppoml')['coordinates'])

        self.low_res_world_parent = None
        # self.random = random.Random(1)

        builtins.GOTO_LEVEL = self.goto_level
        builtins.LEVEL_LOADER = self


    def input(self, key):
        combined_key = input_handler.get_combined_key(key)
        if key == 'tab':
            self.load_menu.enabled = True
            mouse.locked = False
        elif key == 'tab up':
            self.load_menu.enabled = False
            mouse.locked = True

        if combined_key == 'control+r':
            PLAYER.position = PLAYER.respawn_position
            PLAYER.enabled = True

        # if application.development_mode and combined_key == 'control+o':
        #     # open level in voroterra
    def make_low_res_world(self):
        if not self.levels_grid:
            print_warning('low res world not loaded')
            return
        # print('levels_grid:', self.levels_grid)
        self.low_res_levels = Array2D(*self.levels_grid.size, default_value=None)
        self.low_res_world_parent = Entity()

        for (x,y), level_name in enumerate_2d(self.levels_grid):
            pos = Vec3((x,0,y))* 64 * SCALE * 2 # * 2 for some extra spacing between levels
            if level_name == 'None':
                self.low_res_levels[x][y] = Entity(parent=self.low_res_world_parent, model='cube', color=color.magenta, position=pos, scale=Vec3(64*SCALE*.9,16,64*SCALE*.9), origin=(-.5,-.5,-.5), shader=hyposolus_shader)
                continue

            self.low_res_levels[x][y] = Entity(parent=self.low_res_world_parent,position=pos, model=f'{level_name}_low', scale=SCALE, color=hsv(0,0,lerp(0,1,y/8)), shader=hyposolus_shader)


    def clear(self):
        self.current_coordinates = None
        PLAYER.respawn_position = Vec3.zero
        destroy(self.level_parent)
        self.level_parent = None
        if hasattr(self, 'terrain_collider') and self.terrain_collider:
            destroy(self.terrain_collider)
        if hasattr(self, 'buildings') and self.buildings: #destroy doesn't currently destory all children, so call manually on self.buildings
            destroy(self.buildings)

        [destroy(e) for e in [e for e in Enemy.instances]]
        Enemy.instances.clear()


    def goto_level(self, path, can_reload_same=False, use_level_coordinates=True, enter_direction=Vec3.forward):
        if isinstance(path, Vec2):
            path = self.levels_grid[name.X][name.Y]

        if isinstance(path, str):
            path = (level_folder / path).with_suffix('.voroterra')

        if not isinstance(path, Path):
            raise Exception('file not found:', type(path), path)

        if not can_reload_same and path.stem == self.current_level:
            print_warning('trying to go to current level. set can_reload_same=True to allow this.')
            return

        self.clear()
        print(f'goto level: {self.current_level} --> {path}')
        self.level_parent = Entity(name='goto_leveler.level_parent', x=1, scale=SCALE)

        if self.low_res_world_parent is None:
            self.make_low_res_world()

        self.current_level = path.stem
        if use_level_coordinates:
            for (x,y), value in enumerate_2d(self.levels_grid):
                if value == self.current_level:
                    self.current_coordinates = Vec2(x,y)
            if self.current_coordinates is None:
                raise Exception('level not found in level_coordinates.py', self.current_level.stem)


        # try:
        with path.open('r') as file:
            text = file.read()
        from ursina import Color
        from hyposolus.voroterra.voroterra import decode_voxels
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
        # print('loaded new level format. level_info:', level_data)
        # except Exception as e:
        #     print('failed to load new level format:', e)
        #     level_data = ppoml.ppoml_to_dict(level_folder / f'{name}.voroterra')
        #     print('loaded old level format. level_info:', level_data)

        # print('level_info:\n', level_info)
        hyposolus_shader.default_input['shadow_color'] = level_data.get('shadow_color', Color(0,.5,1,.25))
        # hyposolus_shader.default_input['shadow_color'] = level_data.get('shadow_color', color.hex('#283ac49f'))
    # sky_gradient = eval(level_data['sky_gradient'])
        sky_generator = SkyGenerator(generate_on_init=False)
        sky_generator.gradient_editor.value = level_data['sky_gradient']
        sky_generator.generate()
        hyposolus_shader.sky_color = sky_generator.gradient_editor.gradient[-1].tint(.5)


        # move low res world and disable the section for this level
        if self.current_coordinates is not None:
            self.low_res_world_parent.position = -Vec3(self.current_coordinates.x, 0, self.current_coordinates.y) * 64 * SCALE * 2
            for (x,y), e in enumerate_2d(self.low_res_levels):
                e.enabled = False

            for direction in Vec2.compass_directions:
                island = self.low_res_levels.get(*(self.current_coordinates+direction))
                if island:
                    island.enabled = True
                    print('----', scene.fog_color)
                    island.set_shader_input('fog_color', color.rgba(*scene.fog_color.rgb, .5))

        terrain_mesh = load_model(f'{path.stem}_terrain', folder=application.asset_folder/'level_export')
        buildings_mesh = load_model(f'{path.stem}_buildings.ursinamesh', use_deepcopy=True, folder=application.asset_folder/'level_export')
        # crystals_mesh = load_model(f'{name}_crystals_{0}', folder=application.asset_folder/'level_export')
        collider_mesh = load_model(f'{path.stem}_collider.ursinamesh', use_deepcopy=True, folder=application.asset_folder/'level_export')


        if terrain_mesh and collider_mesh:
            PLAYER.enabled = False
            terrain = Entity(parent=self.level_parent, model=terrain_mesh, shader=hyposolus_shader, texture_scale=TEX_SCALE)
            self.terrain = terrain
            self.terrain_collider = PhysicsEntity(collider=MeshCollider(deepcopy(terrain_mesh)),
            #  model=copy(terrain_mesh), wireframe=True, color=color.blue,
                position=terrain.world_position, scale=terrain.world_scale, visible=False)
            # from ursina.scripts.chunk_mesh import chunk_mesh
            # chunk_size = 4
            # num_chunks = Vec2(5,7) * 2
            # chunks = chunk_mesh(collider_mesh, num_chunks, chunk_size)
            # from ursina import Grid, Mesh, flatten_list
            # # grid = Entity(parent=self.level_parent, model=Grid(*num_chunks), rotation_x=90, color=color.red, scale=num_chunks*chunk_size, origin=(-.5,-.5))
            # # from panda3d.core import BoundingBox
            # for (x,z), value in enumerate_2d(chunks):
            #     if not value:
            #         chunks[x][z] = Entity(parent=self.level_parent, model=None, color=color.random_color(), position=Vec3(x,0,z)*chunk_size, origin=(-.5,-.5,-.5), scale=chunk_size, visible=False)
            #         continue
            #     chunks[x][z] = Entity(parent=self.level_parent, model=Mesh(vertices=flatten_list(value)), color=color.random_color(),
            #     wireframe=True,
            #     collider='mesh', visible=1,
            #     )

            # from chunk_handler import ChunkHandler
            # if hasattr(self, 'chunk_handler'):
            #     destroy(self.chunk_handler)
            # self.chunk_handler = ChunkHandler(chunks, self.level_parent.scale_x*chunk_size, PLAYER, margin=.2, parent=self.level_parent)

            if buildings_mesh:
                buildings = PhysicsEntity(parent=self.level_parent, model=buildings_mesh, shader=hyposolus_shader, collider='mesh')
                self.buildings = buildings
                # self.buildings_collider = PhysicsEntity(parent=self.level_parent, model=copy(buildings_mesh), collider='mesh')

                # chunks = chunk_mesh(buildings_mesh, num_chunks, chunk_size)
                # for (x,z), value in enumerate_2d(chunks):
                #     if not value:
                #         chunks[x][z] = Entity(parent=self.level_parent, model=None, color=color.random_color(), position=Vec3(x,0,z)*chunk_size, origin=(-.5,-.5,-.5), scale=chunk_size, visible=False)
                #         continue
                #     chunks[x][z] = Entity(parent=self.level_parent, model=Mesh(vertices=flatten_list(value)), color=color.random_color(),
                #     # wireframe=True,
                #     # collider='mesh',
                #     # visible=1,
                #     )

                # from chunk_handler import ChunkHandler
                # if hasattr(self, 'chunk_handler_buildings'):
                #     destroy(self.chunk_handler_buildings)
                # self.chunk_handler_buildings = ChunkHandler(chunks, self.level_parent.scale_x*chunk_size, PLAYER, margin=.2, parent=self.level_parent)
                # # buildings.collider = 'mesh'

                buildings.texture = level_data['top_texture_buildings']
                buildings.texture_scale = TEX_SCALE * Vec2(1, buildings.texture.width/buildings.texture.height)
                buildings.texture.filtering = None
                buildings.set_shader_input('side_texture', level_data['side_texture_buildings'])
                buildings.set_shader_input('side_texture_scale', TEX_SCALE)
                # buildings.set_shader_input('heightmap', load_texture('grass_blend_map'))

            terrain.texture = level_data['top_texture']
            terrain.texture_scale = TEX_SCALE
            terrain.texture_scale = TEX_SCALE * Vec2(1, terrain.texture.width/terrain.texture.height)
            terrain.texture.filtering = None

            terrain.set_shader_input('side_texture', level_data['side_texture'])
            terrain.set_shader_input('side_texture_scale', TEX_SCALE)
            terrain.set_shader_input('heightmap', load_texture('grass_blend_map'))



            for f in (application.asset_folder/'level_export').glob(f'{path.stem}_crystals_part*'):
                if f.stem.endswith('collider'):
                    continue
                crystal_mesh = load_model(f'{f.stem}', folder=application.asset_folder/'level_export')
                # Entity(parent=self.level_parent, )
                # arena = TemporalCrystal(parent=self.level_parent, level_parent=self.level_parent, graphics=Entity(parent=self.level_parent, shader=matcap_shader, model=copy(crystal_mesh), texture='matcap_temporal_crystal', color=hyposolus_shader.sky_color.tint(.5)),
                #     enemies_to_spawn=[PinkSlime, PinkSlime, PinkSlime]
                # )
                Entity(parent=self.level_parent, shader=matcap_shader, model=copy(crystal_mesh), texture='matcap_temporal_crystal', color=hyposolus_shader.sky_color.tint(.5), collider='mesh')
                # arena.collider = MeshCollider(arena, crystal_mesh)


        # voxels = ppoml.decode_voxels(level_data['voxels'])
        voxels = level_data['voxels']
        self.size = voxels.size

        # heightmap = ppoml.load_Array2D(level_data['heightmap'], int)
        heightmap = level_data['heightmap']
        for (x, z), value in enumerate_2d(heightmap):
            heightmap[x][z] = value / 255 * 24

        from hyposolus.voroterra.voroterra import place_items
        print('    placing items...')
        item_instances = place_items(voxels, heightmap, [
            None,   # 0: air
            None,   # 1: terrain
            None,   # 2: buildingvo
            None,   # 3: crystal
            None,   # 4: challenge crystal
            HookshotTarget,
            Door,
            items.Chest,
            (items.Vase0, items.Vase1, items.Vase2),
            Func(Entity, name='save_point', model='diamond', color=color.yellow),
            Func(Entity, name='spawn_point', model='wireframe_cube', color=color.lime),

            enemies.SandSlime,
            enemies.LightningSlime,
            enemies.WaterSlime,

            enemies.CursedMonolith,
            enemies.CursedMonolith,
            enemies.CursedMonolith,
            ])

        self.doors = [None, None, None, None]
        for item_instance in item_instances:
            item_instance.parent = self.level_parent
            item_instance.scale /= self.level_parent.scale

            if isinstance(item_instance, Door):
                door_direction = Vec3(item_instance.forward.normalized()).XZ
                # choose which door to spawn at based on enter direction
                # print_warning('-aaaaaaaaaa', enter_direction.XYZ, Vec3(*item_instance.back.normalized()).XYZ, enter_direction.XYZ==Vec3(*item_instance.back.normalized()).XYZ)


                if use_level_coordinates:
                    print('    connecting door. current_coordinates:', self.current_coordinates, 'next_coord:', self.current_coordinates+door_direction)
                    next_coord = self.current_coordinates + door_direction
                    next_level_name = self.levels_grid[next_coord.X][next_coord.Y]
                    item_instance.next_level = next_level_name if next_level_name != 'None' else None
                    print('next level:', item_instance.next_level)
                    if door_direction == Vec2.up:
                        is_unlocked = SAVE_DATA['unlocked_doors'].get(*(self.current_coordinates)*Vec2(1,2)+Vec2(0,1))
                        self.doors[0] = item_instance
                    if door_direction == Vec2.right:
                        is_unlocked = SAVE_DATA['unlocked_doors'].get(*(self.current_coordinates)*Vec2(1,2))
                        self.doors[1] = item_instance
                    if door_direction == Vec2.down:
                        is_unlocked = SAVE_DATA['unlocked_doors'].get(*(self.current_coordinates+Vec2(0,-1))*Vec2(1,2)+Vec2(0,1))
                        self.doors[2] = item_instance
                    if door_direction == Vec2.left:
                        is_unlocked = SAVE_DATA['unlocked_doors'].get(*(self.current_coordinates+Vec2(-1,0))*Vec2(1,2))
                        self.doors[3] = item_instance
                    item_instance.active = is_unlocked
                    item_instance.barrier.enabled = not is_unlocked
                    # print(is_unlocked_right, is_unlocked_up)

            # elif isinstance(item_instance, items.Vase):
            #     r_index = item_instance.x * item_instance.y * item_instance.z
            #     # item_instance.model = f'vase_{math.floor(r_index%3)}'
            #     item_instance.rotation_y = r_index * 360
            #     item_instance.rotation_x = math.floor(item_instance.x%3) * 5
            #     item_instance.rotation_z = math.floor(item_instance.z%3) * 5
            #     item_instance.y -= .04

        door_index = (Vec3.back, Vec3.left, Vec3.forward, Vec3.right).index(enter_direction)
        print(f'entering from: {enter_direction}. spawn on door_index: {door_index}. {self.doors[door_index]}')
        if self.doors[door_index]:
            PLAYER.respawn_position = self.doors[door_index].world_position + (self.doors[door_index].back * 4)

        print(f'    finding spawn position. was: {PLAYER.respawn_position}')
        if PLAYER.respawn_position == Vec3.zero:
            PLAYER.respawn_position = (self.size * SCALE / 2)
            # first_door = [e for e in item_instances if isinstance(e, Door)][0]
            # PLAYER.respawn_position = first_door.world_position + (Vec3(*first_door.back.normalized())*4)



        if 'music' in level_data:
            print('set music:', level_data['music'])
            music_system.play(level_data['music'])


        scene.fog_color = sky_generator.gradient_editor.gradient[0]
        # scene.fog_color = color.red
        scene.fog_density = (10,400)


        # sun = DirectionalLight(parent=self.level_parent, shadow_map_resolution=Vec2(2048*2*2))
        # sun.look_at(level_data.get('sun_direction', Vec3.down))
        # sun.update_bounds(self.level_parent)

        # # shadow_bounds_box = Entity(model='wireframe_cube', scale=1, visible=1, always_on_top=True, shader=unlit_shader)
        # # def _update_shadows():
        # #     print('aaaaa')
        # #     shadow_bounds_box.world_position = PLAYER.world_position
        # #     sun.update_bounds(shadow_bounds_box)
        # # shadow_bounds_box.update = _update_shadows

        # sun.color = level_data.get('sun_color', color.white)
        self.level_parent.rotation = level_data.get('level_rotation', Vec3.zero)


        PLAYER.position = PLAYER.respawn_position
        PLAYER.look_in_direction(enter_direction)
        PLAYER.enabled = True
        PLAYER.ignore = True
        PLAYER.camera_controller.ignore = True
        PLAYER.reset_graphics()
        # base.graphicsEngine.renderFrame()
        invoke(setattr, PLAYER, 'ignore', False, delay=1, ignore_paused=True)
        invoke(setattr, PLAYER.camera_controller, 'ignore', False, delay=1, ignore_paused=True)


        if use_level_coordinates:
            SAVE_DATA['current_level_coordinates'] = self.current_coordinates
        return self.level_parent


instance = LevelLoader()


def voxelcast(x, z, voxels, heightmap=None):
    column = [voxels[x][y][z] for y in range(voxels.height) if voxels[x][y][z]]
    if not column:
        return None

    target_y = voxels.height
    for y in range(voxels.height-1, -1, -1):
        if voxels[x][y][z]:
            # print('-------------found ground', x, z, self.heightmap.width, self.heightmap.height)
            target_y = y + 1 + heightmap[x][z]
            break

    if voxels[x][y][z] == 1:
        major_grid_offset = Vec3(int(x/SIZE)*SIZE, 0, int(z/SIZE)*SIZE)
        pos = major_grid_offset + Vec3(poly_grid[x][z].center.x, target_y, poly_grid[x][z].center.z)
    else:
        pos = Vec3(x+.5, target_y, z+.5)

    return pos



if __name__ == '__main__':
    from ursina import Ursina
    from ursina.physics import physics_handler
    # physics_handler.show_debug = True
    app = Ursina(use_pstats=False)

    from hyposolus.player import Player
    player = Player()


    level_loader = LevelLoader()
    GOTO_LEVEL('sword', enter_direction=Vec3.left)


    def input(key):
        combined_key = input_handler.get_combined_key(key)
        if combined_key == 'control+shift+up arrow':
            GOTO_LEVEL('unnamed_0_0')
        if combined_key == 'control+shift+1':
            GOTO_LEVEL('spawn')

        if combined_key == 'o':
            print('overview camera')
            PLAYER.camera_controller.enabled = False
            camera.orthographic = True
            camera.fov = level_loader.size.z * SCALE
            camera.world_position = (level_loader.size * SCALE / 2) + Vec3(0,64,0)
            camera.world_rotation = Vec3(90,0,0)

        if combined_key == 'c':
            level_loader.clear()

        if combined_key == 'shift+w' and level_loader.doors[0]:
            PLAYER.world_position = level_loader.doors[0].world_position - (level_loader.doors[0].forward*4)

        if key == '+':
            WALLET['Sand'] += 4
    app.run()