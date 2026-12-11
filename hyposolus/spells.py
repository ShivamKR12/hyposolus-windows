from hyposolus import *
from hyposolus.common import *
from hyposolus.enemy import Enemy
from hyposolus.elements import Elements
from hyposolus.deal_damage import deal_damage
import sys, inspect
from ursina import print_on_screen


ELEMENTS = ['crystal', 'sand', 'sky', 'sun', 'dark']
SHAPES = ['mirror', 'cross', 'pyramid', 'sphere', 'sword', 'line', 'star']

'''
COOLDOWN    |###
MANA COST   |###
STRENGTH    |######
CAST TIME   (add to CD x2)
'''


def get_enemies_in_range(center, limit, sort=True):
    # from hyposolus.enemy import Enemy

    print('ddddd distance check num enemies:', len(Enemy.instances))
    distances = [(distance(center, e.world_position), e) for e in Enemy.instances]
    distances.sort()
    if not isinstance(limit, (tuple)):
        return [e[1] for e in distances if e[0] <= limit]

    return [e[1] for e in distances if e[0] >= limit[0] and e[0] <= limit[1]]


class Spell:
    shape = '???'
    element = '???'
    cast_time = 0
    cooldown = 5
    mana_cost = 0
    health_cost = 0
    coordinate = (0,0)
    # duration = 0

    def cast(caster):
        print('cast')
        print_on_screen(f'cast: {__class__.__name__}', origin=(0,0))
        pass
    def on_recieved_damage(value, attacker, damage_type):
        pass

class Buff:
    shape = '???'
    coordinate = (0,0)

    def __init__(self, target, duration, infinite_duration=False):
        self.target = target
        self.duration = duration
        self.duration_left = duration
        self.infinite_duration = infinite_duration  # if infinite_duration, handle duration_left manually.
        self.target.add_buff(self)
        self.on_apply()

    def on_apply(self):
        pass

    def on_removed(self):
        pass

    def before_recieved_damage(self, attacker, damage, spell=None):
        return damage
        pass

    def after_recieved_damage(self, attacker, damage, spell=None):
        pass

    def before_attack(self):
        pass

    def after_attack(self, targets_hit=None, damage_dealt=None):
        pass

    def tick(self):
        if not self.infinite_duration:
            self.duration_left -= time.dt

        if self.duration_left <= 0 and self in self.target.buffs:
            self.target.remove_buff(self)


### crystal magic ### + mirror

class Reflect(Buff): # mirror
    '''return 10% of the incoming damage back to the user as crystal damage'''
    shape = 'mirror'
    element = Elements.Sand
    cast_time = 1
    cooldown = 20
    mana_cost = 5
    health_cost = 0
    coordinate = (5,3)
    # shield = None

    def __init__(self, target):
        super().__init__(target=target, duration=10, infinite_duration=False)

    # def cast(caster):
    #     print('seafjosefisjefoawdawdawdawdij')
    #     if not __class__.shield:
    #         shield = Entity(model=Mesh(effect_primitives['icosphere_1'].vertices, mode='line', thickness=2), color=color.azure, scale=1.5, unlit=True, enabled=False)
    #         shield.animate('rotation_y', 360, loop=True, curve=curve.linear, duration=10)
    #         shield.add_script(SmoothFollow(PLAYER, offset=(0,1,0), speed=50))
    #         __class__.shield = shield
    #     __class__.shield.enabled =  True

    def before_recieved_damage(self, attacker, damage):
        reflected_damage = 0
        for key, value in damage.items():
            reflected_damage += int(value*.1)

        deal_damage(self.target, attacker, Elements(sand=reflected_damage), __class__)
        return damage

class CrystalBarrier(Buff): # cross/healing
    '''Increase all resistances by +2. Heal +10.'''
    shape = 'cross'
    element = 'crystal'
    cast_time = 0
    cooldown = 10
    mana_cost = 0
    health_cost = 0
    coordinate = (2,3)

    def __init__(self, target):
        super().__init__(target=target, duration=5, infinite_duration=False)
        self.target.hp += 10
        for name, value in self.target.resistance.items():
            self.target.resistance[name] += 1

    def on_removed(self):
        for name, value in self.target.resistance.items():
            self.target.resistance[name] -= 1


