from hyposolus.common import *

if __name__ == '__main__':
    app = Ursina()



def reimport():
    # Entity(model='test_3_gi_test.blend')
    meshes = load_blender_scene('test_3_gi_test',
        reload=True, vertex_colors=False, models_only=True, uvs=False, normals=False,
        )
    # scene.scale = 1.75
    meshes['test.001'].generate_normals(smooth=False)
    meshes['test.001'].save('test_3_gi_test.bam')
# scene.test.collider = 'mesh'
if not load_model('test_3_gi_test.bam'):
    reimport()

def input(key):
    if key == 'f6':
        reimport()


from ursina.shaders import triplanar_shader, normals_shader, colored_lights_shader
level = Entity(model='test_3_gi_test.bam', scale=(8,8,4), rotation_x=-90, y=-4+.01,
    # shader=lit_with_shadows_shader,
    # shader=triplanar_shader,
    # shader=normals_shader,
    shader=colored_lights_shader,
    # texture='grass', texture_scale=Vec2(.1),
    collider='mesh',
    # shader_input=dict(side_texture=load_texture('eroded_stones_wall'), side_texture_scale=Vec2(.035)*2)
    shader_input=dict(side_texture=load_texture('eroded_stones_wall'), side_texture_scale=Vec2(.035)*2)
    )
level.set_shader_input('left_color', hsv(0,.2,1.25))
level.set_shader_input('right_color', hsv(20,.2,.25))
level.set_shader_input('front_color', hsv(50,.4,.1))
level.set_shader_input('back_color', hsv(20,.2,.1))
level.set_shader_input('top_color', hsv(70,1,1))
# level.model.generate()

sun = DirectionalLight(shadow_resolution=Vec2(2048*2))
sun.look_at(Vec3(-1,-1,0))
Sky(texture='sky_shadowbringers')
# from ursina.prefabs.first_person_controller import FirstPersonController
# player = FirstPersonController(gravity=1, speed=6, position=(4,2,4), jump_height=5)
Entity(model='plane', collider='box', scale=(1000,.1,1000), visible=False)
from player import Player
Player()

invoke(sun.update_bounds, level, delay=.1)

if __name__ == '__main__':
    app.run()
