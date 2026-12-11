from hyposolus.common import *
from hyposolus.enemy import Enemy
from hyposolus.spells import Buff
from hyposolus.hyposolus_shader import hyposolus_shader

from math import floor

ENTER_DURATION = 1
EXIT_DURATION = 1

class TemporalCrystalPassive(Buff):
        '''Hit to enter the crystal dimension.'''
        shape = ''
        element = ''

        def __init__(self, target):
            super().__init__(target=target, duration=1, infinite_duration=True)
            self.hit_counter = 0
            self.prev_hit_timestamp = time.time()

        def after_recieved_damage(self, attacker, damage):
            if time.time() - self.prev_hit_timestamp > 3:   # reset counter if it's bee more than 3s since you've hit it
                self.hit_counter = 0

            self.hit_counter += 1
            if self.hit_counter >= 3:
                self.target.activate()
                return

            self.prev_hit_timestamp = time.time()


class TemporalCrystal(Enemy):
    max_hp = 999
    level = 1
    default_values = dict(color=color.white, attack_range=0, max_hp=999, show_health_bar=False, origin_y=0, visible_self=True, texture='matcap_temporal_crystal')

    def __init__(self, level_parent, enemies_to_spawn:list[dict], arena_size=Vec3(32,32,32), level=1, **kwargs):
        super().__init__(static=True, **(__class__.default_values | kwargs))
        self.buffs = [TemporalCrystalPassive(target=self), ]
        self.arena_size = arena_size
        self.margin = Vec3(.25,0,.25)
        self.level = level

        self.ground_plane = Entity(parent=self, model='plane', scale=arena_size, collider='box', enabled=False, visible_self=False)
        self.ground_graphics = Entity(parent=self.ground_plane, model='plane', world_scale=1, shader=hyposolus_shader, texture='black_sand')
        self.walls = Entity(parent=self.ground_graphics, model='cube', origin_y=-.5, texture='vertical_gradient', scale_y=0, alpha=0)

        self.active = False
        self.cleared = False
        self.level_parent = level_parent
        self.enemies_to_spawn = enemies_to_spawn
        self.enemy_instances = []
        self.finished_spawning_enemies = False

        self.death_animation = Sequence(
                Func(self.graphics.shake, duration=1),
                Wait(1),
            )
        self.scaler = Entity(parent=self)


    def update(self):
        if self.cleared:
            return

        if self.active:
            PLAYER.world_x, PLAYER.world_z = rect_clamp_xz(PLAYER.world_position.xz, self.enter_position.xz, self.arena_size.xz, self.margin.xz)
            PLAYER.y = max(PLAYER.y, self.ground_plane.y)

            for e in self.enemy_instances:
                e.world_x, e.world_z = rect_clamp_xz(e.world_position.xz, self.enter_position.xz, self.arena_size.xz, self.margin.xz)

            if self.finished_spawning_enemies and len(self.enemy_instances) <= 0:
                self.on_cleared()


    def activate(self):
        if self.active or self.cleared:
            print('arena is already active')
            return
        print('activate arena')
        self.active = True
        self.enter_position = PLAYER.world_position
        self.enter_camera_rotation = PLAYER.camera_controller.rotation
        self.enter_camera_z = camera.z
        self.graphics_parent.world_parent = scene
        self.graphics.animate_shader_input('alpha_cutoff', 0, duration=.5, curve=curve.linear, unscaled=True)

        self.ground_plane.world_position = self.enter_position
        application.time_scale = .1

        # music_system.temporarily_override('jiva_battle.mp3')

        @after(.75, entity=self)
        def _():
            # self.graphics.animate('scale_y', 0, duration=.25, unscaled=True)
            invoke(self.graphics.disable, delay=.25)
            application.time_scale = 1

        self.ground_plane.enabled = True
        self.ground_graphics.animate('scale_x', 1, duration=.5, unscaled=True)
        self.ground_graphics.animate('scale_z', 1, duration=.5, delay=.5, unscaled=True)
        self.walls.animate('scale_y', .1, delay=.25, duration=.5)

        self.collider = None
        self.world_parent = scene
        # self.level_parent.enabled = False
        self.scaler.world_position = self.enter_position
        self.level_parent.world_parent = self.scaler
        self.scaler.animate('scale_y', 0, duration=ENTER_DURATION, curve=curve.out_expo, unscaled=True)
        self.scaler.animate('world_y', self.enter_position.y-3, duration=ENTER_DURATION, curve=curve.out_expo, unscaled=True)
        invoke(self.scaler.disable, delay=ENTER_DURATION, unscaled=True)

        # self.graphics_parent.animate_scale(self.arena_size*Vec3(1,0,1), duration=ENTER_DURATION, curve=curve.out_expo, unscaled=True)
        # invoke(self.graphics_parent.disable, delay=ENTER_DURATION, unscaled=True)
        # for e in self.entities_to_fade:
        #     e.animate('alpha', 0, duration=3, curve=curve.out_expo)

        player_grid_pos = self.ground_plane.get_position(PLAYER).XZ
        # print('player_grid_pos:', player_grid_pos)

        for i, enemy_class in enumerate(self.enemies_to_spawn):
            @after(3+(i*.5), entity=self)
            def _spawn_enemy():
                # print('spawn enemy')
                pos = self.enter_position + (random.random() * self.arena_size * .5 * Vec3(1,0,1))
                spawn_effect = Entity(model='cube', scale=Vec3(.5,10,.5), origin_y=-.5, position=pos, color=color.azure)
                spawn_effect.animate('scale_y', 0, duration=.2)
                destroy(spawn_effect, delay=.2)

                @after(.2, entity=self)
                def _(pos=pos):
                    e = enemy_class(position=pos, level=self.level)
                    e.on_destroy = Func(self.enemy_instances.remove, e)
                    self.enemy_instances.append(e)

        @after(4+(i*.5), entity=self)
        def _():
            self.finished_spawning_enemies = True


    def on_cleared(self):
        # print('cleared')
        self.cleared = True
        self.active = False
        self.collision = None
        application.paused = True
        camera.overlay.animate_color(color.white, duration=EXIT_DURATION, curve=curve.linear, ignore_paused=True)

        @after(EXIT_DURATION, ignore_paused=True, entity=self)
        def _on_faded_white():
            # reset camera
            PLAYER.world_position = self.enter_position
            PLAYER.camera_controller.rotation = self.enter_camera_rotation
            camera.z = self.enter_camera_z
            camera.overlay.animate_color(color.clear, duration=1, curve=curve.in_expo, ignore_paused=True)

            @after(.5, ignore_paused=True, entity=self)
            def _after_fade_finished():
                self.ground_plane.enabled = False
                self.graphics.enabled = True

                application.paused = False
                # self.level_parent.enabled = True
                self.scaler.animate('scale_y', 1, duration=EXIT_DURATION, curve=curve.out_expo, unscaled=True)
                self.scaler.animate('world_y', self.enter_position.y, duration=EXIT_DURATION, curve=curve.out_expo, unscaled=True)
                # for e in self.entities_to_fade:
                #     e.animate('alpha', 1, duration=EXIT_DURATION, curve=curve.out_expo)
                invoke(self.scaler.enable, delay=0, unscaled=True)
                self.graphics.enabled = True
                self.graphics.set_shader_input('alpha_cutoff', 1)
                self.graphics.animate('color', color._8, duration=2, curve=curve.in_expo, unscaled=True)
                self.graphics.animate_shader_input('alpha_cutoff', 0, duration=2, curve=curve.linear, unscaled=True)
                # self.graphics.animate('y', 4, delay=0, duration=4, curve=curve.in_expo, unscaled=True)
                self.scaler.scale_y = 1
                self.level_parent.world_parent = scene


                @after(4, unscaled=True, entity=self)
                def _():
                    # print(self.graphics_parent.enabled, self.graphics_parent.scale, self.graphics.scale, self.graphics.enabled, self.graphics.visible)

                    self.graphics.color = color.white
                    self.die()



        # music_system.stop_override()