class CrystalBlade(Buff): # sword
    '''Next 3 basic attacks deals +10 crystal damage. Each subsequent attack deals +10 crystal damage more than the last.'''
    shape = 'sword'
    element = Elements.Sand
    cast_time = 1
    cooldown = 10
    mana_cost = 15
    health_cost = 0
    coordinate = (3,3)

    def __init__(self, target):
        super().__init__(target=target, duration=3, infinite_duration=True)
        ParticleSystem(position=target.position+Vec3(0,.5,0), scale=(.5,1.5,.5),
            speed=2,
            lifetime=.2,
            auto_play=True,
            # direction_randomness=Vec3(360,360,360),
            move_directions='up',
            mesh='diamond',
            start_size=.5,
            end_size=.5,
            size_curve = curve.linear,
            start_color = (color.gray, color.light_gray),
            end_color = (color.gray, color.light_gray),

            num_particles=0,
            spawn_points = [v.xzy for v in Circle(radius=3).vertices][::-1],
            spawn_type = 'random',
            spawn_interval=.0125,
            # loop=True
            name='power_up_particles', seed=0,
        )

    def before_attack(self):
        self.target.damage.sand += 10
        self.duration_left -= 1

    def on_removed(self):
        self.target.damage.sand -= 30


### sand magic ###  + mirror&cross (defence)

class SandShield(Buff): # mirror
    '''Increase Sand resistance by 5 and Lightning resistance by 10, for 10 seconds'''
    shape = 'mirror'
    element = Elements.Sand
    cast_time = 1
    cooldown = 20
    mana_cost = 5
    health_cost = 0
    coordinate = (1,0)

    def __init__(self, target):
        super().__init__(target=target, duration=10, infinite_duration=False)
        self.target.resistance.sand += 5
        self.target.resistance.lightning += 10

    def on_removed(self):
        self.target.resistance.sand -= 5
        self.target.resistance.lightning -= 10


class Bury(Buff): # mirror
    '''Increase all resistances by 50 while casting.'''
    shape = 'mirror'
    element = Elements.Sand
    cast_time = 5
    cooldown = 20
    mana_cost = 10
    health_cost = 0
    coordinate = (2,0)

    def __init__(self, target):
        super().__init__(target=target, duration=10, infinite_duration=False)
        for e in self.target.resistance:
            e += 50

    def on_removed(self):
        for e in self.target.resistance:
            e -= 50

class Brace(Buff): # cross
    '''Temporarily increase max health and current health by 120.'''
    shape = 'cross'
    element = Elements.Sand
    cast_time = 0
    cooldown = 20
    mana_cost = 10
    health_cost = 0
    coordinate = (2,2)

    def __init__(self, target):
        super().__init__(target=target, duration=5, infinite_duration=False)
        self.target.max_hp += 120
        self.target.hp += 120

    def on_removed(self):
        self.target.hp -= 120
        self.target.max_hp -= 120

class StandStrong(Buff): # cross
    '''get defence'''
    coordinate = (3,1)
    pass

class Crumble(Spell): # pyramid
    '''remove defences'''
    coordinate = (1,2)
    pass

class Earthquake(Spell): # circle/aoe
    '''Every 1 second, for 5 seconds, deal 10 earth damage to all enemies in a 3m radius.
    On cast: stun all enemies in a 6m radius.
    '''
    element = Elements.Sand
    duration = 5
    tick_speed = 1
    coordinate = (0,2)

    def cast(caster):
        for i in range(5):
            invoke(__class__.tick, caster, delay=i)

    def tick(caster):
        for enemies in get_enemies_in_range(caster, 3):
            enemy.damage(Elements(sand=10))


class DullBlade(Buff): # sword
    '''Next 10 attacks deals +3 sand damage.'''
    shape = 'sword'
    element = Elements.Sand
    cast_time = 0
    cooldown = 5
    mana_cost = 5
    health_cost = 5
    coordinate = (2,1)

    def __init__(self, target):
        super().__init__(target=target, duration=8, infinite_duration=True)

    def before_attack(self):
        self.target.damage.sand += 2
        self.duration_left -= 1

    def on_removed(self):
        self.target.damage.sand -= 2

