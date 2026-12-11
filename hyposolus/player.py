from hyposolus import *

from ursina.prefabs.health_bar import HealthBar
from ursina.scripts.smooth_follow import SmoothFollow
from hyposolus.third_person_controller_old import ThirdPersonController
from hyposolus.player_ui import PlayerUI
from hyposolus.xp import xp_per_level, xp_to_level
from hyposolus.blink import Blink
import builtins
# Texture.default_filtering = 'bilinear'
from hyposolus.portal_shader import portal_shader
from hyposolus.enemy import Enemy
from hyposolus.hyposolus_shader import hyposolus_shader
from hyposolus.hookshot import Hookshot
from hyposolus.spells import Elements
from ursina.physics import PhysicsEntity, raycast


PLAYER_MATERIAL = dict(
    shader=portal_shader,
    texture='stars',
    texture_scale=Vec2(2),
    angle_texture=load_texture('matcap_mono'),
    matcap_texture=load_texture('matcap_mono_2'),
    )



from ursina.scripts.property_generator import generate_properties_for_class
@generate_properties_for_class()

class Player(ThirdPersonController):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.ui = PlayerUI(loose_parent=self)
        self.max_hp = 100
        self.hp = self.max_hp
        self.hp_regen = 0
        self.max_mana = 30
        self.mana = self.max_mana
        self.mana_regen = 2
        self._mana_regen_sequence = Sequence(Func(self.regen_mana), Wait(1), loop=True, started=True)
        # self.hp_regen = 1

        self.speed = 8
        self.speed_multiplier = 1

        # self.level = 1
        # self.max_level = 100
        self.xp = 0

        self.damage = Elements(sand=0, lightning=5, water=0)
        self.resistance = Elements(sand=0, lightning=0, water=0)
        self.luck = 4
        self.buffs = []

        self.respawn_position = Vec3.zero
        self.invulnerable = False
        self.can_attack = True

        self.origin_y = -.5
        self.collider = 'box'
        self.name = 'player'

        builtins.PLAYER = self
        player = self

        player.graphics.model = None
        # import matcaps
        player_texture = 'shiny_rainbow_2'
        player_texture = 'sky_shadowbringers'
        # player_texture = 'matcap_dall_e'
        player_texture = 'matcap_hyposolus'

        # run_sound = Audio('step', loop=True, autoplay=False, volume=.5, pitch=.8)
        player.animator.animations['run'] = FrameAnimation3d('mono_run_', fps=16, parent=player.graphics, scale=.75)
        # player.animator.animations['run'].on_enable = run_sound.play
        # player.animator.animations['run'].on_disable = run_sound.stop


        # player.animator.animations['run'].animations.append(Sequence(
        #                             Func(ursfx, [(0.0, 0.0), (0.14, 0.0), (0.25, 0.42), (0.47, 0.0), (1.0, 0.0)], volume=0.75, wave='noise', pitch=-20, pitch_change=3, speed=2.0), Wait(.5), loop=True, started=True))
        # player.animator.animations['run'].animations.append(Sequence(
        #                             Func(ursfx, [(0.0, 0.0), (0.08, 0.32), (0.34, 0.52), (0.56, 0.17), (1.0, 0.0)], volume=0.15, pitch=-3, wave='noise', speed=8), Wait(.5), loop=True, started=True))

        # run_particles = ParticleSystem(parent=player.animator.animations['run'], scale=1, speed=1, spawn_interval=.05, num_particles=1, mesh='quad', world_space=True, start_color=color.smoke, end_color=color.light_gray, start_size=.05, end_size=.2, size_curve=curve.out_expo_boomerang, direction_randomness=Vec3(360), auto_play=True, auto_destroy=True, loop_every=.1, name='run particles', billboard=True)

        # run_particles_2 = ParticleSystem(parent=player.animator.animations['run'], position=Vec3(0,.1,0), scale=1, speed=1, spawn_interval=.1, num_particles=1, lifetime=.75, mesh='icosphere', world_space=True, start_color=hsv(0,0,.7,.1), end_color=color.gray, start_size=1, end_size=0, direction_randomness=Vec3(360), auto_play=True, auto_destroy=True, loop_every=.1, name='run particles 2', )

        self.step_sound = Audio('step', parent=self, autoplay=False)
        def step():
            self.step_sound.volume = random.uniform(.05,.1)
            self.step_sound.pitch = random.uniform(.7,1)
            self.step_sound.play()

        self.run_sound = Sequence(step, Wait(.4), loop=True, started=True)
        player.animator.animations['run'].on_enable = Sequence(Wait(1/16), self.run_sound.start)
        player.animator.animations['run'].on_disable = self.run_sound.pause


        # FrameAnimation3d('hyposolus_run_', fps=16/2.083, shader=matcap_shader, double_sided=0, parent=player.animator.animations['run'], texture=player_texture, color=color.white)
        player.animator.animations['idle'] = FrameAnimation3d('mono_idle_', fps=8, loop='boomerang', parent=player.graphics, scale=.75)
        player.animator.animations['jump'] = FrameAnimation3d('mono_jump_', fps=16, loop=False, parent=player.graphics, scale=.75)
        player.animator.animations['slash_0'] = FrameAnimation3d('mono_slash_0_', fps=30, loop=False, parent=player.graphics, scale=.75)
        player.animator.animations['slash_1'] = FrameAnimation3d('mono_slash_1_', fps=30, loop=False, parent=player.graphics, scale=.75)
        player.animator.animations['slash_2'] = FrameAnimation3d('mono_slash_2_', fps=30, loop=False, parent=player.graphics, scale=.75)

        for e in player.animator.animations.values():
            e.material = PLAYER_MATERIAL
            e.double_sided = True
        # player.animator.animations['run'].set_shader_input('texture_scale', Vec2(.2))
        # player.animator.animations['idle'].set_shader_input('texture_scale', Vec2(.2))
        # player.animator.animations['jump'].set_shader_input('texture_scale', Vec2(.2))
        # player.animator.animations['slash_0'].set_shader_input('texture_scale', Vec2(.2))
        # player.animator.animations['slash_1'].set_shader_input('texture_scale', Vec2(.2))
        # player.animator.animations['slash_2'].set_shader_input('texture_scale', Vec2(.2))
        # self.graphics.model = effect_primitives['player']

        player.attack_script = player.add_script(Attack())
        player.ignore_list.append(player.attack_script.hitbox)

        self.blink = player.add_script(Blink())
        # self.hookshot = player.add_script(Hookshot())
        self.loot_collector = LootCollector(parent=self)

        self.is_in_battle = False
        self.time_out_of_battle = 0
        self.battle_music_handler = BattleMusicHandler(parent=self)


        # from hyposolus.scanner import Scanner
        # scanner = Scanner()

        from hyposolus.wallet import Currency, CurrencyHandler, currencies
        self.wallet = CurrencyHandler(currencies)

        from hyposolus.spell_menu import SpellMenu
        self.spell_menu = SpellMenu()

        from hyposolus.perks import PerksMenu
        self.perks_menu = PerksMenu()
        self.perks_menu.button.loose_parent = self.ui

        # from ursina.shaders.screenspace_shaders.camera_vertical_blur import camera_vertical_blur_shader
        # from ursina.shaders import ssao_shader
        # from ursina.shaders import fxaa_shader
        # _clip_plane_far = camera.clip_plane_far
        # camera.shader = fxaa_shader
        # camera.shader = camera_vertical_blur_shader
        # camera.set_shader_input('blur_size', .05)
        # camera.clip_plane_far = _clip_plane_far
        # camera.clip_plane_far = 2000

        # from ursina.shaders.screenspace_shaders.painterly_shader import painterly_shader
        # camera.shader = fxaa_shader
        # camera.clip_plane_near = 2

        # from gold_grab import GoldGrab
        # player.add_script(GoldGrab())


        # from hyposolus.mood_particles import MoodParticles
        # self.mood_particles = MoodParticles(target=self)


        if application.development_mode:
            from ursina.scripts.noclip_mode import NoclipMode
            player.add_script(NoclipMode(speed=32))


    def hp_getter(self):
        return getattr(self, '_hp', self.max_hp)

    def hp_setter(self, value):
        value = clamp(value, 0, self.max_hp)
        diff = self.hp - value
        print('hp diff:', diff)
        if value > self.hp: # heal
            HitNumber(position=self.position+Vec3(0,2,0), value=f'+{-diff}', color=color.lime, world_scale=15)
            Audio('healing_drop', pitch=random.uniform(.9,1.1), volume=.5)
        elif value < self.hp:
            self.graphics.blink()
            Audio('ow', pitch=random.uniform(.8,1))

        self._hp = value
        if value <= 0:
            self.die()
            return

        self.ui.hp_bar.value = value

    def max_hp_setter(self, value):
        print('set ')
        self._max_hp = value
        self.ui.hp_bar.max_value = value

    @every(1)
    def regen_hp(self):
        self.hp += self.hp_regen

    @every(1)
    def regen_out_of_battle(self):
        if not self.is_in_battle:
            if self.hp < self.max_hp:
                print('out of combat regen', self.hp, self.max_hp)
                self.hp += max(0, self.time_out_of_battle - 4)
            if self.mana < self.max_mana:
                self.mana += 1
            self.time_out_of_battle += 1
        else:
            self.time_out_of_battle = 0

    def mana_getter(self):
        return getattr(self, '_mana', self.max_mana)

    def mana_setter(self, value):
        value = clamp(value, 0, self.max_mana)
        self._mana = value
        self.ui.mana_bar.value = value

    @every(1)
    def regen_mana(self):
        self.mana += self.mana_regen
        # print('+1 mana')


    def xp_getter(self):
        return getattr(self, '_xp', 0)

    def xp_setter(self, value, play_effects=False):
        xp_gained = value - self.xp
        old_level, _ = xp_to_level(self.xp)
        new_level, leftover_xp = xp_to_level(value)
        self._xp = value
        # print('gained xp:', value)
        if play_effects:
            xp_gained_text = Text(parent=self.ui, position=self.ui.xp_bar.position+Vec2(.025,.025), origin=(-.5,-.5), text=f'+{xp_gained}', color=self.ui.xp_bar.bar_color)
            destroy(xp_gained_text, delay=.5)

            if new_level > old_level:
                print(f'GAIN LEVEL! {old_level} --> {new_level}')
                self.level_up()

        self.ui.xp_bar.max_value = xp_per_level[new_level-1]
        self.ui.xp_bar.value = leftover_xp
        self.ui.level_indicator.text = f'{new_level}'


    def level_up(self):
        # original_time_scale = application.time_scale
        # application.time_scale *= .5
        if not hasattr(self, 'level_up_particles_position_target'):
            self.level_up_particles_position_target = Entity(loose_parent=self)
            self.level_up_particles_position_target.add_script(SmoothFollow(target=self))

        self.perks_menu.update_points()
        level_up_text = HitNumber(position=self.position+Vec3.up*3, value=f'LEVEL UP!', color=color.turquoise, world_scale=30)
        play_particle_system('level_up_particles', parent=self.level_up_particles_position_target, position=Vec3.up, scale=2)
        Audio('level_up_old')
        # Audio('level_up')
        # @after(.5)
        # def _resume():
        #     application.time_scale = original_time_scale

        # if not hasattr(self, 'level_up_effect'):
        #     from level_up_effect import LevelUpEffect
        #     self.level_up_effect = LevelUpEffect()
        # self.level_up_effect.play()



    def die(self):
        print('DIE')
        if self.ignore:
            return
        self.ignore = True
        application.time_scale = .25
        camera.overlay.fade_in(delay=.5, duration=.25, curve=curve.linear, unscaled=True)
        @after(.5)
        def _show_death_screen():
            t = Text('PERSIHED', scale=3, color=color.white, alpha=0)
            t.animate('alpha', 1, duration=.2)
            t.animate('alpha', 0, duration=.2, delay=.5)
            destroy(t, delay=.7)

        @after(1)
        def _():
            camera.overlay.fade_out(duration=.25, unscaled=True)
            self.position = self.respawn_position
            self.hp = self.max_hp
            self.ignore = False
            application.time_scale = 1
            # respawn enemies
            [e.attack_sequence.kill() for e in Enemy.instances if hasattr(e, 'attack_sequence')]
            # [destroy(e.graphics_parent) for e in Enemy.instances]
            # [destroy(e) for e in Enemy.instances]
            # Enemy.instances = []

            # for i in range(4):
            #     @after(i*.3)
            #     def spawn():
            #         enemy = Enemy(target=self, position=(random.uniform(-5,5),0,random.uniform(-5,5)), )
    @every(1/50)
    def physics_update(self):
        super().physics_update()


    def update(self):
        super().update()
        self.ui.stats_menu.text = (
            'attack:\n' + '\n'.join([f'{key}: {value}' for key, value in self.damage.items()])
            + '\n\nresistance:\n' + '\n'.join([f'{key}: {value}' for key, value in self.resistance.items()])
            )

        for buff in self.buffs:
            buff.tick()

        if self.y < -10:
            self.die()

    def input(self, key):
        super().input(key)
        combined_key = input_handler.get_combined_key(key)
        if combined_key == 'alt+h':
            self.ui.enabled = not self.ui.enabled


    def add_buff(self, buff_instance):
        matching_buffs = [e for e in self.buffs if e.__class__ == buff_instance.__class__]
        if matching_buffs:    # already has buff, so reset duration_left and return
            print('dOUNF MATINCHGN BUÆFF')
            matching_buffs[0].duration_left = buff_instance.duration
            return
        self.buffs.append(buff_instance)
        buff_icon = self.ui.spell_bar.add_buff_icon(buff_instance)
        print('aaaaaaaaadded buff:', buff_instance, type(buff_instance), 'icon:', buff_icon)

    def remove_buff(self, buff_instance):
        self.buffs.remove(buff_instance)
        buff_instance.on_removed()
        # print('REMOVE BUFF:', buff_instance, self.buffs, buff_instance in self.buffs)
        destroy(buff_instance.buff_icon)
        # destroy(buff_instance.buff_icon)
        # destroy(buff_instance)
        # self.ui.spell_bar.layout_buffs()



