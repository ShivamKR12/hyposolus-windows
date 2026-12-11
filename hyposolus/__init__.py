from hyposolus.common import *

from hyposolus.hyposolus_shader import hyposolus_shader
from hyposolus.portal_shader import portal_shader

from hyposolus import savesystem
from hyposolus.deal_damage import deal_damage
from hyposolus.hit_number import HitNumber


from hyposolus.spells import get_enemies_in_range
# import matcaps

import builtins
builtins.effect_primitives = load_blender_scene('effect_primitives', Path(__file__).parent, models_only=True, reload=0)

level_folder = (Path(__file__).parent / 'levels').resolve()


Texture.default_filtering = 'bilinear'
# Text.default_font = 'BerkshireSwash-Regular.ttf'
Text.default_font = 'Quicksand-Medium.ttf'
Text.default_font = 'Quicksand-Bold.ttf'

def apply_rebinds():
    input_handler.bind('right mouse down',          'blink')
    input_handler.bind('gamepad right shoulder',    'blink')
    input_handler.bind('left mouse down',           'attack')
    input_handler.bind('gamepad b',                 'attack')
    input_handler.bind('space',                     'jump')
    input_handler.bind('gamepad a',                 'jump')
    input_handler.bind('r',                         'hookshot')
    input_handler.bind('gamepad y',                 'hookshot')
    input_handler.bind('gamepad left shoulder',     'open spell menu')
    input_handler.bind('e',                         'open spell menu')
    input_handler.bind('gamepad left shoulder up',  'close spell menu')
    input_handler.bind('e up',                      'close spell menu')

    input_handler.bind('gamepad dpad down',         'scroll down')
    input_handler.bind('gamepad dpad up',           'scroll up')

    # input_handler.bind('gamepad_1 left stick x', 'gamepad left stick x')
    # input_handler.bind('gamepad_1 left stick y', 'gamepad left stick y')
    # input_handler.bind('gamepad_1 right stick x', 'gamepad right stick x')
    # input_handler.bind('gamepad_1 right stick y', 'gamepad right stick y')
    # input_handler.bind('gamepad_1 b',                 'attack')
    # input_handler.bind('gamepad_1 a',                 'jump')

    # camera movement on keyboard
    input_handler.bind('l', 'rotate camera right')
    input_handler.bind('j', 'rotate camera left')
    input_handler.bind('i', 'rotate camera upwards')
    input_handler.bind('k', 'rotate camera down')

    input_handler.bind('n', 'attack')
    input_handler.bind('b', 'blink')

    input_handler.bind('f', 'interact')
    input_handler.bind('k', 'open_spell_menu')
    input_handler.bind('h', 'open_perks_menu')
    # input_handler.bind_axis('arrow left', 'arrow_right', 'gamepad right stick')
apply_rebinds()





def dummy_func(*args, **kwargs):
    print('dummy func', *args, *kwargs)
# element_colors = {'crystal':color.white, 'sand':color.orange, 'sky':color.azure, 'sun':color.gold, 'dark':color.violet}
# = {'crystal':color.white, 'sand':color.orange, 'sky':color.azure, 'sun':color.gold, 'dark':color.violet}

# print('---------rebinds:')
# for key, value in input_handler.rebinds.items():
#     print(key, value)



if __name__ == '__main__':
    app = Ursina()

    def input(key):
        # print('got key:', key)
        if key == 'attack':
            print_on_screen('attack')

    # def update():
    #     print(held_keys['gamepad left stick x'])
    app.run()