class Haste(Buff): # line/movement
    '''Gain +25 movement speed for 10 seconds. Gain +1 resistance of each element.'''
    shape = 'line'
    element = Elements.Sand
    cast_time = .25
    cooldown = 10
    mana_cost = 5
    health_cost = 0
    coordinate = (3,2)

    def __init__(self, target):
        super().__init__(target=target, duration=3, infinite_duration=False)
        self.target.speed_multiplier += .25

    def on_removed(self):
        self.target.speed_multiplier -= .25


### sky magic ###  + cross(healing) and pyramid (quick low radius attacks)

class Absorb(Buff): # mirror
    '''For 3 seconds, turn sky damage into healing'''
    shape = 'mirror'
    element = Elements.Lightning
    cast_time = 1
    cooldown = 10
    mana_cost = 10
    health_cost = 0
    coordinate = (5,5)

    def __init__(self, target):
        super().__init__(target=target, duration=3, infinite_duration=False)

    def before_recieved_damage(self, attacker, damage):
        for key, value in damage.items():
            if damage.lightning > 0:
                self.target.hp += damage.lightning
        damage.lightning = 0
        return damage

class CloudArmor(Buff): # mirror
    DMG = 20
    f'''After each of the next 5 incoming attacks, deals {DMG} sky damage to the attacker.'''
    shape = 'mirror'
    element = Elements.Lightning
    cast_time = 1
    cooldown = 10
    mana_cost = 10
    health_cost = 0
    coordinate = (5,7)

    def __init__(self, target):
        super().__init__(target=target, duration=5, infinite_duration=False)

    def after_recieved_damage(self, attacker, damage):
        deal_damage(self.target, attacker, Elements(lightning=DMG), __class__)
        self.duration -= 1

class HealingRain(Buff): # cross
    '''Increase hp regen by 5 for 10 seconds'''
    shape = 'cross'
    element = Elements.Lightning
    cast_time = 2
    cooldown = 10
    mana_cost = 10
    health_cost = 0
    coordinate = (4,5)

    def __init__(self, target):
        super().__init__(target=target, duration=10, infinite_duration=False)
        self.target.hp_regen += 5

    def on_removed(self):
        self.target.hp_regen -= 5

class Refresh(Spell): # cross
    '''reduce all cooldowns by 3'''
    shape = 'cross'
    element = Elements.Lightning
    cast_time = 1
    cooldown = 10
    mana_cost = 10
    health_cost = 0
    coordinate = (4,7)

    def cast(caster):
        for spell_icon in caster.ui.spell_bar.icons:
            spell_icon.cooldown_remaining -= 3


class Rejuvenate(Spell): # cross
    '''Heal more the lower health you are.'''
    shape = 'cross'
    element = Elements.Lightning
    cast_time = 1
    cooldown = 10
    mana_cost = 10
    health_cost = 0
    coordinate = (4,6)

    def cast(caster):
        caster.hp += (caster.max_hp - caster.hp) * 5

class LightningStrike(Buff): # sword
    '''For 5 seconds, make sword deal and extra +5 lightning damage, but lose 2 hp on each attack. Gain +2 movement speed.'''
    shape = 'sword'
    element = Elements.Lightning
    cast_time = 1
    cooldown = 15
    mana_cost = 10
    coordinate = (6,5)

    def __init__(self, target):
        super().__init__(target=target, duration=5, infinite_duration=False)
        self.target.speed_multiplier += .02

    def after_attack(self, targets_hit=None, damage_dealt=None):
        for enemy in targets_hit:
            deal_damage(self.target, enemy, Elements(lightning=5), __class__)

    def on_removed(self):
        self.target.damage.lightning -= 10
        self.target.speed_multiplier -= .02



class MistSlash(Buff): # sword
    '''For the 5 next attacks, heal +5 for each enemy hit. When removed, gain +10 health and deal 10 lightning damage in a 3m radius.'''
    shape = 'sword'
    element = Elements.lightning
    cast_time = 2
    cooldown = 20
    mana_cost = 20
    health_cost = 0
    coordinate = (7,4)

    def __init__(self, target):
        super().__init__(target=target, duration=5, infinite_duration=True)

    def after_attack(self, targets_hit=None, damage_dealt=None):
        self.target.hp += 5 * len(targets_hit)
        self.duration_left -= 1

    def on_removed(self):
        self.target.hp += 5
        for enemy in get_enemies_in_range(self.target, 3):
            deal_damage(self.target, enemy, Elements(lightning=10), __class__)


