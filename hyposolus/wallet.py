from hyposolus.common import *
import builtins

class Currency:
    def __init__(self, name, amount=0, icon='a', unlocked=True):
        self.name= name
        self.amount = amount
        self.icon = icon
        self.unlocked = unlocked

@generate_properties_for_class()
class CurrencyHandler(Entity):
    def __init__(self, currencies):
        super().__init__(color=color.red, visible_self=False)
        self.ui_parent = Entity(parent=camera.ui, position=window.left+Vec2(.0025,.00), scale=.75, visible_self=False)
        self.currency_labels = dict()
        self.currencies = currencies
        builtins.WALLET = self

    def currencies_getter(self):
        return self._currencies
    def currencies_setter(self, value):
        self._currencies = value
        [destroy(c) for c in self.ui_parent.children]
        for i, curr in enumerate(value):
            currency_label = Button(parent=self.ui_parent, scale=Vec2(.04,.04)*2, y=-(i*.08), radius=.2, text_origin=(.5,-.5), text='????', text_size=.8, text_color=color.hex('#fb93eb'), enabled=curr.unlocked, tooltip=Tooltip(curr.name), texture=curr.icon, color=color.white)
            currency_label.original_scale = currency_label.scale
            currency_label.text_entity.position = (.4,-.5,-1)
            currency_label.text_shadow = Text(text=currency_label.text, origin=currency_label.text_origin, parent=currency_label.text_entity, position=(.002,-.002,.01), color=color.hex('#1d1d1d'))
            # currency_label.icon_entity = Entity(parent=currency_label, x=-.5, scale_y=1, world_scale_x=currency_label.world_scale_y, origin_x=-.5, model='quad',
            #  texture=curr.icon,
            #  color=curr.icon_color,
            #  )
            self.currency_labels[curr.name] = currency_label
            setattr(self, curr.name, curr.amount)

        grid_layout(self.ui_parent.children, max_x=3, origin=[-.5,0], spacing=Vec2(-.02,-.02))


    def __setattr__(self, key, value):
        if hasattr(self, 'currency_labels') and key in self.currency_labels:
        # for name, amount in self.data:
            label = self.currency_labels[key]
            prev_value = int(label.text) if label.text != '????' else -1

            if value != prev_value:
                label.text = f'{value}'
                label.text_shadow.text = label.text
                label.scale *= 1.3
                label.animate_scale(label.original_scale, duration=.1, )
                print(key, prev_value, '-->', value)
                difference = value - prev_value
                # icon = self.currencies[name].icon
                # number = Entity(parent=camera.ui, scale=.1, text=f'+{difference}{icon}', position=[mouse.x, mouse.y+.1], z=-10, roundness=.25, alpha=1)
                # number.fit_to_text(1)
                # number.padding=.5
                # number.animate('y', number.y+.2, .3)
                # after .3:
                #     destroy(number)
                # self.currency_labels[name].scale = .1
                # self.currency_labels[name].animate('scale', self.currency_labels[name].original_scale, .1)
        super().__setattr__(key, value)

    def __getitem__(self, key):
        if key not in self.currency_labels:
            raise KeyError('wrong currency name:', key)
        return getattr(self, key, None)

    def __setitem__(self, key, value):
        if key not in self.currency_labels:
            raise KeyError('wrong currency name:', value)
        setattr(self, key, value)


    def unlocked_currencies_setter(self, value):
        self._unlocked_currencies = value
        for name, label in self.currency_labels.items():
            print('--', name, label, value)
            label.enabled = name in value



sand_color = color.hex('#ad6a00')
storm_color = color.hex('#3acbcb')
water_color = color.hex('#151e9a')

class Currencies:
    Sand =              lambda amount=0: Currency(name='Sand', amount=amount, icon='sandstone')
    Spark =             lambda amount=0: Currency(name='Spark', amount=amount, icon='limestone')
    Dew =               lambda amount=0: Currency(name='Dew', amount=amount, icon='l')

    Stone =             lambda amount=0: Currency(name='Stone', amount=amount, icon='sandstone', unlocked=False)
    Thunder_Shard =     lambda amount=0: Currency(name='Thunder Shard', amount=amount, icon='lightning_crystal', unlocked=False)
    Raindrop =          lambda amount=0: Currency(name='Raindrop', amount=amount, icon='droplet', unlocked=False)

    Glass_Shard =       lambda amount=0: Currency(name='Glass Shard', amount=amount, icon='yellowshard', unlocked=False)
    Lightning_Orb =     lambda amount=0: Currency(name='Lightning Orb', amount=amount, icon='lightning_crystal', unlocked=False)
    Storm_Stone =       lambda amount=0: Currency(name='Storm Stone', amount=amount, icon='droplet', unlocked=False)

    Crystal =           lambda amount=0: Currency(name='Crystal', amount=amount, icon='obsidian_chunk', unlocked=False)
    Javelin =           lambda amount=0: Currency(name='Javelin', amount=amount, icon='iron_fragment', unlocked=False)
    Hydro_Sapphire =    lambda amount=0: Currency(name='Hydro Sapphire', amount=amount, icon='demon_core', unlocked=False)


currencies = [Currencies.__dict__[attr]() for attr in Currencies.__dict__ if callable(Currencies.__dict__[attr]) and isinstance(Currencies.__dict__[attr](), Currency)]



if __name__ == '__main__':
    app = Ursina()
    Sky()

    wallet = CurrencyHandler(currencies)

    def input(key):
        if key == '+':
            wallet.Sand += 1

        if key == 'space':
            WALLET['Raindrop'] += 2

        if key == 'u':
            wallet.unlocked_currencies = [e.name for e in currencies]


    # from hyposolus.player import Player
    # PLAYER = Player()

    # Entity(model='plane', scale=32, collider='box')
    app.run()