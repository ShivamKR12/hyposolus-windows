from hyposolus.common import *
from ursina.prefabs.health_bar import HealthBar
from ursina import Circle
from hyposolus.info_panel import InfoPanel
from hyposolus.spells import get_enemies_in_range

SCAN_DURATION = 1

class Scanner(Entity):
    defaults = dict(parent=camera.ui, ignore_paused=True)
    discovered = set()

    def __init__(self, **kwargs):
        super().__init__(**(__class__.defaults | kwargs))
        self.progress_bar = HealthBar(parent=self, position=(0,.025), origin=(0,0), max_value=SCAN_DURATION, value=0, animation_duration=0, show_text=False, enabled=False, bar_color=color.azure, ignore_paused=True)
        self.label = Text('Scanning...', world_parent=self.progress_bar, y=1.75, origin=(0,.5))
        self.is_scanning = False
        self.is_showing_results = False
        self.max_scans = 3
        self.bg = Entity(parent=self, z=1, model='quad', texture='vignette', scale=(camera.aspect_ratio, 1), color=hsv(0,0,0,.5), collider='box', on_click=self.close, enabled=False, ignore_paused=True)
        self.texts = []

    def input(self, key):
        if key == 't' and not self.is_showing_results:
            self.progress_bar.enabled = True
            self.progress_bar.animate_scale_y(.025)
            self.is_scanning = True
            PLAYER.can_move = False
            PLAYER.stop_movement(source=self)

        elif key == 't up' and not self.is_showing_results:
            self.stop_scan()

        elif self.is_showing_results:
            if key in ('space', 'attack', 'jump'):
                print('sefiksepfoskefpseofksepofk')
                self.close()

            elif key == 'escape':
                self.close()
                return True # eat input


    def stop_scan(self, unpause=True):
        if unpause:
            application.paused = False
            # if not self.is_showing_results:
        PLAYER.try_resume_movement(self)
        self.is_scanning = False
        self.progress_bar.value = 0
        self.progress_bar.animate_scale_y(.01, duration=.2)
        invoke(self.progress_bar.disable, delay=.2, ignore_paused=True)


    def close(self):
        application.paused = False
        PLAYER.try_resume_movement(self)
        self.bg.animate('alpha', 0, duration=.1)
        # invoke(self.bg.disable, delay=.1)
        invoke(self.bg.disable, delay=0)
        [destroy(e) for e in self.texts]
        self.texts.clear()
        self.is_showing_results = False


    def update(self):
        if self.is_showing_results:
            return
        if self.is_scanning:
            self.progress_bar.value += time.dt

            if self.progress_bar.value >= self.progress_bar.max_value:
                self.is_scanning = False
                self.finish_scan()


    def finish_scan(self):
        self.stop_scan(unpause=False)
        self.is_showing_results = True

        radial_particle = Entity(position=PLAYER.position+(Vec3.up*.02), model=Circle(resolution=16, radius=.5, mode='line', thickness=5), color=color.azure, rotation_x=90, unlit=True)
        radial_particle.animate_scale(25, duration=.25, curve=curve.out_expo)
        radial_particle.animate_color(hsv(300,1,1,0), duration=.25, curve=curve.out_expo)
        destroy(radial_particle, delay=25)

        self.bg.enabled = True
        self.bg.alpha = 0
        self.bg.animate('alpha', .5, duration=.25)
        # print_on_screen('SCAN')
        targets = get_enemies_in_range(PLAYER.world_position, 25)[:self.max_scans]
        total_duration = .1 + (len(targets)*.15)

        # from hyposolus.enemy import Enemy
        # print('---', len(Enemy.instances), len(targets))
        # particles = [spawn_particle(model=Cone(4), rotation_x=180, position=target.world_position+(Vec3.up*2), scale=.5, color=color.azure) for i, target in enumerate(targets)]
        for i, target in enumerate(targets):
            @after(.1 + (i*.15), ignore_paused=True)
            def _(target=target):
                particle = Entity(model=Cone(4), rotation_x=180, position=target.world_position+(Vec3.up*1.5), scale=.5, color=color.azure, ignore_paused=True)
                particle.animate('rotation_y', 360, duration=2, loop=True, curve=curve.linear)
                particle.animate_color(color.pink, delay=.1, duration=.5)
                self.texts.append(particle)
                new = '<orange>new<white>\n\n' if target.__class__.__name__ not in __class__.discovered else '<smoke>'
                new = target.__class__.__name__ not in __class__.discovered
                t = InfoPanel(target.__class__, new, position=target.position + (Vec3.up*4))
                self.texts.append(t)

        @after(total_duration, ignore_paused=True)
        def _():
            application.paused = True
            PLAYER.camera_controller.ignore_paused = True
            [__class__.discovered.add(t.__class__.__name__) for t in targets]


if __name__ == '__main__':
    app = Ursina(fullscreen=0)

    ground = Entity(model='plane', scale=20, texture='grass', collider='box')
    from player import Player
    PLAYER = Player()

    scanner = Scanner()

    from enemies import *
    PinkSlime(position=(1,0,4))
    ArmoredSlime(position=(4,0,7))
    CloudSlime(position=(-4,0,5))
    Sky(texture='sky_shadowbringers')
    from pause_menu import PauseMenu
    PauseMenu()

    app.run()
