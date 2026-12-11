from hyposolus.common import *
from hyposolus.elements import Elements
from hyposolus.deal_damage import deal_damage
from hyposolus.loot import Loot
from hyposolus.deal_damage import element_colors
from hyposolus import items
from ursina import Circle
from ursina.physics import PhysicsEntity, raycast


# example hp scaling: # lvl.1 -> 100hp, lvl.10 -> 200hp, lvl.50 -> 1000hp, lvl.100 -> 2500hp
max_hp_scaling = make_gradient({'0':1, '1':1, '10':2, '50':100, '100':250})

class Enemy(Entity):
    default_values = dict(parent=scene, color=color.blue, model='wireframe_cube', origin_y=-.5, collider='box', visible_self=False, static=False, attack_range=4, show_health_bar=True)
    instances = []
    print_warning('create Enemy.instances')
    max_hp = 50
    damage:Elements = Elements(lightning=10)
    resistance:Elements = Elements()
    aggro_range = 8
    attack_speed = 1
    projectile_radius = 2
    projectile_speed = 3
    xp = 100
    loot = 'Sand'
    loot_table = (
        (items.HealthPickup, .1),
        (items.SandPickup, .5),
        )

    def __init__(self, graphics=None, arena=None, level=1, static=False, **kwargs):
        print('NEW ENEMY')
        if not isinstance(type(self).damage, Elements) or not isinstance(type(self).resistance, Elements):
            raise TypeError('fix types:', type(self))

        self.target = None
        try:
            self.target = PLAYER
        except:
            pass

        self.arena = arena
        self.buffs = []
        self.level = level

        super().__init__(**__class__.default_values | kwargs)
        self.graphics_parent = Entity(name='Enemy.graphics_parent', parent=self.parent, world_position=self.world_position, loose_parent=self)
        self.static = static

        if graphics is None:
            self.graphics = self
        else:
            self.graphics = graphics
            self.graphics.parent = self.graphics_parent
            self.graphics.position = Vec3.zero
        self.graphics.name = 'Enemy.graphics'

        if self.show_health_bar:
            self.health_bar_bg = Button(name='health_bar_bg', parent=self.graphics_parent, y=2, model=Quad(radius=.5, aspect=2.5/.2), color=color.hsv(0,0,.1), world_scale=(2.5,.2,.1), billboard=True, unlit=True, shader=unlit_shader, texture=None,
                # text='??', text_origin=(0,-.5), text_size=.5,
                )
            self.health_bar = Entity(name='health_bar', parent=self.health_bar_bg, color=color.red, z=-.01, x=-.5, origin_x=-.5, model=Quad(radius=.5, aspect=2.5/.2))


        self.max_hp = type(self).max_hp * max_hp_scaling[self.level]
        # print('------------enemy_ level:', self.level, self.max_hp)
        self._hp = self.max_hp
        self.hp = self.max_hp

        self.damage =     Elements(**{key: value * max_hp_scaling[self.level] for key, value in type(self).damage.items()})
        self.resistance = Elements(**{key: value * max_hp_scaling[self.level] for key, value in type(self).resistance.items()})

        self.attack_speed = type(self).attack_speed
        self.attack_sequence = Sequence(Func(self.attack), Wait(self.attack_speed), loop=True)
        self.animations.append(self.attack_sequence)
        self.attack_sequence.start()

        self.hurt_sound:str = 'hurt'

        self.death_animation = Sequence(
            Wait(.05),
            Func(setattr, self.graphics, 'ignore', True),
            Func(setattr, self.graphics, 'color', color.red),
            Func(self.graphics_parent.animate_scale, 0, duration=.5, curve=curve.out_expo),
            # self.graphics_parent.scale_y = .5
            Wait(.5),
            auto_play=False)

        self.death_particle_system:str = 'enemy_death'
        self.death_sound:str = 'explosion'

        if not self.static:
            def lerp_graphics():
                self.graphics_parent.world_position = lerp_exponential_decay(self.graphics_parent.world_position, self.world_position, time.dt*5)
            self.graphics_parent.update = lerp_graphics

            # self.animations.append()
            self.shadow = Entity(name='shadow', parent=self.graphics_parent, model='plane', texture='radial_gradient', scale=1.5, y=.01, color=color.black)

            self.aggroed = False
            self.aggro_range = type(self).aggro_range
            # self.max_range_indicator = Entity(parent=self, loose_parent=self, model=Circle(resolution=16, radius=1, mode='line', thickness=5), scale=self.aggro_range, color=color.white, alpha=.5, rotation_x=90, unlit=True)
            # self.max_range_indicator.world_parent = scene
            # self.aggro_range_indicator = Entity(parent=self.graphics_parent, model=Circle(resolution=16, radius=1, mode='line', thickness=5), scale=self.aggro_range, color=color.white, alpha=.5, rotation_x=90, unlit=True)

        # self.attack_range_indicator = Entity(parent=self.graphics_parent, model=Circle(resolution=16, radius=1, mode='line', thickness=5), scale=self.attack_range, color=color.pink, alpha=.1, rotation_x=90, unlit=True)
        # hit_info = raycast(self.world_position, Vec3.down, 5)
        # if hit_info.hit:
        #     self.world_position = hit_info.world_point
        self.org_shader = self.graphics.shader
        self.org_texture = self.graphics.texture
        self.org_color = self.graphics.color

        print_warning('append ', self, 'to Enemy.instances...', self.__class__)
        Enemy.instances.append(self)


    def attack(self):
        # print('attack')
        if not self.target:
            print('Enemy: no target, instantiate Player?')
            return

        dist = distance(self.target.world_position, self)
        # print('dist', dist)
        if not self.static:
            if dist > self.aggro_range:
                self.aggroed = False
                # self.graphics.color = color.violet
                return
            if not self.aggroed:
                self.aggroed = True
                # self.graphics.color = color.pink

        if dist < self.attack_range:
            self.launch_attack(dist)

        elif not self.static:    # move closer
            self.look_at_xz(self.target.world_position)
            ray = raycast(self.world_position + self.forward + Vec3(0,.5,0), Vec3.down, distance=1)
            if ray.world_point:
                self.world_position = ray.world_point
            # self.world_position += self.forward
            # self.move_closer_sequences = self.animate_position(I.position+I.forward, duration=.5, curve=curve.out_expo)

    def launch_attack(self, dist):

        duration = dist / type(self).projectile_speed
        # print('spawn new attack circle')
        max_value = max(self.damage.values())
        if max_value < 0:
            return

        # print('fff', self.damage.items(), max_value)
        primary_element = [key for key, value in self.damage.items() if value == max_value][0]
        damage_color = element_colors[primary_element]
        # print(self.__class__, self.damage, 'primary', primary_element, damage_color)

        projectile = Entity(model='diamond', color=damage_color, scale=.25, position=self.world_position+Vec3.up, unlit=True)
        projectile.animate_x(self.target.world_position.x, duration=duration, curve=curve.linear)
        projectile.animate_z(self.target.world_position.z, duration=duration, curve=curve.linear)
        projectile.animate_y(self.target.world_position.y+2, duration=duration, curve=curve.out_expo_boomerang)
        projectile.animate_rotation(Vec3(360*10), duration=duration, curve=curve.out_expo)
        destroy(projectile, delay=duration)

        damage_zone = Entity(model='circle', scale=type(self).projectile_radius, color=damage_color, alpha=.5, rotation_x=90, unlit=True, always_on_top=True)
        damage_zone.world_position = self.target.shadow.world_position
        damage_zone.scale = .05
        damage_zone.animate_scale(type(self).projectile_radius, duration=duration, curve=curve.linear)
        damage_zone.fade_out(delay=duration, duration=.25)
        destroy(damage_zone, delay=duration+.3)
        # play_particle_system(self.target.world_position)
        impact_particles = play_particle_system('hit_impact', position=self.world_position+(Vec3.up*.5), billboard=True, scale=.25)
        impact_particles = invoke(play_particle_system, 'enemy_death', position=self.target.world_position, billboard=True, scale=.5, delay=duration)

        check_if_hit_call = invoke(self.check_if_hit, world_position=self.target.world_position, damage_zone=damage_zone, delay=duration)
        self.animations.append(check_if_hit_call)
        # damage_zone.animations.append(destroy(damage_zone, delay=duration+.5))

    def check_if_hit(self, world_position, damage_zone):
        # print(distance(self.target.world_position, world_position))
        if distance(self.target.world_position, world_position) < type(self).projectile_radius:
            deal_damage(self, self.target, self.damage)
            camera.shake()


    # def position_setter(self, value):
    #     super().set_position(value)
    #     if self.static:
    #         self.graphics_parent.position = value



    def update(self):
        if self.show_health_bar:
            self.health_bar_bg.alpha = max(0, self.health_bar_bg.alpha - (time.dt*.2))
            self.health_bar.alpha = max(0, self.health_bar.alpha - (time.dt*.2))


    @property
    def hp(self):
        return self._hp

    @hp.setter
    def hp(self, value):
        if value == self.max_hp:
            return

        # print('-----------', self._hp, '-->', value, value-self._hp)
        difference = value-self._hp

        self._hp = value
        if value <= 0:
            self.die()
            return

        if difference < 0:  # lost hp
            if self.show_health_bar:
                self.health_bar_bg.alpha = 1
                self.health_bar.scale_x = self.hp / self.max_hp
                self.health_bar.alpha = 1
                self.health_bar.animate_color(color.orange, duration=.4, curve=curve.linear_boomerang)
                self.health_bar.model =Quad(radius=.5, aspect=self.health_bar.world_scale_x/self.health_bar.world_scale_y)
                self.health_bar.origin_x = -.5
                # self.health_bar_bg.text = f'{int(value)}/{int(self.max_hp)}'

            @after(.1)
            def _():
                Audio(self.hurt_sound, pitch=random.uniform(.9,1.1), volume=.05)


            # invoke(setattr, self.graphics, 'shader', lit_with_shadows_shader, delay=.3)
            # ursfx([(0.0, 0.0), (0.1, 0.9), (0.15, 0.75), (0.37, 0.37), (1.0, 0.0)], volume=0.75, wave='noise', pitch=-14, pitch_change=-12, speed=2.0)


    # duplicate from player.py
    def add_buff(self, buff_instance):
        matching_buffs = [e for e in self.buffs if e.__class__ == buff_instance.__class__]
        if matching_buffs:    # already has buff, so reset duration_left and return
            matching_buffs[0].duration_left = buff_instance.duration
            return
        self.buffs.append(buff_instance)
        # buff_icon = self.ui.add_buff_icon(buff_instance)

    def remove_buff(self, buff_instance):
        self.buffs.remove(buff_instance)
        buff_instance.on_removed()
        # self.ui.buff_icons.remove(buff_instance.buff_icon)
        # destroy(buff_instance.buff_icon)
        # self.ui.layout_buffs()
        destroy(buff_instance)


    def die(self):
        if self in Enemy.instances:
            Enemy.instances.remove(self)
            print_warning('removce', self, 'from enemy.instances')

        # self.ignore = True
        for a in self.animations:
            if a:
                a.kill()
        self.graphics_parent.ignore = True
        if self.death_animation is not None:
            self.death_animation.start()

        if self.show_health_bar and self.health_bar:
            self.health_bar_bg.enabled = False

        PLAYER.xp += self.xp
        delay = .01
        if self.death_animation is not None:
            delay = self.death_animation.duration

        @after(delay)
        def _(position=self.graphics_parent.world_position):
            play_particle_system(self.death_particle_system, position=position+(Vec3.up*.5), scale=1.5)
            # crystals = ParticleSystem(position=position+Vec3.up, scale=1, start_size=Vec3(1,1.5,1) * .5, end_size=Vec3(1,1.5,1) * .2, auto_play=False, mesh='diamond', size_curve=curve.in_bounce, start_color=(color.white), spin=Vec3(200,200,200), rotation_randomness=Vec3(360), num_particles=0, spawn_points=[v.xzy for v in Circle(radius=.75, resolution=5).vertices][::-1], move_directions='forward', spawn_type='random', lifetime=1, delay=.4, spawn_interval=.05, shader=matcap_shader, texture='matcap_crystal_small', bounce=2, bounce_curve=curve.out_expo, name='spawn_gems', seed=0,)

            # invoke(crystals.play, delay=.0)
            # def _move_toward_player():
            #     crystals.position = lerp_exponential_decay(crystals.position, PLAYER.position+Vec3.up, time.dt*1)
            # crystals.update = _move_toward_player
            # crystals.ignore = True
            # # crystals.animate_position(PLAYER.position+Vec3.up, duration=.5)
            # crystals.look_at_xz(PLAYER.position)
            # invoke(setattr, crystals, 'ignore', False, delay=.5)

            # ursfx([(0.0, 1.0), (0.1, 0.5), (0.25, 0.5), (0.46, 0.5), (1.0, 0.0)], volume=1.0, wave='noise', pitch=random.randint(-17-5,-17+5), speed=2.0)
            @after(.2)
            def _():
                Audio(self.death_sound, pitch=random.uniform(1-.1,1+.1))
            #     ursfx([(0.0, 0.0), (0.03, 0.89), (0.12, 0.41), (0.53, 0.27), (1.0, 0.0)], volume=.25, wave='noise', pitch=-12, speed=1.0)
            # def _2(position=position):
            #     HitNumber(position=position+Vec3.up, value='+12', color=color.cyan, world_scale=20, duration=1.5)



            # # print('----------------------------------------')

        for i, e in enumerate(type(self).loot_table):
            @after(.5+(.1*i))
            def _drop_loot(world_position=self.world_position):
                Item, chance = e
                if random.random() <= chance:
                    loot = Item(position=world_position)
                    loot.world_parent = self.parent

        destroy(self, delay=delay)