class ThunderSlam(Spell): # pyramid
    '''deal 40 sky damage in a 3m radius.'''
    shape = 'pyramid'
    element = Elements.Lightning
    cast_time = 1
    cooldown = 20
    mana_cost = 10
    health_cost = 0
    coordinate = (7,5)

    def cast(caster):
        for enemy in get_enemies_in_range(caster, 3):
            deal_damage(caster, enemy, Damage(lightning=40), __class__)

        particle = Entity(model='sphere', color=color.cyan, scale=(6,.05,6), position=caster.position, origin_y=-.5)
        particle.fade_out(duration=.25)

        destroy(particle, delay=.25)

class LightningBolt(Spell): # pyramid
    shape = 'pyramid'
    element = Elements.Lightning
    cast_time = 1
    cooldown = 5
    mana_cost = 10
    health_cost = 0
    coordinate = (5,6)
    damage = 20
    radius = 10
    description = f'''Deal {damage} {element} damage in a {radius}m radius. If there's only one target, deal 3x the damage.'''

    def cast(caster):
        dmg = __class__.damage
        enemies_in_range = get_enemies_in_range(caster, __class__.radius)
        if len(enemies_in_range) == 1:
            dmg *= 3

        for i, enemy in enumerate(enemies_in_range):
            @after(i*.3)
            def _(enemy=enemy):
                deal_damage(caster, enemy, Elements(lightning=__class__.damage), __class__)
                # ParticleSystem(position=enemy.position, scale=2,
                #     start_size=Vec3(1,1,1),
                #     end_size=Vec3(0,3,0),
                #     speed=3,
                #     lifetime=.5,
                #     auto_play=True,
                #     # direction_randomness=Vec3(30,360,30),
                #     move_directions='up',
                #     mesh='diamond',
                #     size_curve = curve.linear,
                #     start_color = (color.white, ),
                #     end_color = (color.blue, color.violet),
                #     color_curve=curve.linear,
                #     num_particles=1,
                #     # spawn_points = [v.xzy for v in Circle(radius=1).vertices][::-1],
                #     # spawn_type = 'random',
                #     # spawn_interval=.0125,
                #     name='LightningBolt', seed=0,
                # )
        particle = Entity(model='plane', texture='radial_gradient', color='#81f7ff', unlit=True, scale=.1, position=caster.position+Vec3(0,.5,0))
        particle.animate_scale(__class__.radius * 2, duration=.25)
        particle.fade_out(duration=.25)
        Audio('thunder_slam', auto_destroy=True)
        destroy(particle, delay=1)


class Shockwave(Spell): # circle
    '''charge up a big attack and deal damage in a big radius.'''
    coordinate = (7,6)

class ManaStorm(Spell): # circle
    '''big aoe, restore mana based on number of targets hit'''
    coordinate = (6,4)

class Temper(Spell): # pyramid
    '''deal damage in a small area.'''
    coordinate = (6,6)


### sun magic ###   + circle(big slow aoe attacks)


class Kusanagi(Buff): # sword
    '''Next 1 basic attacks deals +50 sun damage'''
    shape = 'sword'
    element = 'sun'
    cast_time = 0
    cooldown = 10
    mana_cost = 15
    health_cost = 0
    coordinate = (2,7)

    def __init__(self, target):
        super().__init__(target=target, duration=1, infinite_duration=True)

    def before_attack(self):
        self.target.damage['sun'] += 50
        self.duration_left -= 1

    def on_removed(self):
        self.target.damage['sun'] -= 50

class Glow(Buff): # cross
    '''gain +5 hp every second for 10 seconds.'''
    coordinate = (3,7)
    pass

class Destroy(Spell): # circle
    '''deal sun damage on big area.'''
    coordinate = (0,6)
    pass

