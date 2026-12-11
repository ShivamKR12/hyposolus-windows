from hyposolus.common import *
from hyposolus import screen_transition
from hyposolus_button import JuicyButton
from hyposolus import spells
from hyposolus.spell_icon import SpellIcon

@generate_properties_for_class()
class LevelUpEffect(Entity):
    def __init__(self, **kwargs):
        super().__init__(ignore_paused=True, enabled=False, **kwargs)
        self.fade_plane = Entity(model='plane', parent=self, scale=1000, texture='stars', z=.1, texture_scale=Vec2(25), color=color.gray, alpha=0, always_on_top=0)
        self.sfx = Audio('level_up.mp3', autoplay=False)
        self.original_music = ''
        self.text_entity = Text(parent=self, text='', scale=121, always_on_top=0, rotation=(90,0,0), y=1, origin=(0,0))

        self.upgrade_menu = Entity(parent=camera.ui, loose_parent=self, enabled=False)
        self.upgrade_menu.bg = Entity(parent=self.upgrade_menu, model='quad', scale=2, texture='stars', color=color.gray, z=1, enabled=False)
        self.upgrade_buttons = [SpellIcon(spell=None, parent=self.upgrade_menu, scale=.15, rotation_z=0, text=f'spell {i}', enabled=False, highlight_scale=1.25, highlight_color=color.white, color=hsv(240+(i*30),.8,.9)) for i in range(3)]
        grid_layout(self.upgrade_buttons, spacing=(.1,0), origin=(0,0))


        self.text_sequence = Sequence(
            self.upgrade_menu.bg.disable,
            setattr(self.fade_plane, 'alpha', 0),
            self.fade_plane.enable,
            setattr(PLAYER, 'always_on_top', True),
            # setattr(self.text_entity, 'always_on_top', True),
            self.sfx.play,
            Func(self.fade_plane.animate, 'alpha', 1, duration=1, curve=curve.linear),
            Func(setattr, self.text_entity, 'text', ''),
            Wait(.75),
            Wait(.75),
            Func(setattr, self.text_entity, 'text', 'LEV'),
            camera.shake,
            Func(ursfx, [(0.0, 1.0), (0.1, 0.5), (0.25, 0.5), (0.43, 0.5), (1.0, 0.0)], volume=0.75, wave='noise', pitch=-22, speed=3.0, ignore_paused=True),
            Wait(.75),
            Func(setattr, self.text_entity, 'text', 'LEVEL'),
            camera.shake,
            Func(ursfx, [(0.0, 1.0), (0.1, 0.5), (0.25, 0.5), (0.43, 0.5), (1.0, 0.0)], volume=0.75, wave='noise', pitch=0, speed=3.0, ignore_paused=True),
            Wait(.75),
            Func(setattr, self.text_entity, 'text', 'LEVEL\n<lime>UP!'),
            camera.shake,
            Func(ursfx, [(0.0, 1.0), (0.1, 0.5), (0.25, 0.5), (0.43, 0.5), (1.0, 0.0)], volume=0.75, wave='noise', pitch=0, speed=3.0, ignore_paused=True),
            # Func(ursfx, [(0.0, 0.0), (0.14, 0.5), (0.25, 0.5), (0.51, 0.01), (1.0, 0.0)], volume=1.0, wave='triangle', pitch=8, pitch_change=11, speed=1.7, ignore_paused=True),
            setattr(PLAYER, 'always_on_top', False),
            Wait(.25),
            # Func(self.upgrade_menu.bg.fade_in, duration=1, ignore_paused=True),
            self.sfx.play,
            Func(screen_transition.start),
            Wait(.5),
            Wait(.75/2),
            # self.goto_spell_selection,
            # self.goto_perk_selection,
            # Wait(.5),
            ignore_paused=True,
            )

        for c in self.children:
            c.ignore_paused = self.ignore_paused


    def play(self):
        [b.disable() for b in self.upgrade_buttons]

        self.enabled = True
        application.paused = True
        self.update_transform(PLAYER)
        PLAYER.ui.enabled = False
        # self.text_entity.appear()
        self.text_sequence.start()
        self.original_music = music_system.current_music_track
        music_system.play('level_up_theme', fade_out_duration=.5)


        if PLAYER.camera_controller.rotation_x < 45:
            PLAYER.camera_controller.animate('rotation_x', 45, duration=1, curve=curve.out_expo, ignore_paused=True)
            PLAYER.camera_controller.animate('rotation_y', PLAYER.camera_controller.rotation_y+20, duration=2, delay=1.25, ignore_paused=True, curve=curve.out_expo)

        if camera.z > -20:
            camera.animate('z', -20, duration=1, curve=curve.out_expo, ignore_paused=True)


    def goto_perk_selection(self):
        self.fade_plane.enabled = False
        self.text_entity.text = ''
        PLAYER.perks_menu.enabled = True



    def goto_spell_selection(self):
        self.fade_plane.enabled = False
        self.upgrade_menu.bg.enabled = True
        self.text_entity.text = ''
        button_appear_sequence = Sequence(ignore_paused=True, autoplay=False)

        possible_spells:[str] = [name for name, spell in spells.all_spells.items() if name not in SpellMenu.instance.unlocked_spells]
        num_spells_to_sample = min(3, len(possible_spells))
        if num_spells_to_sample == 0:
            print_warning('leveled up, but there\'s no more spells to unlock') #TODO: handle case when there's no more spells to unlock
            self.close()
            return

        sampled_spells = random.sample(possible_spells, num_spells_to_sample)

        for i, b in enumerate(self.upgrade_buttons):
            if i < num_spells_to_sample:
                spell_name = sampled_spells[i]
                b.spell = spells.all_spells[spell_name]
                b.text = spell_name
                b.disabled = False
                def unlock_spell(spell_name=spell_name):
                    if spell_name in SAVE_DATA['unlocked_spells']:
                        print_warning('spell already unlocked:', spell_name)
                        return

                    SAVE_DATA['unlocked_spells'].append(spell_name)
                    self.close()
                b.on_click = unlock_spell
            else:
                continue
                # b.spell = None
                # b.text = 'None'
                # b.disabled = True

            button_appear_sequence.extend([
                Wait(.2),
                b.enable,
                Func(ursfx, [(0.0, 1.0), (0.1, 0.5), (0.25, 0.5), (0.43, 0.5), (1.0, 0.0)], volume=0.75, wave='sine', pitch=0, speed=3.0, ignore_paused=True),
                ])
        button_appear_sequence.extend([Func(setattr, mouse, 'locked', False)])
        button_appear_sequence.start()


    def update_transform(self, relative_to):
        self.position = relative_to.position + (Vec3.up * .1)
        self.rotation = (0, camera.world_rotation.y+45, 0)
        # print('----------- set scale:',  distance(camera.world_position, self.position) * 5)
        self.text_entity.scale = distance(camera.world_position, self.position) * 12


    def close(self):
        screen_transition.start()
        # screen_transition.instance.set_shader_input('min_cutoff', 0)
        # screen_transition.instance.animate_shader_input('min_cutoff', 1, duration=1, curve=curve.linear, ignore_paused=True)
        invoke(self._close, delay=1, ignore_paused=True)

    def _close(self):
        application.paused = False
        mouse.locked = True
        music_system.play(self.original_music, 1)
        PLAYER.ui.enabled = True
        self.enabled = False
        self.upgrade_menu.enabled = False


    def input(self, key):
        # enable cutscene skipping
        if key == 'escape' and self.text_sequence.started and not self.text_sequence.finished:
            self.text_sequence.finish()
            # self.goto_spell_selection()


if __name__ == '__main__':
    app = Ursina()

    ground = Entity(
        model='plane',
        scale=20, collider='box', texture='grass')
    from hyposolus.player import Player
    player = Player()
    # Sky(scale=100)

    level_up_effect = LevelUpEffect()
    music_system.play('dunes')

    def input(key):
        if key == 'space':
            level_up_effect.play()


    # def update():
    #     level_up_effect.update_transform(PLAYER)

    from hyposolus.pause_menu import PauseMenu
    PauseMenu()

    app.run()

