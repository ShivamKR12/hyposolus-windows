from hyposolus import *
import builtins
from hyposolus.spells import Spell, Buff
from hyposolus.spell_icon import SpellIcon


element_colors = {'crystal':color.cyan, 'sand':color.orange, 'sky':color.azure, 'sun':color.gold, 'dark':color.violet, '???':color.magenta}
ICON_SIZE = .075
BUFF_ICON_SIZE = .05
BUFF_ICON_SIZE_OPEN_MULT = 1.5
BUFF_ICON_SPACING = .01


@generate_properties_for_class()
class SpellBar(Entity):
    def __init__(self, fake=False, **kwargs):
        kwargs = dict(parent=camera.ui, z=-1) | kwargs
        super().__init__(**kwargs)
        self.icons = []
        self.spell_shortcuts = '1234567'
        # self.spell_shortcuts = {'y':'gamepad y', '^':'gamepad dpad up', 'l':'gamepad dpad left', 'v':'gamepad dpad down', 'r':'gamepad dpad right', 'b':'gamepad b', 'a':'gamepad a'}
        # self.spell_shortcuts = {'1':'gamepad y', '2':'gamepad dpad up', '3':'gamepad dpad left', '4':'gamepad dpad down', '5':'gamepad dpad right', '6':'gamepad b', '7':'gamepad a'}
        for i in range(7):
            spell_icon = SpellIcon(spell=Spell, parent=self, color=hsv(i*40,.7,.8), z=-1)
            self.icons.append(spell_icon)
            # shortcut_hint = Button(parent=spell_icon, model='circle', position=(0,-.7,-2), color=hsv(0,0,.1,.9),scale=.2,text=tuple(self.spell_shortcuts.keys())[i], text_size=.5)

        self.circle_positions = [rotate_around_point_2d(Vec2(0,.2), Vec2(0,0), 360/len(self.icons)*-i) for i in range(len(self.icons))]
        start = -(ICON_SIZE*len(self.icons)/2) + (ICON_SIZE / 2)
        self.flat_positions = [Vec2(start+(i*ICON_SIZE), -.5+ICON_SIZE/2) for i in range(len(self.icons))]
        for icon, flat_pos in zip(self.icons, self.flat_positions):
            icon.position = flat_pos

        self.fake = fake
        if not fake:
            builtins.SPELL_BAR = self

        self.bg = Button(name='spell_bar_bg', parent=self, color=color._200, texture='stars', texture_scale=(1,1/7), collider='box', y=self.flat_positions[0].y, scale=Vec2(ICON_SIZE*7*1.0125, ICON_SIZE*1.1), z=.1, disabled=not fake, highlight_color=color.azure, highlight_scale=1.2)

        radial_gradient_texture = load_texture('radial_gradient')
        self.radial_gradient = Entity(name='spell_bar.radial_gradient', parent=self, model='quad', z=.1, texture='stars', scale=1.5, color=color.white, alpha=0, shader=portal_shader, shader_input={'mask_texture':radial_gradient_texture})
        self.is_open = False
        self.spells = [None for i in range(7)]
        # self.spells = [all_spells.get(name, None) for name in SAVE_DATA['equipped_spells']]

        self.arrow = Entity(parent=self, enabled=False)
        self.arrow.center = Entity(parent=self.arrow, model='circle', color=color.azure, scale=.025)
        self.arrow.line = Entity(parent=self.arrow, model='quad', color=color.azure, scale=.01, origin=(0,-.5))
        # self.arrow.head =

        self.buff_icon_parent = Entity(parent=self)
        self.buff_icons = []
        self.reset_icons(duration=0)


    def spells_setter(self, value):
        self._spells = value
        # print('set spells', self)
        for i, (icon, spell) in enumerate(zip(self.icons, value)):
            icon.spell = spell


    def save(self):
        SAVE_DATA['equipped_spells'] = [spell.__name__ if spell else None for spell in self.spells]
        savesystem.save()


    def reset_icons(self, duration=.3):
        for i, e in enumerate(self.icons):
            e.animate_position(self.flat_positions[i], duration=duration, unscaled=True)
            e.animate_scale(.07, duration=duration, curve=curve.in_out_circ, unscaled=True)

        for i, (buff_icon, pos_scale) in enumerate(zip(self.buff_icons, self.get_buff_icon_positions_and_scale(False))):
            target_position, target_scale = pos_scale
            buff_icon.description.enabled = False
            # buff_icon.animate_position(Vec2(-.25+(i*(BUFF_ICON_SIZE+BUFF_ICON_SPACING)), -.35), duration=duration*.25, unscaled=True)
            # buff_icon.animate_scale(BUFF_ICON_SIZE, duration=duration, curve=curve.in_out_circ, unscaled=True)
            buff_icon.animate_position(target_position, duration=duration*.25, unscaled=True)
            buff_icon.animate_scale(target_scale, duration=duration, curve=curve.in_out_circ, unscaled=True)


    def input(self, key):
        combined_key = input_handler.get_combined_key(key)

        if combined_key == 'open spell menu':
            self.open()

        if combined_key in ('attack', 'close spell menu'):
            if mouse.hovered_entity in self.icons and not mouse.hovered_entity.edit_mode:
                cast_spell = self.try_casting_spell(mouse.hovered_entity)
                if cast_spell:
                    self.close()
                return True # eat input
            elif self.is_open:
                self.close()
                return True

        if self.is_open and combined_key in self.spell_shortcuts:
            index = tuple(self.spell_shortcuts).index(combined_key)
            self.try_casting_spell(self.icons[index])

        if combined_key == 'close spell menu':
            self.close()



    def try_casting_spell(self, spell_icon):
        target_spell = spell_icon.spell
        print('try casting spell:', target_spell)
        if target_spell is None:
            return

        if target_spell.mana_cost <= PLAYER.mana and spell_icon.cooldown_remaining <= 0:
            PLAYER.mana -= target_spell.mana_cost
            # play_particle_system('hit_impact', parent=spell_icon, scale=.5, z=-1, unscaled=True)
            if issubclass(target_spell, Spell):
                target_spell.cast(PLAYER)
                print('cast spell')
            elif issubclass(target_spell, Buff):
                print('-----------------cast buff', PLAYER.buffs)
                target_spell = target_spell(target=PLAYER)
            else:
                print('spell type not implemented', type(target_spell), target_spell, issubclass(target_spell, Spell), issubclass(target_spell, Buff))
                return

            # spell_icon.enabled = False
            spell_icon.cooldown_remaining = target_spell.cooldown
            # invoke(spell_icon.enable, delay=target_spell.cooldown)
            return True
        else:
            print_on_screen('not enough mana')

    def open(self):
        # mouse._start_pos = mouse.position
        mouse.locked = False
        mouse.position = Vec3.zero
        mouse.visible = True
        self.is_open = True
        for icon in self.icons:
            icon.edit_mode = False
        # self.circle_positions = [rotate_around_point_2d(mouse.position+Vec2(0,.2), mouse.position, 360/len(self.icons)*-i) for i in range(len(self.icons))]
        # self.bg.animate('alpha', 0, duration=.25, unscaled=True, curve=curve.linear)
        self.radial_gradient.animate('alpha', .9, duration=.3, unscaled=True, curve=curve.out_expo)
        # PLAYER.ignore = True
        self._original_can_attack = PLAYER.can_attack
        PLAYER.can_attack = False
        # PLAYER.ec.ignore = True
        application.time_scale = .1
        for i, e in enumerate(self.icons):
            e.animate_position(self.circle_positions[i], duration=.3, curve=curve.in_out_circ, unscaled=True)
            e.animate_scale(.1, duration=.3, curve=curve.in_out_circ, unscaled=True)

        for i, (buff_icon, pos_scale) in enumerate(zip(self.buff_icons, self.get_buff_icon_positions_and_scale(True))):
            target_pos, target_scale = pos_scale
            # buff_icon.animate_position(Vec2((-.5) + (BUFF_ICON_SIZE), -i*(BUFF_ICON_SIZE+(.05))), duration=.3, curve=curve.in_out_circ, unscaled=True)
            # buff_icon.animate_scale(BUFF_ICON_SIZE*BUFF_ICON_SIZE_OPEN_MULT, duration=.3, curve=curve.in_out_circ, unscaled=True)
            buff_icon.animate_position(target_pos, duration=.3, curve=curve.in_out_circ, unscaled=True)
            buff_icon.animate_scale(target_scale, duration=.3, curve=curve.in_out_circ, unscaled=True)
            buff_icon.description.enabled = True


    def close(self):
        for b in self.icons:
            b.on_mouse_exit()   # ensure highlight effects get reset

        mouse.position = Vec3.zero
        mouse.locked = True
        mouse.visible = False
        PLAYER.can_attack = getattr(self, '_original_can_attack', True)
        # self.bg.animate('alpha', 1, duration=.25, unscaled=True, curve=curve.linear)
        self.radial_gradient.animate('alpha', 0, duration=.2, unscaled=True, curve=curve.linear)
        application.time_scale = 1
        self.is_open = False
        self.reset_icons()


    def add_buff_icon(self, buff_instance):
        description = '???'
        if buff_instance.__class__.__doc__:
            description = buff_instance.__class__.__doc__

        buff_icon = Button(parent=self.buff_icon_parent, buff_instance=buff_instance, scale=BUFF_ICON_SIZE, texture='mural', tileset_size=Vec2(8,8), tile_coordinate=(buff_instance.__class__.coordinate), color=color.white,
            # text=buff_instance.__class__.__name__, text_size=.5,
        )
        buff_icon.shadow = Entity(parent=buff_icon, model=Quad(), position=(.1,-.1), color=color.black, alpha=.9)
        buff_icon.description = Text(text=description, parent=buff_icon, position=Vec2(0,0), scale=10, origin=(-.5,0), wordwrap=35, enabled=False)
        buff_icon.description.create_background(color=color.black)
        buff_icon.description.x = -(buff_icon.description.width*10) - 1
        buff_icon.title = Text(text=camel_to_snake(buff_instance.__class__.__name__).replace('_',' ').title(), world_parent=buff_icon.description.background_entity, position=Vec2(-buff_icon.description.width*.5,buff_icon.description.height*.5), color=color.orange, scale=1.5, z=-1, origin=(-.5,-.5), wordwrap=35, enabled=1)

        buff_instance.buff_icon = buff_icon

        buff_icon.duration_left_indicator = Entity(parent=buff_icon, model=Quad(radius=.2), scale=(1,.1,), color=color.black, alpha=.75, origin=(-.5,.5), position=(-.5,.5,-.1))

        self.buff_icons.append(buff_icon)
        self.layout_buffs()
        return buff_icon


    def layout_buffs(self):
        for e, pos_scale in zip(self.buff_icons, self.get_buff_icon_positions_and_scale(self.is_open)):
            for anim in e.animations:
                anim.kill()
            e.position, e.scale = pos_scale


    def get_buff_icon_positions_and_scale(self, open):
        positions_and_scales = []
        if not open:
            for i, e in enumerate(self.buff_icons):
                positions_and_scales.append((
                    Vec2(-.25+(i*(BUFF_ICON_SIZE+BUFF_ICON_SPACING)), -.35),
                    BUFF_ICON_SIZE))
        else:
            for i, e in enumerate(self.buff_icons):
                positions_and_scales.append((
                    Vec2(-.5, -i*(BUFF_ICON_SIZE+(.05))+.25),
                    BUFF_ICON_SIZE * BUFF_ICON_SIZE_OPEN_MULT))

        return positions_and_scales


    def update(self):
        self.arrow.enabled = self.is_open
        if self.is_open:
            if held_keys['gamepad right stick x'] > .05 or held_keys['gamepad right stick y'] > .05:
                mouse.x = held_keys['gamepad right stick x'] * .2
                mouse.y = held_keys['gamepad right stick y'] * .2

            # clamp mouse position to circle
            clamped_pos = Vec2(mouse.x, mouse.y).normalized() * .2
            # print(mouse.x, clamped_pos.x)
            # mouse.x = clamp(mouse.x, -clamped_pos.x, clamped_pos.x)
            # mouse.y = clamp(mouse.y, -clamped_pos.y, clamped_pos.y)

            self.arrow.look_in_direction(mouse.position.normalized(), Vec3.up)
            self.arrow.line.scale_y = distance_2d(Vec2.zero, mouse.position)


        # update buff durations
        for buff_icon in [_ for _ in self.buff_icons]:
            if not hasattr(buff_icon.buff_instance, 'duration'):
                print(buff_icon.buff_instance)
                continue
            t = buff_icon.buff_instance.duration_left / buff_icon.buff_instance.duration
            if t > 0:
                buff_icon.duration_left_indicator.scale_y = lerp(1, 0, clamp(t,.001,1))
            else:
                self.buff_icons.remove(buff_icon)
                self.layout_buffs()
            # print(t)


        # self.layout_buffs()

