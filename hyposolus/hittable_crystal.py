from hyposolus import *
from hyposolus.spells import Buff
from hyposolus.enemy import Enemy

class HittableCrystal(Hittable):
    def __init__(self, next_level=None):
        Entity.ignore_paused = True

        super().__init__(model=None, scale=2, origin_y=-.5, color=color.violet)
        self.next_level = next_level
        self.graphics = Entity(parent=self, model='diamond', shader=matcap_shader, texture='matcap_star_white', origin_y=-.5)
        self.rays = [Entity(model='cube', parent=self.graphics, scale=.5, scale_z=.25, y=.5, rotation=rot, enabled=False) for rot in ((0,0,0), (0,0,90), (90,0,0))]


    def enter(self):
        application.paused = True
        self.collision = False
        self.ignore = True
        impact_particles = play_particle_system('hit_impact', position=self.position+Vec3(0,.5,0), billboard=True, scale=.25)
        self.graphics.blink(duration=.2)
        self.graphics.animate('rotation_y', 360, duration=.5, curve=curve.out_expo)
        for line in self.rays:
            line.enabled = True
            line.animate('scale_z', 50, duration=.2)
            line.animate('scale_y', 0, duration=.2)
            line.animate('scale_x', 0, duration=.2)
        # camera.overlay.fade_in(duration=.5)
        print('enter')
        Entity.ignore_paused = False

        # @after(.6, entity=self, ignore_paused=True)
        # def _goto_level():
        #     if self.next_level is None:
        #         print_warning('Door has no next_level assigned')
        #     self.enabled = False
        #     GOTO_LEVEL(self.next_level)
        #     camera.overlay.fade_out(duration=.1)
        #     application.paused = False

if __name__ == '__main__':
    app = Ursina()
    from hyposolus.player import Player
    PLAYER = Player(position=Vec3.back*3, gravity=0)
    # from hyposolus.level_loader import instance

    # GOTO_LEVEL('sword')
    Entity(model='plane', scale=20, color=color.gray)
    door = HittableCrystal()
    door.world_parent = instance.level_parent
    # door.next_level = level_folder / 'beginner_hub.voroterra'
    door.world_position = PLAYER.world_position + (Vec3.forward*10)
    # EditorCamera()
    app.run()