class Archangel(Spell):
    '''damage :D'''
    coordinate = (1,6)
    pass

class Blind(Buff):
    '''Ignore the next incoming attack'''
    shape = 'mirror'
    element = 'sun'
    cast_time = 0
    cooldown = 10
    mana_cost = 10
    health_cost = 0
    coordinate = (2,6)

    def __init__(self, target):
        super().__init__(target=target, duration=1, infinite_duration=True)

    def before_recieved_damage(self, attacker, damage):
        for key, value in damage.items():
            damage[key] = 0
        self.duration -= 1
        return damage

class Hope(Buff): # cross
    '''???'''
    coordinate = (3,6)
    mana_cost = 10
    def __init__(self, target):
        super().__init__(target=target, duration=8, infinite_duration=False)
    pass

class Restore(Spell):
    '''Heal for 50'''
    shape = 'cross'
    element = 'sun'
    cast_time = 1
    cooldown = 20
    mana_cost = 20
    health_cost = 0
    coordinate = (0,5)

    def cast(caster):
        caster.hp += 50

class Tranquility(Buff): # cross
    '''gain 10 mana'''
    coordinate = (1,5)
    pass

class Divide(Spell): # cross
    '''halve movement speed for 5 seconds'''
    coordinate = (2,5)
    pass

class MysticWrath(Spell): # cross
    '''deal 5 damage for each buff you have, in a 10m radius'''
    coordinate = (3,5)
    pass

class HolySpear(Spell): # cross
    '''deal damage in small area'''
    coordinate = (0,4)
    pass

class Sprint(Buff):
    '''run fast.'''
    coordinate = (1,4)
    pass



### shadow magic ###
class Wall(Buff): # mirror
    '''Limit incoming damage of each element to 30% of max health'''
    shape = 'mirror'
    element = 'dark'
    cast_time = 1
    cooldown = 15
    mana_cost = 10
    health_cost = 0
    coordinate = (6,3)

    def __init__(self, target):
        super().__init__(target=target, duration=8, infinite_duration=False)

    def before_recieved_damage(self, attacker, damage):
        for key, value in damage.items():
            damage[key] = clamp(value, 0, int(self.target.max_hp*.3))

        return damage



class EvilSymbol(Buff): # cross
    '''Temporarily gain 100 hp and for 5 seconds.
    If you lose more than 100 health during this period,
    deal 50 dark damage in a 5m radius.'''
    coordinate = (7,3)
    def __init__(self, target):
        super().__init__(target=target, duration=5, infinite_duration=False)

class ShadowStep(Buff):
    '''ignore damage. after 5 seconds, return to starting position.'''
    coordinate = (6,2)

class Strangle(Spell): # pyramid
    '''deal damage in small area. make targets move 80% slower for 1 second'''
    coordinate = (7,2)
    pass


class Bite(Spell): # pyramid
    '''deal damage in small area. If target dies, restore 10 mana.'''
    coordinate = (4,1)
    pass


class Shadow(Buff): # cross
    # '''Heal +20 for each enemy in a 2m radius'''
    '''Halve incoming damage for 5 seconds.'''
    shape = 'cross'
    element = 'dark'
    cast_time = 1
    cooldown = 12
    mana_cost = 0
    health_cost = 50
    coordinate = (5,1)

    def __init__(self, target):
        super().__init__(target=target, duration=5, infinite_duration=False)

    def before_recieved_damage(self, attacker, damage):
        for key, value in damage.items():
            damage[key] = value *.5

            return damage


class BlackSword(Buff): # sword
    # '''Gain 20 dark attack for the next 5 attacks, but reduce all defences by 10.'''
    '''Gain 20 dark attack for the next 5 attacks. If only hit a single target, deal 10 extra dark damage and restore 5 mana.'''
    shape = 'sword'
    element = 'dark'
    cast_time = 2
    cooldown = 10
    mana_cost = 0
    health_cost = 10
    coordinate = (6,1)

    def __init__(self, target):
        super().__init__(target=target, duration=5, infinite_duration=True)

    def after_attack(self, targets_hit=None, damage_dealt=None):
        pass
        self.target.hp += 5 * len(targets_hit)
        self.duration_left -= 1

    def on_removed(self):
        self.target.hp += 5
        for enemy in get_enemies_in_range(self.target, 3):
            deal_damage(self.target, enemy, {'sky':10,}, __class__)