def rect_clamp_xz(pos:Vec2, rect_pos:Vec2, rect_size:Vec2, margin=Vec2.zero):
    x, y = pos
    return Vec2(
        clamp(x, rect_pos.x-(rect_size.x*.5)+margin.x, rect_pos.x+(rect_size.x*.5)-margin.x),
        clamp(y, rect_pos.y-(rect_size.y*.5)+margin.y, rect_pos.y+(rect_size.y*.5)-margin.y),
        )

def box_clamp(pos:Vec3, box_pos:Vec3, box_size:Vec3, margin=Vec3.zero):
    return Vec3(
        clamp(pos.x, box_pos.x-(box_size.x/2)+margin.x, box_pos.x+(box_size.x/2)-margin.x),
        clamp(pos.y, box_pos.y-(box_size.y/2)+margin.y, box_pos.y+(box_size.y/2)-margin.y),
        # clamp(pos.z, box_pos.z-(box_size.z/2)+margin.z, box_pos.z+(box_size.z/2)-margin.z),
        clamp(pos.z, box_pos.z-(box_size.z/2)+margin.z, box_pos.z+(box_size.z/2)-margin.z),
        )


def is_inside(entity, box):
    return (
            entity.world_x > (box.world_x-box.world_scale_x/2) and entity.world_x < (box.world_x+box.world_scale_x/2)
        and entity.world_y > (box.world_y-box.world_scale_y/2) and entity.world_y < (box.world_y+box.world_scale_y/2)
        and entity.world_z > (box.world_z-box.world_scale_z/2) and entity.world_z < (box.world_z+box.world_scale_z/2)
        )

if __name__ == '__main__':
    from player import Player
    from enemies import PinkSlime
    app = Ursina()

    Player()
    level_parent = Entity(scale=(2,1,2), position=(-5,0,-5))
    ground = Entity(parent=level_parent, model='plane', scale=50, texture='grass', collider='box')
    for _ in range(10):
        Entity(model='cube', scale=(3,6,3), position=(random.uniform(-25,25),3,random.uniform(-25,25)),     texture='white_cube', collider='box', parent=level_parent)

    # music_system.play('crystals.mp3')
    arena = TemporalCrystal(parent=level_parent, position=Vec3(7,4,7), level_parent=level_parent, scale=3, model='icosphere', collider='mesh', graphics=Entity(model='icosphere', scale=3, shader=matcap_shader, texture='matcap_temporal_crystal'), visible_self=False, enemies_to_spawn=[PinkSlime, ], pattern=Array3D(3,3,3, default_value=1))
    # arena.graphics = Entity(model='icosphere', shader=matcap_shader, texture='matcap_crystal_small')
    # arena.graphics_parent.position = arena.position
    # arena.graphics.parent = arena.graphics_parent
    # arena.model = 'icosphere'
    # arena.collider = 'mesh'
    # arena.wireframe = True

    from sky_generator import SkyGenerator
    sky_generator = SkyGenerator()
    sky_generator.gradient_editor.value = {'0': '#4b5887ff', '30': '#bfe7f3ff', '31': '#bfe7f3ff'}
    sky_generator.generate()
    app.run()