class Attack:
    def on_script_added(self):
        self.hitbox = Entity(parent=self.entity, model='wireframe_cube', z=.5, origin=(0,-.5,-.5), y=.1, collider='box', scale=Vec3(3,1,2), color=color.clear, unlit=True, name='attack hitbox')
        self.entity.camera_controller.ignore_list.append(self.hitbox)
        self.on_cooldown = False
        self.swing_direction = 1

        self.swing_origin = Entity(parent=PLAYER, rotation_y=45)
        # self.staff = Entity(parent=self.swing_origin, model=effect_primitives['sword'], y=.2, z=.4, rotation_x=90, shader=matcap_shader, color=hsv(30,.1,.9), unlit=True, scale=.6, double_sided=True)

    def input(self, key):
        if not self.on_cooldown and PLAYER.can_attack and key == 'attack':
            PLAYER.stop_movement(self, .3)
            self.slash_index = (getattr(self, 'slash_index', -1) + 1) % 3

            self.entity.animator.state = f'slash_{self.slash_index}'
            forward_ray = raycast(PLAYER.position+Vec3.up, direction=PLAYER.forward)
            # print('max dash forward distance when attacking:', forward_ray.distance)
            dist = [1,1,.1][self.slash_index] * min(forward_ray.distance, 1)
            # dist = 0 #TODO: temp fix to prevent going inside static enemies

            # PLAYER.animate_position(PLAYER.position + PLAYER.forward * dist, duration=.25, curve=curve.out_expo)

            from hyposolus.sword_slash_circle import SwordSlashCircle
            slash_rotations = ((90,-15,90), (-90,-50,120), (90,80,0))

            for i, rotation in enumerate(slash_rotations):
                if not hasattr(self, f'slash_effect_{i}'):
                    slash_effect = Entity(parent=PLAYER.graphics, model=SwordSlashCircle(inner_radius=.25), double_sided=True, shader=transition_shader, scale=4, scale_x=-4, y=1, shader_input=dict(min_cutoff=1, mask_texture=load_texture('sword_slash')),
                    texture='matcap_mono',
                    )
                    setattr(self, f'slash_effect_{i}', slash_effect)
                    slash_effect.rotate((rotation[0],0,0))
                    slash_effect.rotate((0,rotation[1],0))
                    slash_effect.seq = Sequence(auto_play=False, auto_destroy=False)
                    for j in range(32+1):
                        slash_effect.seq.append(Func(slash_effect.set_shader_input, 'min_cutoff', j/32))
                        slash_effect.seq.append(Wait(1/32*.4))

            slash_effect = getattr(self, f'slash_effect_{self.slash_index}')
            slash_effect.seq.start()
            slash_effect.rotation_z = slash_rotations[self.slash_index][2]
            slash_effect.animate('rotation_z', slash_effect.rotation_z-135, duration=.5, curve=curve.out_expo)


            # self.hitbox.blink(hsv(270, 1, 1, .3), duration=.5)
            self.swing_origin.position = Vec3(0,.75,0)
            self.swing_origin.enabled = True
            self.swing_origin.rotation=(0,(45-15)*self.swing_direction,0)
            # print(self.swing_direction)
            # # effect = Entity(model='plane', parent=origin, color=color.violet, origin=(-.5,-.5,-.5), x=-.5, unlit=True, texture='horizontal_gradient', scale_z=.5, )
            # # from ursina.prefabs.trail_renderer import TrailRenderer
            # # tr = TrailRenderer(parent=self.swing_origin, position=Vec3.forward, ignore=True)
            # # tr.ignore = False
            # invoke(setattr, tr, 'ignore', False, delay=.5)
            # destroy(tr, delay=.75)


            # effect_parent = Entity(parent=self.swing_origin)
            # # effect = Entity(model='plane', parent=effect_parent, color=color.violet, z=1.5, unlit=True, texture='horizontal_gradient', scale_z=1.5, scale_x=3*self.swing_direction, always_on_top=True, double_sided=True)
            # effect = Entity(model=effect_primitives['sword_swoosh'], parent=effect_parent, z=1.5, scale_z=1.25, scale_x=self.swing_direction, unlit=True, shader=matcap_shader, texture='shiny_rainbow_2', color=color.azure, always_on_top=0, double_sided=1)
            # # effect = Entity(model=effect_primitives['sword_swoosh'], parent=effect_parent, color=color.violet, z=1.5, scale_z=1.25, scale_x=self.swing_direction, unlit=True, texture='horizontal_gradient', always_on_top=0, double_sided=1)
            # # sub_effect = Entity(model=effect_primitives['sword_swoosh_2'], parent=effect, x=-1, color=color.turquoise, unlit=True, texture='shiny', always_on_top=0, double_sided=1, alpha=.5)
            # sub_effect = Entity(model=effect_primitives['sword_swoosh_2'], parent=effect, x=-1, shader=matcap_shader, unlit=True, texture='shiny_rainbow_2', color=color.cyan, always_on_top=0, double_sided=1, alpha=.5)
            # sub_effect.scale_x = .1
            # sub_effect.animate('scale_x', 1, duration=.25, curve=curve.out_expo)
            # # effect.animate('scale_x', 0, duration=.2)
            # effect_parent.world_parent = self.swing_origin
            # self.swing_origin.animate('rotation_y', self.swing_origin.rotation_y-(90*self.swing_direction), duration=.15, curve=curve.out_quart)
            # effect_parent.world_parent = scene
            # effect_parent.animate('rotation_y', effect_parent.rotation_y-(50*self.swing_direction), duration=.25, curve=curve.out_expo)
            # effect.fade_out(duration=.5, curve=curve.linear)
            # destroy(effect_parent, delay=.5)
            # # invoke(setattr, self.swing_origin, 'parent', PLAYER, delay=.5)
            # invoke(self.swing_origin.disable, delay=.4)





            # ursfx([(0.0, 0.0), (0.1, 0.9), (0.15, 0.75), (0.5, 0.28), (1.0, 0.0)], volume=0.75, wave='noise', speed=3.2)
            # ursfx([(0.0, 0.0), (0.06, 0.24), (0.18, 0.8), (0.34, 0.1), (1.0, 0.0)], volume=0.5, wave='noise', pitch=-2, pitch_change=-10*self.swing_direction, speed=1.7) # attack sound

            # print('num hittable things:', len(Enemy.instances))
            hit_infos = [self.hitbox.intersects(e) for e in Enemy.instances]
            self.on_cooldown = True

            self.slash_sfx_index = (getattr(self, 'slash_sfx_index', 0) + 1) % 2

            slash_sound = Audio(f'slash_1', volume=random.uniform(.2,.3), pitch=random.uniform(.9,1.1)+(self.slash_sfx_index*.025))
            hit_something_soft = Audio(f'hit_impact_soft', volume=random.uniform(.2,.3), pitch=random.uniform(.25,.3)+(self.slash_sfx_index*.01))

            if any(hit_infos):
                print(f'hit_impact_{self.slash_sfx_index}')
                # hit_something_hard_sound = Audio(f'hit_something_hard', volume=random.uniform(.5,.6), pitch=random.uniform(.5,.6))

                hit_something_hard_sound = Audio(f'hit_impact_soft', volume=random.uniform(.4,.5), pitch=random.uniform(.5,.6))
            # print('slash sfx:', self.slash_sfx_index)

            # ursfx([(0.0, 0.0), (0.17, 0.43), (0.26, 0.5), (0.61, 0.32), (1.0, 0.0)], volume=0.75, wave='noise', pitch=-9, pitch_change=10, speed=2.3)
            # ursfx([(0.0, 0.0), (0.06, 0.24), (0.18, 0.8), (0.34, 0.1), (1.0, 0.0)], volume=0.5, wave='noise', pitch=-2+self.slash_index, speed=1.7) # attack sound
            # self.swing_direction *= -1

            @after(.4)
            def reset_cooldown():
                self.on_cooldown = False


            for b in PLAYER.buffs:
                b.before_attack()

            damage_dealt = dict()
            entities_hit = [info.entity for info in hit_infos if info.hit]
            for e in entities_hit:
                if e not in Enemy.instances:
                    continue    # probably hit a child of an enemy
                # deal damage
                '''
                Deal damage equal to the strongest element.
                If there's a tie, choose random element out of those.
                Finally, add between 0 - LUCK damage.
                '''
                # print('---', PLAYER.damage)
                max_value = max(PLAYER.damage.values())
                if max_value < 0:
                    return
                # print('possible elements:', [key for key, value in PLAYER.damage.items() if value == max_value])
                primary_element = random.choice([key for key, value in PLAYER.damage.items() if value == max_value])
                max_value += random.randint(0, PLAYER.luck)
                # print('eeeeeeeeeeeeeeee', primary_element)
                primary_only = Elements()
                setattr(primary_only, primary_element, max_value)
                melee_damage_dealt = deal_damage(PLAYER, e, primary_only, spell=self)
                # damage_dealt = damage_dealt | deal_damage(PLAYER, e, {element:max_value, }, spell=self)
                # setattr(damage_dealt, element, max_value)
                for key, value in damage_dealt.items():
                    value += getattr(melee_damage_dealt, key)
                # print('damage_dealt:', damage_dealt, 'melee_damage_dealt:', melee_damage_dealt)

                if held_keys['control']:
                    e.hp -= 100
                if not e:
                    continue

                # e.blink(color.red)
                impact_particles = play_particle_system('hit_impact', position=e.world_position+Vec3.up, billboard=True, scale=.5)
                # knockback
                if not e.static:
                    vector = (e.world_position - self.entity.world_position).normalized() * Vec3(1,0,1)
                    target_position = e.world_position + (vector * 2)
                    distance = 1
                    forward_ray = raycast(e.world_position, vector, distance=distance)
                    # print('----------------', e.position, forward_ray.hit)
                    if forward_ray.hit:
                        distance = forward_ray.distance
                    down_ray = raycast(e.world_position+(vector*distance)+Vec3(0,.5,0), Vec3.down, distance=2.5, debug=True)
                    # print('----------------down ray:', e.position, down_ray.hit)
                    if down_ray.hit:
                        e.world_position = down_ray.world_point
                    # e.add_force(vector)

                    # target_position.y = self.entity.y
                    # if hasattr(e,'move_closer_sequence'):
                    #     for anim in e.move_closer_sequences:
                    #         anim.kill()
                    # e.position = target_position

            for b in PLAYER.buffs:
                b.after_attack(entities_hit, damage_dealt=damage_dealt)



