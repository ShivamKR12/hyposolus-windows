import sys; sys.path.append('..')
from hyposolus.common import *
from hyposolus.enemy import Enemy


class Flurry:
    def on_script_added(self):
        self.spell_cooldown = 5
        self.on_cooldown = False

        self.range = 8
        self.range_indicator = Entity(parent=self.entity, model=Circle(resolution=16, radius=1, mode='line'), scale=self.range, color=color.white, rotation_x=90, unlit=True, enabled=0, alpha=1)
        self.target = None
        self.target_indicator = Entity(model=Cone(), enabled=1, color=color.red, origin_y=1, rotation_x=180)

        self.icon = Button(parent=camera.ui, origin_y=-.5, scale=.075, color=color.white, position=window.bottom+Vec2(0,.05), )
        self.cooldown_overlay = Entity(model='quad', parent=self.icon, origin_y=-.5, color=color.gray, alpha=.5, scale_y=.001)

        self.ammo = 8
        self.attack_rate = .4
        self.fire_sequence = Sequence(auto_destroy=False)
        self.fire_sequence.append(Func(self.range_indicator.enable))
        for i in range(self.ammo):
            self.fire_sequence.append(Func(self.fire))
            self.fire_sequence.append(Wait(self.attack_rate))
        self.fire_sequence.append(Func(self.stop))


    def input(self, key):
        if self.on_cooldown:
            return

        if key == 'e':
            self.range_indicator.enabled = True

        if key == 'e up':
            # self.range_indicator.enabled = False

            closest_targets = sorted([(distance(self.entity.position, e.position), e) for e in Enemy.instances])
            if closest_targets and closest_targets[0][0] < self.range:
                self.target = closest_targets[0][1]
                print('STARTTTTTT')
                self.fire_sequence.start()

                self.on_cooldown = True
                self.cooldown_overlay.scale_y = 1
                self.cooldown_overlay.animate_scale_y(.01, duration=self.spell_cooldown, curve=curve.linear)
                @after(self.spell_cooldown)
                def reset_cooldown():
                    self.on_cooldown = False


    def stop(self):
        self.target = None
        self.range_indicator.enabled = False
        self.fire_sequence.paused = True


    def fire(self):
        if not self.target:
            return
        projectile = Entity(model='sphere', scale=.5, color=color.azure, position=self.entity.position, y=self.entity.y+.5)
        projectile.animate_position(self.target.position+Vec3(0,self.target.scale_y/2,0), duration=.3)

        @after(.3)
        def impact():
            destroy(projectile)
            if self.target:
                self.target.hp -= random.randint(1,3)


    def update(self):
        self.target_indicator.enabled = bool(self.target)

        if self.target:
            if distance(self.entity.position, self.target.position) > self.range:
                print('lose target', distance_xz(self.entity.position, self.target.position))
                self.stop()
                return

            self.target_indicator.position = self.target.position + Vec3(0,self.target.scale_y,0)
