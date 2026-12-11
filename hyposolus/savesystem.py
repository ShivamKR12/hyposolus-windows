from ursina.string_utilities import print_warning
from ursina.array_tools import Array2D
from ursina import Vec2
import builtins
from pathlib import Path
from platformdirs import user_data_dir
from hyposolus import spells
from hyposolus import perks

APP_NAME = "Hyposolus"
APP_AUTHOR = "AmlandInteractive"  # optional, only used on Windows
save_dir = Path(user_data_dir(APP_NAME, APP_AUTHOR))

builtins.SAVE_DATA = dict(
equipped_perks = Array2D.from_string('''\
000000000000
000000000000
000000000000
000000000000
000000000000
000000000000
000000000000
000000000000
000000000000
000000000000
''', split_lines_on='', convert_to_type=int),
unlocked_spells = Array2D.from_string('''\
00100000
00100000
00010110
00000000
00000000
11111111
00000000
00000000
''', split_lines_on='', convert_to_type=int),
equipped_spells = ['SandShield', 'Reflect', 'ShadowStep', 'CrystalBarrier', 'Brace', 'HealingRain', 'CloudArmor'],
spell_loadouts = Array2D.from_string('''\
None,None,None,None,None,None,None
'SandShield','Reflect',None,None,'Brace',None,None
'SandShield','Reflect','DarkPact','CrystalShield','Brace','HealingBurst','Slide'
'MistSlash','Kusanagi',None,None,None,None,None
'''),
current_level_coordinates = Vec2(0,0),
# blink_distance = 16,
# blink_cooldown = .2,
# blink_recharge_rate = 2,
# max_blinks = 3,
unlocked_currencies = ['sand', 'sun', 'shadow', 'storm', 'storm_shard'],
unlocked_doors = Array2D.from_string('''\
00000000
00000000
00000000
00000000
00000000
00000000
00000000
00000000
00000000
00000000
00000000
00100000
00000000
00000000
00000000
00000000
''', split_lines_on='', convert_to_type=int),
)

current_save_file = 'save_1.py'
def save():
    # spell_loadouts_as_string = SAVE_DATA['spell_loadouts'].to_string()
    # try:
    #     equipped_spells = [f'\'{e.name}\'' for e in SPELL_BAR.spells]
    # except:
    #     equipped_spells = [None for i in range(7)]

    text = f"""\
save_data = dict(
equipped_perks = Array2D.from_string('''\\
{SAVE_DATA['equipped_perks'].to_string()}
''', split_lines_on='', convert_to_type=int),
unlocked_spells = Array2D.from_string('''\\
{SAVE_DATA['unlocked_spells'].to_string()}
''', split_lines_on='', convert_to_type=int),
equipped_spells = {[f'\'{e.__name__}\'' if e else '?' for e in SPELL_BAR.spells]},
current_level_coordinates = Vec2(0,0),
unlocked_currencies = {globals().get("WALLET").unlocked_currencies if "WALLET" in globals() else SAVE_DATA["unlocked_currencies"]},
unlocked_doors = Array2D.from_string('''\\
{SAVE_DATA['unlocked_doors'].to_string()}
''', split_lines_on='', convert_to_type=int),
)
"""
    print('save to file:\n', text)

    save_dir.mkdir(parents=True, exist_ok=True)
    save_file = save_dir / current_save_file

    # with(open(f'{current_save_file}.py', 'w')) as file:
    with save_file.open('w') as file:
        file.write(text)
        print('saved to:', save_file)




def load(savefile_name=None):
    global SAVE_DATA
    if not savefile_name:
        savefile_name = current_save_file
    save_file = save_dir / savefile_name
    if not save_file.exists():
        save()

    print('load save file from path:', save_file.resolve())
    with save_file.open('r') as f:
        data = f.read()

    scope_vars = dict(
        dict=dict,
        Array2D=Array2D,
        Vec2=Vec2,
        int=int,
        )

    exec(data, {'__builtins__': {}, '__name__':'exec'}, scope_vars)
    SAVE_DATA = scope_vars['save_data']
    # print('loaded savedata:', SAVE_DATA)
    # print(SAVE_DATA['unlocked_spells'].to_string())
    print(SAVE_DATA['equipped_perks'].to_string())

    from hyposolus import level_loader
    LEVEL_LOADER.current_coordinates = SAVE_DATA['current_level_coordinates']
    # apply
    if not getattr(builtins, 'PLAYER', None):
        print_warning('PLAYER not instantiated, so cant apply loaded save data to it.')
    else:
        print('load equipped spells:', SAVE_DATA['equipped_spells'])
        _spells = []
        for e in SAVE_DATA['equipped_spells']:
            s = spells.all_spells.get(e, None)
            if s is None:
                print('couldnt load spell:', e)
                _spells.append(None)
                continue
            _spells.append(s)

        PLAYER.ui.spell_bar.spells = _spells

    PLAYER.perks_menu.equipped_perks = SAVE_DATA['equipped_perks']
    perks.apply_perks()

    # from hyposolus.spell_menu import SpellMenu
    # # print('aaaaaaaaaaaaaaaaaaaaaaa', SpellMenu, SpellMenu.instance)
    # if SpellMenu.instance is None:
    #     print_warning('cant load unlocked spells, SpellMenu not instantiatied yet')
    # else:
    #     print('unlock spells')
    #     SpellMenu.instance.unlocked_spells = SAVE_DATA['unlocked_spells']


    # if not getattr(builtins, 'WALLET', None):
    #     print_warning('WALLET not instantiated, so cant apply loaded save data to it.')
    # else:
    #     print('unlock currencies:', SAVE_DATA['unlocked_currencies'])
    #     WALLET.unlocked_currencies = SAVE_DATA['unlocked_currencies']




if __name__ == '__main__':
    from ursina import *
    from ursina.physics import PhysicsEntity
    app = Ursina()
    Text(origin=(0,0), text='press control+d to load default save')
    # default_save = """\
# save_data = dict(
# unlocked_spells = Array2D.from_string('''\
# 00100000
# 00100000
# 00010110
# 00000000
# 00000000
# 11111111
# 00000000
# 00000000
# ''', split_lines_on='', convert_to_type=int),
# equipped_spells = ['SandShield', 'Reflect', 'DarkPact', 'CrystalShield', 'Brace', 'HealingBurst', 'Slide'],
# spell_loadouts = Array2D.from_string('''\
# None,None,None,None,None,None,None
# 'SandShield','Reflect',None,None,'Brace',None,None
# 'SandShield','Reflect','DarkPact','CrystalShield','Brace','HealingBurst','Slide'
# 'MistSlash','Kusanagi',None,None,None,None,None
# '''),
# current_level_coordinates = Vec2(0,0),
# blink_distance = 6,
# blink_cooldown = .2,
# blink_recharge_rate = 2,
# max_blinks = 3,
# unlocked_currencies = ['sand', 'sun', 'shadow', 'storm', 'storm_shard'],
# )
# """

    def input(key):
        combined_key = input_handler.get_combined_key(key)
        # if combined_key == 'control+d':
        #     load(default_save)
        #     print('loaded default save')
        if combined_key == 'control+s':
            save()

        elif combined_key == 'control+l':
            load()

    from hyposolus.player import Player
    PhysicsEntity(model='plane', scale=10, collider='box')
    player = Player()
    from hyposolus import level_loader
    # from spell_menu import SpellMenu
    # SpellMenu()

    WALLET.unlocked_currencies

    app.run()
