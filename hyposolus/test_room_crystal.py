from ursina import *
from ursina.shaders import triplanar_shader
from hyposolus.common import *
from player import Player
from hyposolus_shader import hyposolus_shader


app = Ursina()


magic_crystal = Entity(model='magic_crystal', shader=triplanar_shader, texture='star_gem.png', texture_scale=Vec2(.2,.4)*.1, scale=1, y=5,
    shader_input=dict(side_texture=load_texture('star_gem'), side_texture_scale=Vec2(.2,.4)*.1), )

ground = Entity(model=Plane((64,64)), scale=128, collider='box', texture='grass')
player = Player(speed=20)
player.speed=20

Sky(texture='sky_shadowbringers')
app.run()