from hyposolus.loot import Loot
class LootCollector(Entity):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.range = 1.5

    @every(.2)
    def pickup_loot(self):
        # print('num loot:', len(Loot.instances))
        loot_to_pick_up = [[e, distance_xz(self.world_position, e.position)] for e in Loot.instances if e.ready]
        # print('----loot_to_pick_up', loot_to_pick_up)
        loot_to_pick_up = [e for e in loot_to_pick_up if e[1] <= self.range]
        # loot_to_pick_up = [e for e in Loot.instances if e.ready and distance_xz(self.world_position, e.position) < self.range]
        for e, dist in loot_to_pick_up:
            # WALLET[e.name] += 1
            if dist < .5:
                e.pickup()
                continue

            e.ready = False
            e.animate_position(PLAYER.position, duration=dist*.05)
            invoke(e.pickup, delay=dist*.05)
        # [invoke(e[0].pickup, delay=e[1]) for e in loot_to_pick_up]
        # [e.pickup() for e in loot_to_pick_up]


# from hyposolus.deal_damage import time_since_prev_damage_dealt
class BattleMusicHandler(Entity):
    def __init__(self, **kwargs):
        super().__init__(ignore_paused=True, **kwargs)
        PLAYER.is_in_battle = False

    def update(self):
        PLAYER.is_in_battle = False
        for e in Enemy.instances:
            if e.static:
                continue
            if distance(e, PLAYER) < 20:
                PLAYER.is_in_battle = True
                break

        if PLAYER.is_in_battle and music_system.current_music_track != 'amante':
            music_system.play('amante')
            print('enter battle')
        elif not PLAYER.is_in_battle and music_system.current_music_track == 'amante':
            print('change back to:', music_system.prev_music_track)
            music_system.play(music_system.prev_music_track)

        # time_since_prev_damage = time_since_prev_damage_dealt()
        # # print(time_since_prev_damage)
        # if time_since_prev_damage < .1:
        #     music_system.play('amante')

        # elif time_since_prev_damage > 8 and music_system.current_music_track == 'amante':
        #     print('change back to:', music_system.prev_music_track)
        #     # if music_system.prev_music_track:r
        #     music_system.play(music_system.prev_music_track)







