from hyposolus import *
from ursina import Entity, every, color, Button, camera, generate_properties_for_class, Sequence, Wait, input_handler, print_on_screen
from hyposolus.wallet import Currencies


class InteractionZone(Entity):
    def __init__(self, player, additional_ui=None, interact_key='f', on_interact=None, **kwargs):
        super().__init__(origin_y=-.5, model='wireframe_cube', collider='box', visible_self=False)
        self.player = player
        self.active = False
        self.ui_parent = Entity(parent=camera.ui, loose_parent=self, enabled=False)
        actual_key = interact_key
        for input_key, bindings in input_handler.rebinds.items():
            if interact_key in bindings:
                actual_key = input_key
                break

        # self.input_hint = Button(parent=self.ui_parent, )
        self.input_hint = Button(parent=self.ui_parent, disabled=True, text=f'{actual_key.upper()}', x=.5, y=.5, z=-.1, text_size=.5, collider=None,
                # color=color.hex('#555555'), alpha=1, radius=.25,
                model=NineSlice, texture='nineslice_ancient_darkness', color=color.white, radius=.5,
                )
        self.input_hint.fit_to_text()
        self.additional_ui = additional_ui
        self.interact_key = interact_key
        if on_interact:
            self.on_interact = on_interact
        for key, value in kwargs.items():
            setattr(self, key ,value)
        self.animations.append(Sequence(self.check_if_inside, Wait(1/10), loop=True, started=True))


    # @every(1/10)
    def check_if_inside(self):
        # print('check')
        is_inside = self.intersects(self.player)
        self.color = color.green if is_inside else color.blue
        if not self.active and is_inside:
            self.active = True
            self.ui_parent.enabled = True
            if self.additional_ui:
                # self.additional_ui.fade_in()
                self.additional_ui.enabled=True

        elif self.active and not is_inside:
            self.active = False
            self.ui_parent.enabled = False
            if self.additional_ui:
                # self.additional_ui.fade_out()
                self.additional_ui.enabled=False



    def update(self):
        # if hasattr(self, 'input_hint') and self.input_hint:
        self.ui_parent.position = self.screen_position + Vec3(0,.2,0)


    def input(self, key):
        # print(key, key == self.interact_key, self.active, self.on_interact)
        if self.active and key == self.interact_key and self.on_interact:
            self.on_interact()


@generate_properties_for_class()
class Shop(InteractionZone):
    def __init__(self, player, cost, text='Buy', interact_key='interact', on_buy=None, **kwargs):
        super().__init__(player=player, interact_key=interact_key, **kwargs)
        self.additional_ui = Button(parent=self.ui_parent, y=0, scale=((.08*len(cost)),.1), z=1, model=NineSlice, texture='nineslice_ancient_darkness', color=color.white, radius=.2, alpha=.9, disabled=True, enabled=False)
        self.input_hint.world_parent = self.additional_ui
        self.input_hint.position = (.55,0)
        # self.text = text
        self.currency_labels = []
        self.cost = cost
        self.on_buy = on_buy
        # print('aaaaaaaaaaaaaaa', self.on_interact)

    def cost_setter(self, value):
        self._cost = value
        # self.additional_ui.text = f'{self.text}'
        [destroy(e) for e in self.currency_labels]
        self.ui_parent.enabled = False
        self.currency_labels.clear()
        # print('set cost to:', value)
        for i, curr in enumerate(value):
            currency_label = Button(parent=self.ui_parent, scale=Vec2(.04,.04)*1.5, x=-(i*.075), y=.05, radius=.2, text_origin=(.5,-.5), text=f'{curr.amount}', text_size=.8, text_color=color.hex('#fb93eb'), texture=curr.icon, color=color.white)
            currency_label.original_scale = currency_label.scale
            currency_label.text_entity.position = (.4,-.5,-1)
            currency_label.text_shadow = Text(text=currency_label.text, origin=currency_label.text_origin, parent=currency_label.text_entity, position=(.002,-.002,.01), color=color.hex('#1d1d1d'))
            self.currency_labels.append(currency_label)
        grid_layout(self.currency_labels, origin=(0,0), offset=Vec2(0,.0), spacing=(.01,.01), max_x=5)

    def on_interact(self):
        for curr in self.cost:
            if curr.amount > WALLET[curr.name]:
                # TODO: play can't afford sound
                print_on_screen('Can\'t afford!', color=color.hex('#e93535'), origin=(0,0))
                return
            WALLET[curr.name] -= curr.amount

        print_on_screen('BOUGHT!')
        if self.on_buy:
            self.on_buy()
        destroy(self)




if __name__ == '__main__':
    from ursina import Ursina, Vec3, Func, destroy
    app = Ursina()
    # from hyposolus.third_person_controller_old import ThirdPersonController
    ground = Entity(model='plane', collider='box', texture='grass', scale=50)
    # player = ThirdPersonController(gravity=0, collider='sphere')

    # from hyposolus.wallet import CurrencyHandler
    # WALLET = CurrencyHandler()
    from hyposolus.player import Player
    from wallet import Currency
    player = Player(gravity=0, collider='sphere')
    player.collider.visible = True

    # shop = Shop(PLAYER, cost=(Currencies.Sand(2), Currencies.Spark(1), Currencies.Glass_Shard(1)), text='unlock', position=Vec3(0,0,4), scale=(3,3,3))

    shop = Shop(PLAYER, cost=(Currencies.Sand(2), Currencies.Spark(1), Currencies.Glass_Shard(1)), text='unlock', position=Vec3(0,0,7), scale=(3,3,3))
    # shop.collider.visible = True
    # print('---------------------', shop.on_interact)
    # interaction_zone = InteractionZone(player, position=Vec3(0,0,4), scale=(3,3,3))
    # interaction_zone.additional_ui = Button(parent=interaction_zone.ui_parent, y=.1, text='Buy for 10 gold', scale=(.2,.1), z=1)
    # interaction_zone.on_interact = Func(destroy, interaction_zone)

    def input(key):
        if key == '+':
            for curr in WALLET.currencies:
                WALLET[curr.name] += 1

    app.run()