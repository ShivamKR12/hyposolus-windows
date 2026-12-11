from hyposolus.common import *
from hyposolus.enemy import Enemy
from hyposolus import spells

W = 4
H = 4.5
TOP_LEFT = Vec3(-.5*W, .5*H, -.01)
# elements = ()

class InfoPanel(Entity):
    def __init__(self, target, is_a_new_discovery=True, **kwargs):
        super().__init__(parent=scene, billboard=True, scale=1, **kwargs)

        name = camel_to_snake(target.__name__).replace('_',' ').upper()
        description = target.__doc__ if target.__doc__ else '???'
        dmg_data = Enemy.damage | getattr(target, 'damage', Enemy.damage)
        resistance_data = Enemy.resistance | getattr(target, 'resistance', Enemy.resistance)
        hp = getattr(target, 'hp', '??')
        max_hp = getattr(target, 'max_hp', '??')
        damage_info = f"LVL: {getattr(target, 'level', '??')}\n"
        damage_info += f'HP:  {hp}/{max_hp}\n\n\n'
        damage_info += '    ' + ' '.join([f'   {e[:1]}' for e in Elements.Types]) + '\n\n'
        # for key, value in dmg_data.items():
        #     damage_info += f'{key[:2]} {value:>3}    {resistance_data[key]:>3}\n'
        # for e in ('DMG', 'RES'):
        for label, data in zip(('DMG','RES'), (dmg_data, resistance_data)):
            damage_info += f'{label}:'
            for element in Elements.Types:
                damage_info += f'{data[element]:>4} '
            damage_info += '\n'
        #     damage_info += f'{key[:2]} {value:>3}    {resistance_data[key]:>3}\n'

        self.bg = Entity(parent=self, scale=(W,H), model=Quad(radius=.05, aspect=W/H), color=hsv(0,0,.1))
        self.border = Entity(parent=self, scale=(W,H), model=Quad(radius=.05, aspect=W/H, mode='line', thickness=2), color=color.gray, z=-.01)

        self.new_indicator = Text(parent=self, position=TOP_LEFT+Vec2(.125,-.175), scale=7, text='new', color=color.orange, enabled=is_a_new_discovery)
        self.title = Text(parent=self, position=TOP_LEFT+Vec2(.2,-.4), scale=15, text=name)
        self.content = Text(parent=self, position=TOP_LEFT+Vec2(.25,-.9), scale=8, color=color._200, text=description, wordwrap=40, line_height=1.3)
        #
        self.stat_info = Text(parent=self, position=TOP_LEFT+Vec2(.25,-2.6), font='VeraMono.ttf', scale=8, color=color._200, text=damage_info)



if __name__ == '__main__':
    from hyposolus import enemies

    app = Ursina()
    InfoPanel(enemies.LightningSlime)
    EditorCamera()

    app.run()