class Curse(Spell):
    '''If the next attack kills an enemy, it will explode and deal 10 damage in a 1m radius.'''
    shape = 'sword'
    element = 'dark'
    cast_time = 2
    cooldown = 20
    mana_cost = 0
    health_cost = 30
    coordinate = (7,1)

    def __init__(self, target):
        super().__init__(target=target, duration=1, infinite_duration=True)

    def after_attack(self, targets_hit):
        for e in targets_hit:
            # deal_damage(attacker, e, __class__)
            if e.hp <= 0:
                self.spawn_explosion(e.position)

    def spawn_explosion(self):
        Entity()

class Dash(Buff):
    '''Gain +100 movement speed for 3 seconds-'''
    shape = 'line'
    element = Elements.Lightning
    cast_time = .25
    cooldown = 8
    mana_cost = 5
    health_cost = 0
    coordinate = (4,0)

    def __init__(self, target):
        super().__init__(target=target, duration=3, infinite_duration=False)
        self.target.speed_multiplier += 1

    def on_removed(self):
        self.target.speed_multiplier -= 1


class BookOfDust(Buff): # mirror
    '''Limit incoming damage of each element to 30% of max health'''
    shape = 'mirror'
    element = 'dark'
    cast_time = 1
    cooldown = 15
    mana_cost = 10
    health_cost = 0
    coordinate = (5,0)

    def __init__(self, target):
        super().__init__(target=target, duration=8, infinite_duration=False)

    def before_recieved_damage(self, attacker, damage):
        for key, value in damage.items():
            damage[key] = clamp(value, 0, int(self.target.max_hp*.3))

        return damage


class Conceil(Buff): # mirror
    '''???'''
    shape = 'mirror'
    element = 'dark'
    cast_time = 1
    cooldown = 15
    mana_cost = 10
    health_cost = 0
    coordinate = (6,0)

    def __init__(self, target):
        super().__init__(target=target, duration=8, infinite_duration=False)

    def before_recieved_damage(self, attacker, damage):
        for key, value in damage.items():
            damage[key] = clamp(value, 0, int(self.target.max_hp*.3))

        return damage

class LingeringPain(Spell): # circle
    '''deal damage in big area.'''
    coordinate = (7,0)
    pass



# Menace, Silence,

spells = [e[1] for e in inspect.getmembers(sys.modules[__name__], lambda member: inspect.isclass(member) and member.__module__ == __name__) if not e[0].startswith('_') if issubclass(e[1], Spell) and e[1] is not Spell]
buffs = [e[1] for e in inspect.getmembers(sys.modules[__name__], lambda member: inspect.isclass(member) and member.__module__ == __name__) if not e[0].startswith('_') if issubclass(e[1], Buff) and e[1] is not Buff]
all_spells = spells + buffs
all_spells = {spell.__name__ : spell for spell in all_spells}

if __name__ == '__main__':
    # spells = [value for key, value in sys.modules[__name__].__dict__.items() if not key.startswith('_') and type(value) == type]
    # print('buffs:', buffs)
    [print(type(spell), spell) for spell in all_spells]
    PLAYER = Entity(can_attack=True, hp=100, max_hp=100, hp_regen=1, max_mana=100, mana=30, mana_regen=2, buffs=[], add_buff=dummy_func,
        damage={'crystal':10, 'sand':0, 'sky':0, 'sun':0, 'dark':0},
        resistance = {'crystal':0, 'sand':0, 'sky':0, 'sun':0, 'dark':0},
        speed_multiplier=1)

    app = Ursina()
    # for b in buffs:
    #     print('buff:', b)
    #     buff_instance = b(PLAYER)
    #     print(buff_instance.duration)
    # def input(key):
    #     print(key)

    # l = {f'{e.__name__}': Func(print, e) for e in spells}
    # bl = ButtonList(l, position=window.top_left)
    from player import Player
    Player()
    from spell_menu import SpellMenu
    spell_menu = SpellMenu()
    spell_menu.open()

    EditorCamera()
    app.run()