if __name__ == '__main__':
    # savesystem.load(Path('save_0.py'))
    app = Ursina(borderless=False, position=(0,0))
    # window.color = color._16
    # input_handler.using_gamepad = True
    class DummyPlayer(Entity):
        def __init__(self, **kwargs):
            super().__init__(**dict(can_attack=True, mana=30, buffs=[], speed_multiplier=1))
        def add_buff(self, buff):
            print('add buff', buff)
            self.buffs.append(buff)

        def remove_buff(self, buff):
            print('remove buff', buff)
            self.buffs.remove(buff)
            buff.on_removed()
            destroy(buff.buff_icon)

        def update(self):
            for b in self.buffs:
                b.tick()

    import builtins
    builtins.PLAYER = DummyPlayer()
    spell_bar = SpellBar()


    class TestSpell(Spell):
        '''Deal 50 damage in a 2m radius'''
        element = 'crystal'
        cast_time = 0
        cooldown = 1
        mana_cost = 0
        health_cost = 0

        def cast(caster):
            print_on_screen(f'cast: {__class__.__name__}', origin=(0,0))
            particle = Entity(model='sphere', scale=.1, color=color.azure)
            particle.animate_scale(3, duration=.5)
            particle.fade_out(duration=.5)
            destroy(particle, delay=.5)


    from hyposolus import spells
    spell_bar.spells = [TestSpell, spells.Kusanagi, spells.DullBlade, spells.Reflect, spells.Absorb, TestSpell, spells.Dash]


        # print('dummy add buff to', target)
    # PLAYER.add_buff = _add_buff

    from hyposolus.player_ui import PlayerUI
    from hyposolus.spells import Kusanagi, LightningStrike, Reflect
    spell_bar.add_buff_icon(Kusanagi(target=PLAYER))
    spell_bar.add_buff_icon(LightningStrike(target=PLAYER))
    spell_bar.add_buff_icon(Reflect(target=PLAYER))

    ec = EditorCamera(rotation=(25,0,0), move_speed=0, pan_speed=(0,0), rotate_key='rotate_key')
    held_keys['rotate_key'] = True
    def update():
        ec.ignore = not mouse.locked
    # Entity(model='plane', scale=10)
    scene.fog_color = color.blue
    Entity(model='plane', scale=10, color=color.gray)

    def input(key):
        if key == 'space':
            scene.fog_color = color.random_color()


    app.run()
