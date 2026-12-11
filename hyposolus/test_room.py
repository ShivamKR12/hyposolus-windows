from ursina import *
from hyposolus.common import *
from player import Player
app = Ursina(forced_aspect_ratio=16/9, borderless=False)
savesystem.load()
from pause_menu import PauseMenu
PauseMenu()

player = Player()

from hyposolus.enemy import Enemy

def spawn_enemies():
    for i in range(4):
        @after(random.random())
        def spawn():
            enemy = Enemy(target=player, position=(random.uniform(5,10),0,random.uniform(5,10)), )

# sun = DirectionalLight()
# sun.look_at(Vec3(1,-1,3))
# ground = Entity(model='plane', scale=64, texture='grass', texture_scale=Vec2(4), color=color.white, collider='box', shader=lit_with_shadows_shader, name='ground')
# print('------', effect_primitives)
def input(key):
    if key == 'c':
        spawn_enemies()

camera.fov = 100

from hyposolus_shader import hyposolus_shader
level_geometry = Entity(model='cube',
    origin_y=-.5,
    collider='box',
    # texture='grass.png',
    scale=64,
    flipped_faces=0,
    shader=hyposolus_shader,
    texture_scale=Vec2(.01),
    # shader_input={
    #     'side_texture': load_texture('dirt_wall_round'),
    #     'side_texture_scale': Vec2(.1),
    #     'heightmap': load_texture('grass_blend_map'),
    #     'top_color': hsv(0,0,.95),
    # }
)
Entity(model='sphere', scale=8, y=5, color=color.gray)
# level_geometry.model.generate_normals(True)
def update():
    level_geometry.set_shader_input('camera_world_position', camera.world_position)

Sky(texture='sky_shadowbringers')
# music = Audio('sure_on_this_shining_night', loop=True)
# player.enabled = False
from spell_menu import SpellMenu
SpellMenu()
# window.fullscreen=True

music = Audio('wind', loop=True)
app.run()