if __name__ == '__main__':


    app = Ursina(borderless=False)
    from hyposolus.pause_menu import PauseMenu
    PauseMenu()
    # window.position = (0,0)
    # window.size = (1920, 1080)
    # window.color = color.black


    player = Player()
    # player.max_jumps = 2
    savesystem.load('save_1.py')
    # player.graphics.shader = matcap_shader
    # player.graphics.texture = 'metal_matcap_2'
    # player.graphics.color = color.light_gray




    from enemies import PinkSlime
    def spawn_enemies():
        for i in range(4):
            @after(random.random())
            def spawn():
                enemy = PinkSlime(target=player, position=(random.uniform(5,10),0,random.uniform(5,10)), )

    sun = DirectionalLight()
    sun.look_at(Vec3(1,-1,3))
    ground = PhysicsEntity(model='plane', scale=64, texture='grass', texture_scale=Vec2(4), color=color.white, collider='box', shader=lit_with_shadows_shader, name='ground')
    sun.update_bounds(ground)
    # Sky(texture='sky_shadowbringers', unlit=True)

    # cube = Entity(model='cube', color=color.gray, scale=6, origin_y=-.5, position=(4,0,4), collider='box', name='cube')

    # print('------', effect_primitives)
    def input(key):
        # print('-------', key, mouse.hovered_entity)
        if key == 'r':
            from ursina import Mesh
            shield = Entity(model=Mesh(effect_primitives['icosphere_1'].vertices, mode='line', thickness=2), parent=player, y=.5, color=color.azure, scale=1.5, unlit=True)
            shield.animate('rotation_y', 360, loop=True, curve=curve.linear, duration=10)
            # shield.animate_scale(1.6, loop=True, curve=curve.in_out_eexpo_boomerang, duration=.5)

            def shield_update():    # rainbow
                shield.color = hsv((time.time()*250)%360, .8, .8)

            shield.update = shield_update

        # if key == 't':
        #     app.ring_anim = Animation('ring_spinning.gif', parent=camera.ui, scale=.25)

        if key == 'c':
            spawn_enemies()

        if key == 'h':
            # print('-------------------------------')
            for key, value in input_handler.rebinds.items():
                print(key, value)
            # print('-------------------------------')

        if key == '+':
            PLAYER.xp += 100

        if key == 'u':
            player.wallet.unlocked_currencies = [e.name for e in player.wallet.currencies]


    # from ursina.shaders import fxaa_shader
    # camera.shader = fxaa_shader

    camera.fov = 120
    window.vsync = 30
    # 94
    # -perks menu -> 120
    mouse.traverse_target=None
    # level_geometry = Entity(model=load_model('test_level.ursinamesh', use_deepcopy=True),
    #     # collider='mesh',
    #     texture='grass.png', y=-8.01, x=1, scale=8, flipped_faces=1, shader=hyposolus_shader, texture_scale=Vec2(.05), shader_input={
    #     'side_texture': load_texture('dirt_wall_round'),
    #     'side_texture_scale': Vec2(.1),
    #     'heightmap': load_texture('grass_blend_map'),
    #     'top_color': hsv(0,0,.95),
    # })
    # level_geometry.collider = MeshCollider(entity=level_geometry, mesh=level_geometry.model, bvh=True)
    # level_geometry.collider = 'mesh'
    # level_geometry.collider.visible = True
    # level_geometry.model.generate_normals(True)
    # Sky(texture='sky_shadowbringers')
    # sky = Entity(model='sky_cyberpunk_displaced', texture='sky_cyberpunk', scale=900, unlit=True, shader=unlit_shader)
    # def update():
    #     level_geometry.set_shader_input('camera_world_position', camera.world_position)



    # player.enabled = False

    # window.fullscreen=True

    # music = Audio('dungeon.mp3', loop=True)
    # music_system.play('dungeon.mp3')
    # music_system.play_ambiance('139337__felixblume__wind-is-blowing-in-the-grass-of-a-patagonian-plain-wind-is-blowing-in-the-trees-in-background-tierra-del-fuego-argentina')
    music_system.play('we_all_left_windy')
    # music_system.play('amante')
    # from ursina.shaders import fxaa_shader
    # camera.shader = fxaa_shader

        # from ursina.shaders import normals_shader
        # star.shader = normals_shader
    # for speed in (16,8,4):
    #     Entity(model='icosphere', scale=.1, color=color.black, position=player.position, loose_parent=player, ).add_script(SmoothFollow(target=player, offset=Vec3(0,1,0), speed=speed))

    # m = effect_primitives['star']
    # m.generate_normals(smooth=False)
    # m.save('star.ursinamesh')
    from ursina.physics import physics_handler
    physics_handler.show_debug = True
    app.run()
