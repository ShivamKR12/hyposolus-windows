import sys; sys.path.append('..')
from hyposolus.common import *
from hyposolus.enemy import Enemy



class GoldGrab:
    def on_script_added(self):
        self.cooldown = 2
        self.duration = 1
        self.can_use = True
        self.outer_ring = Entity(parent=PLAYER, model=Circle(resolution=16, radius=.5, mode='line'), scale=10, color=color.white, rotation_x=90, unlit=True, enabled=1, alpha=0)

        self.ring = Entity(parent=self.outer_ring, model='quad', texture='circle', scale=0, color=color.blue, alpha=0, y=.01)


    def input(self, key):
        if key == 'g' and self.can_use:
            self.outer_ring.alpha = .5
            self.ring.scale = 0
            self.ring.animate_scale(1, duration=self.duration, curve=curve.linear)
            self.ring.alpha = .1
            self.ring.animate('alpha', .5, duration=self.duration)
            self.call = invoke(self.pickup, delay=self.duration)


        if key == 'g up':
            self.outer_ring.fade_out(duration=.1)
            for anim in self.ring.animations:
                anim.kill()
            self.ring.fade_out(duration=.05)
            if not self.call.finished:
                self.call.kill()


    def pickup(self):
        self.outer_ring.fade_out(duration=.2)
        PLAYER.loot_collector.range = 5
        PLAYER.loot_collector.pickup_loot()
        PLAYER.loot_collector.range = .5
        self.ring.color = color.orange
        self.ring.fade_out(duration=.1)
        self.ring.animate_scale(1.2, duration=.1)




if __name__ == '__main__':
    app = Ursina()
    from hyposolus.player import Player
    Entity(model='plane', scale=32, collider='box', texture='grass')

    player = Player()
    player.add_script(GoldGrab())

    from hyposolus.loot import Loot
    for i in range(10):
        Loot(Vec3(random.random()*5, 0, random.random()*5))
    # EditorCamera()
    app.run()
