from hyposolus import *
from hyposolus.spells import Buff
from hyposolus.hittable import Hittable
from ursina.physics import PhysicsEntity, MeshCollider, SphereCollider


class ShortDistanceTeleportation(Buff):
    '''Teleports you.'''

    def __init__(self, target):
        super().__init__(target=target, duration=1, infinite_duration=True)

    def after_recieved_damage(self, attacker, damage, spell=None):
        if spell is None and self.target.active:
            self.target.enter()


class Door(Hittable):
    loading_screen = Entity(parent=camera.overlay, enabled=False)
    loading_screen.spinner = Entity(parent=camera.ui, scale=.075, world_parent=loading_screen, position=Vec3.zero, z=-1, model='diamond', origin_y=-.5, shader=matcap_shader, texture='matcap_star_white')
    loading_screen.spinner.animate('rotation_y', 360, duration=2, loop=True, curve=curve.linear, ignore_paused=True)
    loading_screen.text = Text(parent=camera.ui, y=-.05, scale=1, world_parent=loading_screen, z=-1, text='Loading', origin=(0,0), color=color.hex('#c954c1'))
    # camera.overlay.color = color.black

    def __init__(self, next_level=None, cost=dict(Sand=10)):
        Entity.ignore_paused = True

        super().__init__(model='wireframe_cube', scale=1, active=False, color=color.violet, visible_self=False)
        self.next_level = next_level
        self.crystal = PhysicsEntity(parent=self, model='diamond', shader=matcap_shader, texture='matcap_star_white', scale=2, y=1.5, collider='sphere')
        self.rays = [Entity(model='cube', parent=self.crystal, scale=.5, scale_z=.25, y=1, rotation=rot, enabled=False) for rot in ((0,0,0), (0,0,90), (90,0,0))]

        self.direction_pointer = PhysicsEntity(parent=self, model=copy(effect_primitives['pyramid']), rotation_x=90, z=1.75, shader=self.crystal.shader, texture=self.crystal.texture, collider='mesh', scale=.75*1.5, scale_y=2.5, y=(self.crystal.scale_y*.5)+.5)
        # self.door = Entity(parent=self, model='hyposolus_door')
        # self.arch = Entity(parent=self, scale=1.5, model='hyposolus_arch', color=color.light_gray, z=1)
        # self.arch.world_parent = scene
        # self.arch.rb = RigidBody(entity=self.arch, shape=MeshCollider(self.arch.model), kinematic=True)

        # self.plane = Entity(model='quad', parent=self.arch, shader=portal_shader, texture='stars', origin_y=-.5, z=-.2, scale=(.8, 1.3))

        # for i in range(4):
        #     Entity(model='quad', parent=self.plane, shader=portal_shader, texture='stars', origin_y=-.5, z=-.05-(i*.05), alpha=.5)

        # self.door = Entity(model='cube', origin_y=-.5, collider='box', parent=self.crystal, scale=(2,3), color=color.gray, texture='white_cube', texture_scale=Vec2(5,8), )
        self.barrier = PhysicsEntity(parent=self.crystal, model='icosphere_shield', collider='sphere', y=.1, scale=1., shader=matcap_shader, texture='matcap_brass', texture_scale=Vec2(5,8))
        # RigidBody(entity=self.barrier, collider=SphereCollider())
        # PhysicsEntity(world_parent=self.barrier, collider='sphere')
        self.barrier.animate('rotation_y', -360, duration=12, curve=curve.linear, loop=True)
        # self.unlocked = False
        self.line = Entity(parent=self.direction_pointer, model='cube', color=color.white, scale=.1, origin_y=-.5, scale_y=1000, y=.5)
        from hyposolus.interaction_zone import Shop
        from hyposolus.wallet import Currencies
        def _unlock():
            self.unlock_trigger.enabled = False
            self.barrier.enabled = False
            self.active = True
            # print('unlocked')
            play_particle_system('unlock', parent=self, rotation=Vec3.zero, position=Vec3(0,1,0), scale=1.5)
            Audio('unlock')

            if not LEVEL_LOADER.current_coordinates:
                return
            x, y = LEVEL_LOADER.current_coordinates * Vec2(1,2) # *2 on y because we use 2 rows per level
            if self.forward == Vec3.forward:
                y += 1
            elif self.forward == Vec3.left:
                x += 1
            elif self.forward == Vec3.down:
                y -= 1

            SAVE_DATA['unlocked_doors'].set(x, y, 1)
            savesystem.save()

            # self.
        self.unlock_trigger = Shop(PLAYER, parent=self, z=-1, cost=(Currencies.Sand(3), ), on_buy=_unlock)

        ShortDistanceTeleportation(target=self)
        Entity.ignore_paused = False

        # self.scale *= .5
    # def update(self):
    #     if distance(PLAYER, self) < 2:
    #         self.enter()
    # def unlock(self):



    def enter(self):
        if self.next_level is None:
            print_warning('Door has no next_level assigned')
            print_on_screen('No next_level found')
            return

        application.paused = True
        self.collision = False
        self.ignore = True
        impact_particles = play_particle_system('hit_impact', position=self.position+Vec3(0,.5,0), billboard=True, scale=.25)
        self.crystal.blink(duration=.2)
        self.crystal.animate('rotation_y', 360, duration=.5, curve=curve.out_expo)
        for line in self.rays:
            line.enabled = True
            line.animate('scale_z', 50, duration=.2)
            line.animate('scale_y', 0, duration=.2)
            line.animate('scale_x', 0, duration=.2)
        self.direction_pointer.blink()
        self.direction_pointer.animate('z', 250, duration=.6, curve=curve.linear)
        Audio('wire_blink', pitch=random.uniform(.9,1.1), volume=.8, ignore_paused=True)
        print('enter')
        PLAYER.enabled = False
        camera.overlay.fade_in(duration=.5)
        Entity.ignore_paused = False

        @after(.5, entity=self, ignore_paused=True)
        def _():
            __class__.loading_screen.enabled = True
            # __class__.loading_screen.spinner.scale_y = 0
            # __class__.loading_screen.spinner.animate('scale_y', .075, duration=.5, ignore_paused=True, curve=curve.out_bounce)

        @after(.6, entity=self, ignore_paused=True)
        def _goto_level():
            self.enabled = False
            GOTO_LEVEL(self.next_level)
            PLAYER.enabled = True
            camera.overlay.fade_out(duration=.1)
            __class__.loading_screen.enabled = False
            application.paused = False




if __name__ == '__main__':
    app = Ursina()
    from hyposolus.player import Player
    PhysicsEntity(model='plane', scale=20, color=color.gray, collider='box', texture='sand_2')
    PLAYER = Player(position=Vec3.back*3, y=0)
    from hyposolus.level_loader import instance
    # GOTO_LEVEL('sword')
    door = Door()
    # door.world_parent = instance.level_parent
    door.next_level = level_folder / 'beginner_hub.voroterra'
    door.world_position = PLAYER.world_position + (Vec3.forward*10)

    from ursina.physics import physics_handler
    physics_handler.show_debug = True
    # EditorCamera()

    def input(key):
        if key == '+':
            WALLET.Sand += 1
    app.run()