if __name__ == '__main__':
    from hyposolus.enemy import Enemy
    app = Ursina()

    from hyposolus.player import Player
    player = Player(position=Vec3(0,0,-10))
    PhysicsEntity(model='plane', scale=32, collider='box', texture='grass')

    from hyposolus.enemies import PinkSlime


    class MercurySlime(Enemy):
        damage = Elements(lightning=20)
        def __init__(self, **kwargs):
            graphics = Entity(model='icosphere', shader=matcap_shader, texture='matcap_crystal_small', origin_y=-.5, y=-1, scale=1.5, name='MercurySlime graphics')
            graphics.animate_scale_y(graphics.scale_y*.75, curve=curve.out_expo_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
            graphics.animate_scale_x(graphics.scale_x/.75, curve=curve.out_circ_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
            graphics.animate_scale_z(graphics.scale_z/.75, curve=curve.out_circ_boomerang, duration=1, loop=True, auto_destroy=False, auto_play=True)
            super().__init__(graphics=graphics, **kwargs)
            # print('aaaaaaaaaaaaaaMercurySlime', graphics, self.graphics, graphics == self.graphics, graphics.parent == self.graphics_parent)
            # graphics.parent=self.graphics_parent
            # graphics.position = Vec3.zero


    pink_slime = PinkSlime(target=player, z=3)
    # pink_slime = PinkSlime(target=player, z=3, x=5, level=10)
    # pink_slime.graphics.shader = lit_with_shadows_shader
    # pink_slime.graphics.color = color.red


    # e = MercurySlime(target=player, x=-3)
    # print(e.__class__.damage)
    # e.shader = matcap_shader
    # e.graphics_parent.shader = matcap_shader
    # e.graphics.shader = normals_shader

    # static_enemy = Enemy(target=player, static=True, x=4, attack_range=0, visible_self=True, scale=Vec3(2,3,2), graphics=Entity(model='cube'))

    DirectionalLight().look_at(Vec3(2,-1,1))


    def input(key):
        if key == 'c':
            e = Enemy(target=player, damage={'crystal':0, 'sky':5}, xp=20)
        elif key == 'r':
            for e in Enemy.instances:
                # destroy(e.graphics)
                # destroy(e.graphics_parent)
                destroy(e)

        if key == 'space':
            # print('------------------', Enemy.instances)
            for enm in Enemy.instances:
                # print('DDDDDDDDDDDDDDDdestroy', enm.__class__, enm.graphics_parent, enm.graphics)
                destroy(enm)
                # for _ in scene.entities[:-5]:
                #     print(_)
                # destroy(e.graphics_parent)
                # destroy(e.graphics)

            # print('------------------', Enemy.instances)
            # Enemy.instances.clear()
    # EditorCamera()



    import sys
    # print([value for key,value in sys.modules.items() if 'enemy' in str(value)])
    app.run()
