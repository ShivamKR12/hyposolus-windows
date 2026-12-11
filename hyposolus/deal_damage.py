from ursina import color, Vec3
from hyposolus.hit_number import HitNumber
from hyposolus.elements import Elements
import time

'''
damage calculation order:
    attacker damage
    buffs with before_recieved_damage
    resistance
    subtract health
'''


prev_damage_timestamp = time.time()
def time_since_prev_damage_dealt():
    return time.time() - prev_damage_timestamp

element_colors = {'sand': color.hex('#ff9932'), 'lightning': color.hex('#ff56ff'), 'water': color.hex('#42d3ff')}

def deal_damage(attacker, target, damage:Elements, spell=None):
    global prev_damage_timestamp

    if not isinstance(damage, Elements):
            raise TypeError('fix types:', attacker, target, spell)
    # final_damage_dealt = {element : 0 for element in ('crystal', 'sand', 'sky', 'sun', 'dark')}
    final_damage_dealt = Elements()
    # damage = {'crystal':0, 'sand':0, 'sky':0, 'sun':0, 'dark':0} | damage
    if not hasattr(target, 'buffs'):
        raise Exception('target has no attr buffs:', target, 'type:', type(target))

    for buff in target.buffs:
        if hasattr(buff, 'before_recieved_damage'):
            damage = buff.before_recieved_damage(attacker, damage)

    for element, amount in damage.items():
        amount = int(max(amount - getattr(target.resistance, element), 0))
        setattr(final_damage_dealt, element, amount)
        if amount:
            HitNumber(position=target.world_position+Vec3(0,2,0), value=amount, color=element_colors[element])

    sum_damage = sum(final_damage_dealt.values())
    target.hp -= sum_damage
    if sum_damage > 0 and target.hp >= 0:
        if hasattr(target, 'graphics') and target.graphics:
            target.graphics.blink()
        else:
            target.blink()

    for buff in target.buffs:
        if hasattr(buff, 'after_recieved_damage'):
            buff.after_recieved_damage(attacker, final_damage_dealt)

    if final_damage_dealt == 0:
        HitNumber(position=target.world_position+Vec3(0,2,0), value=0, color=color.white)
        # print('----------------------')

    prev_damage_timestamp = time.time()
    return final_damage_dealt


if __name__ == '__main__':
    from ursina import Ursina, Empty, Entity
    app = Ursina()
    from hyposolus.player import Player
    from hyposolus.enemies import PinkSlime
    from ursina.physics import PhysicsEntity
    player = Player()
    deal_damage(player, PinkSlime(), Elements(sand=10))
    PhysicsEntity(model='plane', scale=100, collider='box', texture='grass')
    app.run()