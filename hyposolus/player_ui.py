from hyposolus.common import *

from ursina.prefabs.health_bar import HealthBar
from hyposolus.spell_bar import SpellBar
from hyposolus.spells import *

class PlayerUI(Entity):
    def __init__(self, **kwargs):
        super().__init__(self, parent=camera.ui, y=-.5, **kwargs)
        self.hp_bar = HealthBar(name='PlayerUI.hp_bar', parent=self, position=(-.25,.138), scale=(.5,.025),
            # text_color=color._232,
            color=hsv(0,0,.1),
            # bar_color=color.azure,
            bar_color=hsv(0,0,.9),
            text_color=hsv(0,0,.2),
            )
        self.mana_bar = HealthBar(name='PlayerUI.mana_bar', parent=self, position=(-.25,.111), scale=(.5,.015), text_size=.5,  max_value=32, value=16,
            color=hsv(0,0,.8,.5),
            bar_color=hsv(0,0,.05),
            text_color=hsv(0,0,.8),
            # bar_color=hsv(200, 1, .9),
            )
        self.xp_bar = HealthBar(name='PlayerUI.xp_bar', parent=self, position=(-.5*camera.aspect_ratio,0,-2), origin=(-.5,-.5), scale=(camera.aspect_ratio, .0125), show_text=True, text_size=.35, text_origin=(-.495,0), max_value=1000,
            # bar_color=color.orange
            color=color.hex('#0c0c0c'),
            bar_color=color.hex('#d236d2'),
            text_color=color.hex('#ffffff'),
            animation_duration=.25,
            value=100,
            )

        self.hp_bar.value = 85
        self.mana_bar.value = 20
        # self.xp_bar.value = 85

        self.spell_bar = SpellBar(loose_parent=self, y=.015)
        # self.spell_bar.spells = [Reflect, SandShield, SkyAbsorb, CrystalBlade, MistSlash, Kusanagi, HealingRain, Dash]
        self.stats_menu = Text(loose_parent=self, text='''1\n2\n3\n4\n5
            ''', position=window.bottom_left+Vec3(.05,.05), origin=(-.5,-.5), enabled=True)


        self.level_indicator = Button(parent=self, model='circle', color=color.hex('#d236d2'), scale=.025, text_size=.5, text_color=color.white, text='00', position=Vec2((-.5*camera.aspect_ratio)+.02, .03))


if __name__ == '__main__':
    app = Ursina()
    # app = Ursina(borderless=False, size=(1920,1080), position=(2500,200))
    bg = Entity(model='quad', texture='shore', parent=camera, scale=Vec2(16/9, 1)*2, z=1, color=color.gray)
    # camera.orthographic = True
    # camera.fov = 1

    # from hyposolus.player import Player
    # Player(gravity=0)
    # window.always_on_top = True
    player_ui = PlayerUI()


    # from spells import buffs
    # for b in buffs:
    #     PLAYER.add_buff(b(PLAYER))
    app.run()
