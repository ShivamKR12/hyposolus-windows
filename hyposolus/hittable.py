from hyposolus.common import *
from hyposolus.elements import Elements


class Hittable(Entity):
    resistance:Elements = Elements()

    def __init__(self, active=True, **kwargs):
        super().__init__(model='cube', scale=.05, collider='box')
        from hyposolus.enemy import Enemy
        Enemy.instances.append(self)
        self.static = True
        self.buffs = []
        self.active = active
        self.graphics = self # to support .graphics.blink() from deal_damage()
        self.hp = 9999
        for key, value in kwargs.items():
            setattr(self, key, value)

    def add_buff(self, buff):
        self.buffs.append(buff)