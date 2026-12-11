import fileinput
# import cProfile

# profiler = cProfile.Profile()
# profiler.enable()
from ursina import texture_importer
# texture_importer.textureless=True
# texture_importer.use_thumbhash = True

from hyposolus import *
from hyposolus.player import Player
import sys
# sys.path.append(str(Path(__file__).parent / 'voroterra'))

app = Ursina(forced_aspect_ratio=16/9, borderless=False, size=(1920,1080))
# from ursina.shaders import fxaa_shader
# camera.shader = fxaa_shader
# from ursina.shaders import ssao_shader
# camera.shader = ssao_shader
camera.fov = 100

player = Player(position=(8,8,8))
from hyposolus.pause_menu import PauseMenu
pause_menu = PauseMenu()

from hyposolus.spell_menu import SpellMenu
SpellMenu()

from hyposolus import level_loader
savesystem.load('save_1.py')
GOTO_LEVEL('spawn')

# music_system.play_ambiance('139337__felixblume__wind-is-blowing-in-the-grass-of-a-patagonian-plain-wind-is-blowing-in-the-trees-in-background-tierra-del-fuego-argentina')
# GOTO_LEVEL(SAVE_DATA['current_leveaaal_coordinates'])


# # ground = Entity(model='plane', scale=256, texture='grass', texture_scale=Vec2(16), color=color.white, collider='box', shader=lit_with_shadows_shader, name='ground', visible=False)
# from sky_generator import SkyGenerator
# sky_generator = SkyGenerator()
# sky_generator.gradient_editor.value_setter({'0': '#128e93ff', '31': '#ecc83bff'})
# # sky_generator.gradient_editor.position = window.bottom_left + Vec2(.35,.1)
# # sky_generator.gradient_editor.scale = .5
# sky_generator.gradient_editor.enabled = False
# sky_generator.generate()




def input(key):
    combined_key = input_handler.get_combined_key(key)
    # print('--', key)
    # if key == 'r':
    #     shield = Entity(model=Mesh(effect_primitives['icosphere_1'].vertices, mode='line', thickness=2), parent=player, y=.5, color=color.azure, scale=1.5, unlit=True)
    #     shield.anima ('rotation_y', 360, loop=True, curve=curve.linear, duration=10)
    #     # shield.animate_scale(1.6, loop=True, curve=curve.in_out_expo_boomerang, duration=.5)

    #     def shield_update():    # rainbow
    #         shield.color = hsv((time.time()*250)%360, .8, .8)

    #     shield.update = shield_update

    # if key == 't':
    #     app.ring_anim = Animation('ring_spinning.gif', parent=camera.ui, scale=.25)

    # if key == 'tab':
    #     set_edit_mode(not app.EDITOR_MODE)

    if key == 'p':
        if PLAYER.speed_multiplier == 1:
            PLAYER.speed_multiplier = 5
        else:
            PLAYER.speed_multiplier = 1

    if key == 'i':
        PLAYER.speed = 5

    if held_keys['control'] and key == 'e':
        PLAYER.y += 5

    if combined_key == 'control+shift+alt+g':
        sky_generator.gradient_editor.enabled = not sky_generator.gradient_editor.enabled

    if combined_key == 'control+k':
        destroy(goto_leveler.level_parent)


# window.size = Vec2(1920,1080)
# window.position = (0,0)

# music_system.play('north_star')

def update():
    PLAYER.y = max(PLAYER.y, 0)

    # print(music_system.current_track)
    # hyposolus_shader.sky_color = sky_generator.gradient_editor.value['31'].tint(.5)

# profiler.disable()
# # profiler.print_stats(sort='time')
# import pstats
# stats = pstats.Stats(profiler)
# stats.strip_dirs()  # Remove long file paths for clarity
# stats.sort_stats("cumulative").print_stats(20)  # Show top 20 by cumulative time

app.run()
