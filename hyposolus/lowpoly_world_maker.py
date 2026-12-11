from hyposolus import *
from hyposolus.voroterra.apply_blender_modifiers import apply_blender_modifiers, BlenderModifiers


# open level_coordinates.poml

def create_low_poly_version_of_level(level_name):
    terrain_mesh = load_model(f'{level_name}_terrain.ursinamesh')
    if terrain_mesh:
        terrain_mesh = apply_blender_modifiers(terrain_mesh, [
            # BlenderModifiers.remesh(mode='SHARP', octree_depth=8, scale=.2,
            #     # sharpness=0,
            #     remove_disconnected=False,
            #     # threshold=0
            # ),
            BlenderModifiers.decimate(.2),
            BlenderModifiers.triangulate(),
            BlenderModifiers.calculate_normals(),
            ],
        )

    buildings_mesh = load_model(f'{level_name}_buildings.ursinamesh')
    if buildings_mesh:
        buildings_mesh = apply_blender_modifiers(buildings_mesh, [
            BlenderModifiers.remesh(mode='BLOCKS', octree_depth=4, scale=.99,
                remove_disconnected=False,
                threshold=1
            ),
            BlenderModifiers.decimate(),
            BlenderModifiers.triangulate(),
            BlenderModifiers.calculate_normals(),
            ],
        )


    return terrain_mesh, buildings_mesh



if __name__ == '__main__':
    app = Ursina()
    from ursina import Button
    from ursina.shaders import normals_shader
    data = ppoml.ppoml_to_dict(Path('levels') / 'level_coordinates.ppoml')
    print(data)
    levels = ppoml.load_Array2D(data['coordinates'])
    world_bounds = Entity(model='wireframe_cube', color=color.white, scale=Vec3.one*8*64, origin=(-.5,-.5,-.5))
    # Entity.default_shader = lit_with_shadows_shader

    grid = Array2D(*levels.size)
    for (x,y), level_name in enumerate_2d(levels):
        pos = Vec3((x,0,y))* 64
        if level_name == 'None':
            Entity(model='cube', color=color.magenta, position=pos, scale=Vec3(32,1,32), origin=(-.5,-.5,-.5))
            continue

        grid[x][y] = Draggable(parent=scene, position=pos, text=level_name, model='wireframe_cube', color=color.green,  scale=32, origin=(-.5,-.5,-.5), text_size=5, tooltip=Tooltip(f'Generate low poly version of {level_name}', scale=.5), plane_direction=Vec3.up, require_key='control')
        grid[x][y].graphics = Entity(parent=grid[x][y], model=f'{level_name}_low', world_scale=1, color=hsv(0,0,lerp(0,1,y/8)))


        def _make_low_poly_version(level_name=level_name, x=x, y=y):
            if held_keys['control']:
                return

            low_poly_terrain, low_poly_buildings = create_low_poly_version_of_level(level_name)
            if not low_poly_terrain and not low_poly_buildings:
                return

            combine_parent = Entity()
            if low_poly_terrain is not None:
                Entity(parent=combine_parent, model=low_poly_terrain)
            if low_poly_buildings is not None:
                Entity(parent=combine_parent, model=low_poly_buildings)

            combine_parent.combine()
            combine_parent.model.uvs = []
            combine_parent.model.colors = []
            combine_parent.model.save(f'{level_name}_low.ursinamesh', vertex_decimal_limit=3)
            destroy(combine_parent)
            grid[x][y].graphics.model = None
            grid[x][y].graphics.model = f'{level_name}_low.ursinamesh'

        grid[x][y].on_click = _make_low_poly_version


    EditorCamera(position=Vec3(3.75,0,3.75)*64, model='cube')
    # DirectionalLight().look_at(Vec3(1,-1,.5))
    Sky()
    camera.fov = 110
    app.run()