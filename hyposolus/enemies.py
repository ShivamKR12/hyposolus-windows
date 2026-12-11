from hyposolus.common import *
from hyposolus.enemy import Enemy
from hyposolus.deal_damage import deal_damage
from hyposolus.spells import Spell, Buff
import inspect

class PinkSlime(Enemy):
    '''A pink slime. It's very soft and squishy.'''
    damage = Elements(sand=5)
    resistance = Elements(sand=5)

    def __init__(self, **kwargs):
        graphics = Entity(model=copy(effect_primitives['icosphere_1']), color=color.violet, origin_y=-.5, y=-1, scale=1.5,
        shader=lit_with_shadows_shader)
        graphics.animate_scale_y(graphics.scale_y*.75, curve=curve.out_expo_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
        graphics.animate_scale_x(graphics.scale_x/.75, curve=curve.out_circ_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
        graphics.animate_scale_z(graphics.scale_z/.75, curve=curve.out_circ_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
        super().__init__(graphics=graphics, **kwargs)

        # self.death_animation = self.animate_color(color.red, duration=.5, auto_play=False, ignore_paused=True)

    # def die(self):
    #     self.graphics.ignore = True
    #     self.graphics.color = color.red
    #     self.graphics_parent.animate_scale(0, duration=1, delay=.5, curve=curve.out_expo)
    #     super().die()
class SandSlime(Enemy):
    '''SandSlime'''
    damage = Elements(sand=5)
    resistance = Elements(sand=5)
    loot = 'Sand'

    def __init__(self, **kwargs):
        graphics = Entity(model=copy(effect_primitives['icosphere_1']), color=color.hex('#ad6a00'), origin_y=-.5, y=-1, scale=1.5,
        shader=lit_with_shadows_shader)
        graphics.animate_scale_y(graphics.scale_y*.75, curve=curve.out_expo_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
        graphics.animate_scale_x(graphics.scale_x/.75, curve=curve.out_circ_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
        graphics.animate_scale_z(graphics.scale_z/.75, curve=curve.out_circ_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
        super().__init__(graphics=graphics, **kwargs)

class LightningSlime(Enemy):
    '''LightningSlime'''
    damage = Elements(lightning=5)
    resistance = Elements(lightning=5)
    loot = 'Spark'

    def __init__(self, **kwargs):
        graphics = Entity(model=copy(effect_primitives['icosphere_1']), color=color.hex('#942ee3'), origin_y=-.5, y=-1, scale=1.5,
        shader=matcap_shader, texture='matcap_star_white')
        graphics.animate_scale_y(graphics.scale_y*.75, curve=curve.out_expo_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
        graphics.animate_scale_x(graphics.scale_x/.75, curve=curve.out_circ_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
        graphics.animate_scale_z(graphics.scale_z/.75, curve=curve.out_circ_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
        super().__init__(graphics=graphics, **kwargs)


class WaterSlime(Enemy):
    '''WaterSlime'''
    damage = Elements(water=5)
    resistance = Elements(water=5)
    loot = 'Dew'

    def __init__(self, **kwargs):
        graphics = Entity(model=copy(effect_primitives['icosphere_1']), color=color.hex('#117d8c'), origin_y=-.5, y=-1, scale=1.5,
        shader=matcap_shader, texture='matcap_star_white')
        graphics.animate_scale_y(graphics.scale_y*.75, curve=curve.out_expo_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
        graphics.animate_scale_x(graphics.scale_x/.75, curve=curve.out_circ_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
        graphics.animate_scale_z(graphics.scale_z/.75, curve=curve.out_circ_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
        super().__init__(graphics=graphics, **kwargs)



class CursedMonolith(Enemy):
    '''Cursed monolith ???'''
    max_hp = 40
    damage = Elements(lightning=10)
    resistance = Elements(sand=20)
    attack_speed = 1
    projectile_radius = 5
    def __init__(self, **kwargs):
        super().__init__(static=True, graphics=None, visible_self=1, scale_y=1, model='cube', y=1, origin_y=-.5, texture='matcap_dall_e', texture_scale=Vec2(.25), color=color.dark_gray, death_animation=None, **kwargs)
        self.zone = Entity(parent=self, model='sphere', color=color.violet, alpha=.1, scale=16)


class CrystalCubePassive(Buff):
        '''Deals 1 crystal damage each time it gets hit with a physical attack.'''
        shape = 'sword'
        element = 'crystal'

        def __init__(self, target):
            super().__init__(target=target, duration=1, infinite_duration=True)

        def after_recieved_damage(self, attacker, damage, spell=None):
            if spell is None:
                deal_damage(self, attacker, {'crystal':1}, self)

        def on_removed(self):
            ...

class CrystalCube(Enemy):
    '''A Crystal Cube is not actually made of crystal. The name comes from the crystals it has absorbed.'''
    max_hp = 100
    damage = Elements(sand=10)
    resistance = Elements()

    def __init__(self, **kwargs):
        super().__init__(graphics=Entity(model='cube', y=1, origin_y=-.5, shader=matcap_shader, texture='matcap_dall_e'), **kwargs)
        self.buffs = [CrystalCubePassive(target=self), ]

    def update(self):
        self.graphics.rotation_y += time.dt * 4




# class GhostSlime(Enemy):
#     '''???'''
#     max_hp = 200
#     damage = {'dark':10}
#     resistance = {'crystal':999, 'sand':999, 'sky':999, 'sun':0, 'dark':999}
#     def __init__(self, **kwargs):
#         super().__init__(graphics=Entity(model=copy(effect_primitives['icosphere_1']), origin_y=-.5, scale=2, shader=matcap_shader, texture='the_shadows_matcap'), **kwargs)


# class ArmoredSlime(Enemy):
#     '''A living rock actually'''
#     damage = {'crystal':0, 'sand':10, 'sky':0, 'sun':0, 'dark':0}
#     resistance = {'crystal':0, 'sand':10, 'sky':0, 'sun':0, 'dark':0}
#     def __init__(self, **kwargs):
#         super().__init__(graphics=Entity(model='icosphere', y=1, origin_y=-.5, texture='matcap_dall_e', texture_scale=Vec2(.25), color=color.light_gray), **kwargs)


# class CloudSlime(Enemy):
#     '''A soft and fluffy slime, like a cloud.'''
#     max_hp = 30
#     def __init__(self, **kwargs):
#         super().__init__(**kwargs)
#         self.damage = {'crystal':0, 'sand':10, 'sky':10, 'sun':5, 'dark':0}
#         self.resistance = {'crystal':0, 'sand':-5, 'sky':15, 'sun':0, 'dark':0}

# class Shadow(Enemy):
#     '''Immune to physical attacks.'''
#     max_hp = 40
#     def __init__(self, **kwargs):
#         super().__init__(**kwargs)
#         self.damage = {'dark':10}
#         # self.resistance = {'crystal':0, 'sand':0, 'sky':15, 'sun':0, 'dark':10}

#     def before_recieved_damage(self, attacker, damage, spell=None):
#         if spell is None or spell.shape == 'sword':
#             return 0
#         return damage

# class TimeThief(Enemy):
#     '''Doubles the cooldown of spells that hits it.'''
#     max_hp = 40
#     damage = {'dark':10}
#     resistance = {'crystal':0, 'sand':0, 'sky':15, 'sun':0, 'dark':10}
#     def __init__(self, **kwargs):
#         super().__init__(graphics=Entity(model='icosphere', y=1, origin_y=-.5, texture='matcap_dall_e', texture_scale=Vec2(.25), color=color.gold), **kwargs)

#     def before_recieved_damage(self, attacker, damage, spell):
#         reflected_damage = 0
#         for key, value in damage.items():
#             reflected_damage += int(value*.1)

#         spell.cooldown *= 2
#         return damage



enemies = [e[1] for e in inspect.getmembers(sys.modules[__name__], lambda member: inspect.isclass(member) and member.__module__ == __name__) if not e[0].startswith('_') if issubclass(e[1], Enemy) and e[1] is not Enemy]

'''
enemy types
crystal:
    crystal slime
    armored slime
    transparent slime

sand:
    sand slime
    mud slime
    dust slime

sky:
    mist slime
    water slime
    storm slime

sun:
    glowing slime
    heat slime

dark:
    goo
    shadow slime
    ghost slime
'''



if __name__ == '__main__':
    print('enemies:', enemies)

    app = Ursina()
    from hyposolus.player import Player
    from hyposolus import spells
    player = Player(position=Vec3(0,0,-10))
    from ursina.physics import PhysicsEntity
    PhysicsEntity(model='plane', scale=32, collider='box', texture='grass')
    for cls in enemies:
        cls(target=player, x=random.randint(-5,5), z=random.randint(-5,5))
    # e = CrystalCube(target=player)
    # e = GhostSlime(target=player, x=4)

    # class OnlySun(Enemy):
    #     resistance = {elem : 99 for elem in spells.ELEMENTS}
    #     resistance['dark'] = 0



    for e in [_ for _ in Enemy.instances]:
        e.name_label = Text(text=e.__class__.__name__, background=True, parent=e, billboard=True, y=2.5, world_scale=10, origin=(0,0,))
        e.model='wireframe_cube'
        e.visible_self = True

    def input(key):
        if key == 'space':
            for e in [_ for _ in Enemy.instances]:
                destroy(e, force_destroy=True)
            Enemy.instances.clear()
    app.run()
