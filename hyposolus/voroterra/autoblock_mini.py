from ursina import *
import sys
sys.path.append('..')
from hyposolus.hyposolus_shader import hyposolus_shader

from voxelpoke.autoblock import generate_codes_for, voxels_to_autoblock, rotate_code
directions = (
    # Vec(0,-1,1), Vec(-1,-1,0), Vec(0,-1,0), Vec(1,-1,0), Vec(0,-1,-1),
    # Vec3(-1,0,1), Vec3(0,0,1), Vec3(1,0,1), Vec3(-1,0,0), Vec3(0,0,0), Vec3(1,0,0), Vec3(-1,0,-1), Vec3(0,0,-1), Vec3(1,0,-1),
    # Vec(0,1,1), Vec(-1,1,0), Vec(0,1,0), Vec(1,1,0), Vec(0,1,-1),

    [Vec3(0,1,0), Vec3(0,-1,0)],  # up, down
    [Vec3(0,0,1), Vec3(1,0,1), Vec3(1,0,0), Vec3(1,0,-1), Vec3(0,0,-1), Vec3(-1,0,-1), Vec3(-1,0,0), Vec3(-1,0,1)],       # n, ne, e, se, s, sw, w, nw (easier to rotate)
    [Vec3(0,1,1), Vec3(1,1,1), Vec3(1,1,0), Vec3(1,1,-1), Vec3(0,1,-1), Vec3(-1,1,-1), Vec3(-1,1,0), Vec3(-1,1,1)],
    [Vec3(0,-1,1), Vec3(1,-1,1), Vec3(1,-1,0), Vec3(1,-1,-1), Vec3(0,-1,-1), Vec3(-1,-1,-1), Vec3(-1,-1,0), Vec3(-1,-1,1)],
    )

tileset = load_blender_scene('hyposolus_tileset', models_only=1,
    # reload=True,
    )


tile_mappings = {

    **generate_codes_for('01_11111111_????????_????????', 'top'),

    **generate_codes_for('11_111?0?11_111???11_111?????', 'wall_middle'),
    **generate_codes_for(rotate_code('11_11101111_11101111_10001111',-1), 'wall_middle'),
    **generate_codes_for(rotate_code('11_11111110_11111110_11111001',1), 'wall_middle'),

    **generate_codes_for('10_111?0?11_111?0?11_????????', 'wall_bottom'),

    **generate_codes_for('01_111?0?11_????????_????????', 'wall_top'),
    **generate_codes_for('11_11100011_11100000_11100011', 'wall_top'),
    **generate_codes_for('11_11110011_10000011_11110011', 'wall_top'),
    **generate_codes_for(rotate_code('11_10001111_00001110_10001111',-1), 'wall_top'),

    **generate_codes_for('01_10000011_00000000_10000011', 'corner_top'),
    **generate_codes_for('01_10010011_00000000_10010011', 'corner_top'),
    **generate_codes_for(rotate_code('01_00111000_00000110_00111000',2), 'corner_top'),
    **generate_codes_for(rotate_code('01_11100000_00011011_11100000',1), 'corner_top'),

    **generate_codes_for('10_10010011_10010011_01100000', 'corner_bottom'),
    **generate_codes_for('10_1?000011_1?000011_????????', 'corner_bottom'),
    **generate_codes_for(rotate_code('10_00111001_00111001_11000000',2), 'corner_bottom'),

    **generate_codes_for('11_1?000?11_????????_????????', 'corner_middle'),

    **generate_codes_for('01_11101111_????????_????????', 'inner_corner_top'),
    **generate_codes_for(rotate_code('11_11111110_00111000_11111110',2), 'inner_corner_top'),

    **generate_codes_for('10_11101111_11101111_00000000', 'inner_corner_bottom'),

    **generate_codes_for('11_11100011_11100011_11100000', 'corner_to_wall_bottom'),

    **generate_codes_for('10_11111111_11111111_00000000', 'bottom'),

    # **generate_codes_for('11_11101111_111?1111_????????', 'inner_corner'),

    # **generate_codes_for('11_??111111_111?0?11_????????', 'wall_to_floor'),
    # **generate_codes_for('11_11111111_1?000?11_11111111', 'wall_to_floor_corner'),
    # **generate_codes_for('11_1?111111_11101111_????????', 'wall_to_floor_inner_corner'),
    # **generate_codes_for('11_11111011_111?0011_????????', 'wall_to_edge_back_flipped'),
    # **generate_codes_for('11_111?0?11_1?000?11_????????', 'wall_to_edge'),
    # **generate_codes_for('11_111?0?11_111?000?_????????', 'wall_to_edge_flipped'),
    # **generate_codes_for('11_11101111_11100?11_????????', 'wall_to_edge_back'),
    # **generate_codes_for('11_11110011_11110011_11110000', 'wall_to_ceiling_corner'),

    # **generate_codes_for('10_111?0001_111?00?1_11??000?', 'bottom_corner_flipped'),
}
# print('tile_mappings:', tile_mappings)


def double_voxels(voxels):
    doubled_voxels = Array3D(voxels.width*2, voxels.height*2, voxels.depth*2)
    for (x,y,z), value in enumerate_3d(voxels):
        for x_offset in range(2):
            for y_offset in range(2):
                for z_offset in range(2):
                    doubled_voxels[(x*2)+x_offset][(y*2)+y_offset][(z*2)+z_offset] = value
    return doubled_voxels


if __name__ == '__main__':
    app = Ursina()

    # for e in tileset.children:
    #     e.shader = hyposolus_shader
    #     e.texture = 'brick'
    #     e.texture_scale = Vec2(3)
    #     e.set_shader_input('side_texture_scale', Vec2(3))

    voxels = Array3D(16,8,8)
    for y in range(5):
        voxels[4][y][4] = 1
    for y in range(2):
        voxels[3][y][4] = 1
        voxels[2][y][4] = 1
        voxels[2][y][3] = 1
    for y in range(4):
        voxels[3][y][5] = 1
        voxels[4][y][5] = 1
        voxels[1][y][5] = 1
        voxels[1][y][4] = 1

    for x in range(5):
        voxels[x][0][1] = 1
    for z in range(5):
        voxels[2][0][z] = 1

    voxels[2][3][5] = 1
    voxels[3][3][5] = 0
    voxels[3][3][4] = 1
    voxels[5][1][5] = 1

    for x in range(9,9+3):
        for z in range(3,3+3):
            voxels[x][0][z] = 1
    voxels[10][1][4] = 1


    doubled_voxels = double_voxels(voxels)
    application.asset_folder = application.asset_folder.parent
    e = Entity(model = voxels_to_autoblock(doubled_voxels, tileset, directions, tile_mappings,
            # tileset_prefix='round_'
            tileset_prefix='round_', fallback_model=load_model('cube', use_deepcopy=True)
           ),
        material=dict(shader=hyposolus_shader, texture='grass', texture_scale=Vec2(1/3), side_texture_scale=Vec2(.5), side_texture='sand_tiles')
    )
    e.model.generate_normals(smooth=False)


    e.collider = 'mesh'
    from voxelpoke.autoblock import Inspector
    Inspector(doubled_voxels, directions)
    # you can use tileset prefix when you have multiple tilesets in one file
    Sky()
    EditorCamera()
    app.run()