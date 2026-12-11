from hyposolus.common import *
from hyposolus.loot import Loot
from hyposolus.hittable import Hittable
from hyposolus.wallet import Currencies
from ursina.physics import PhysicsEntity
from hyposolus.hyposolus_shader import hyposolus_shader
from ursina.shaders.unlit_with_fog_shader import unlit_with_fog_shader


class Chest(Entity):
    def __init__(self, **kwargs):
        super().__init__(model='cube', color=color.orange, origin_y=-.5, scale=Vec3(.25,.15,.15)*3, **kwargs)


class CrystalPickup(Loot):
    def __init__(self, **kwargs):
        super().__init__(name='Crystal', model='diamond', scale=.5, origin_y=-.5, shader=matcap_shader, texture='matcap_dall_e', **kwargs)

class HealthPickup(Loot):
    def __init__(self, **kwargs):
        super().__init__(name='', model='cube', color=color.hex('#e7e7e7'), scale=.3, origin_y=-.5, shader=matcap_shader, texture='matcap_star_white', **kwargs)

    def pickup(self):
        super().pickup()
        PLAYER.hp += 10


class CurrencyPickup(Loot):
    def __init__(self, currency, **kwargs):
        kwargs = dict(model='icosphere', color=color.hex('#ca8e17'), scale=.3, origin_y=-.5) | kwargs
        super().__init__(name=currency(1).name, **kwargs)
        self.currency = currency
    def pickup(self):
        super().pickup()
        WALLET[self.currency().name] += 1


class SandPickup(CurrencyPickup):
    def __init__(self, **kwargs):
        super().__init__(currency=Currencies.Sand, color=color.hex('#ca8e17'), scale=.3, **kwargs)



@generate_properties_for_class()
class Vase(Hittable):
    loot_table = (
        (HealthPickup, 1),
        (SandPickup, .5),
        )

    def __init__(self, texture='sand_tiles', scale=Vec3(2), graphics='icosphere', **kwargs):
        super().__init__(color=color.hex('#705129'), model='icosphere', origin_y=-.5, scale=scale, collider='sphere', hp=1, visible_self=False,
        **kwargs)
        self.graphics = Entity(parent=self, model=graphics, shader=unlit_with_fog_shader, texture=texture, world_scale=2)
        if graphics == 'icosphere':
            self.graphics.origin_y = -.5

        self.death_particle_system = 'landing_dust'
        self.collider_entity = PhysicsEntity(parent=self, model='icosphere', collider='sphere', y=.5, visible=False)
        # self.collider.visible = True


    def hp_setter(self, value):
        self._hp = value
        print(value)
        if value <= 0:
            from hyposolus.enemy import Enemy
            if self in Enemy.instances:
                Enemy.instances.remove(self)
            play_particle_system(self.death_particle_system, position=self.world_position)

            for i, e in enumerate(type(self).loot_table):
                @after(.5+(.1*i))
                def _drop_loot(world_position=self.world_position, e=e):
                    Item, chance = e
                    if random.random() <= chance:
                        loot = Item(position=world_position)
                        loot.world_parent = self.parent

            destroy(self.collider_entity)
            camera.shake(duration=.05)
            self.blink(duration=.1)
            destroy(self, delay=.1)

class Vase0(Vase):
    def __init__(self, **kwargs):
        super().__init__(graphics=Entity(model='vase_0'), scale=2.25, **kwargs)
class Vase1(Vase):
    def __init__(self, **kwargs):
        super().__init__(graphics=Entity(model='vase_1'), **kwargs)
class Vase2(Vase):
    def __init__(self, **kwargs):
        super().__init__(graphics=Entity(model='vase_2'), scale=3.25, **kwargs)


import inspect
loot = [e[1] for e in inspect.getmembers(sys.modules[__name__], lambda member: inspect.isclass(member) and member.__module__ == __name__) if not e[0].startswith('_') if issubclass(e[1], Loot) and e[1] is not Loot]
currency_pickups = [e[1] for e in inspect.getmembers(sys.modules[__name__], lambda member: inspect.isclass(member) and member.__module__ == __name__) if not e[0].startswith('_') if issubclass(e[1], CurrencyPickup) and e[1] is not CurrencyPickup]
all_pickups = loot + currency_pickups
all_pickups = {e.__name__ : e for e in all_pickups}
del all_pickups['CurrencyPickup']


if __name__ == '__main__':
    app = Ursina()
    from hyposolus.player import Player
    from ursina.physics import PhysicsEntity, physics_handler
    ground = PhysicsEntity(model='plane', scale=32, texture='grass', collider='box')
    Player(z=-8)
    physics_handler.show_debug = True

    level_parent = Entity(scale=8)


    instances = []
    for key, value in all_pickups.items():
        print('make:', value)
        item = value(position=Vec3.zero)
        instances.append(item)

    grid_layout(instances)
    for e in instances:
        e.position = e.position.xy


    Vase0(position=Vec3(-4,0,-1))
    Vase1(position=Vec3(-4,0,3))
    Vase2(position=Vec3(-4,0,6))
    def input(key):
        if key == '-':
            PLAYER.hp -= 10
    app.run()
