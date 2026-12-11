from hyposolus.common import *
from hyposolus.spell_bar import SpellIcon, SpellBar, ICON_SIZE
from hyposolus.spells import all_spells

@generate_properties_for_class()
class LoadoutMenu(Entity):
    instance = None

    def __init__(self, **kwargs):
        super().__init__(parent=camera.ui, ignore_paused=True, scale=1.2, z=-1, enabled=False)
        __class__.instance = self
        self.slots = []
        self.bg = Entity(name='loadout_menu.bg', parent=self, model='quad', collider='box', scale=10, color=hsv(0,0,.05,.95), z=.1, on_click=self.disable)
        self.title = Text(parent=self, text='Load/Save', z=-2, origin=(0,-.5), y=.25, scale=2)
        self.mode = 'load'

        for i in range(5):
            # self.loadout_slots.append(Button(parent=self.loadout_menu, scale=(.5,.15)))
            fake_spell_bar = SpellBar(parent=self, fake=True, x=0, y=.65-(i*.085))
            self.slots.append(fake_spell_bar)
            [setattr(icon, 'collision', False) for icon in fake_spell_bar.icons]
            fake_spell_bar.bg.on_click = Func(self.clicked_on_slot, fake_spell_bar, i)

        # self.update_loadouts()

        for key, value in kwargs.items():
            setattr(self, key, value)


    def update_loadouts(self):
        ...
        # loadouts = ppoml.load_Array2D(SAVE_DATA['spell_loadouts'], starts_lower_left=False)
        # print('loadouts:', SAVE_DATA['spell_loadouts'])

        # for i, loadout in enumerate(SAVE_DATA['spell_loadouts']):
        #     fake_spell_bar = self.slots[i]
        #     fake_spell_bar.spells = [all_spells.get(name, None) for name in loadout]

    # def loadout_setter(self, value)
    #     self._loadouts =


    def mode_setter(self, value):
        self._mode = value
        if value == 'load':
            self.title.text = 'LOAD'
        elif value == 'save':
            self.title.text = 'SAVE'

    def clicked_on_slot(self, slot, index):
        if self.mode == 'load':
            print('load loadout:', slot.spells)
            SPELL_BAR.spells = slot.spells
            for i, icon in enumerate(SPELL_BAR.icons):
                icon.animate_scale(ICON_SIZE*1.1, delay=(i*.05)+.05, duration=.2, curve=curve.in_out_circ_boomerang)
            Audio('apply_loadout')

        elif self.mode == 'save':
            print('save loadout:', slot.spells, 'index:', index)
            SAVE_DATA['spell_loadouts'][index] = [spell.__name__ if spell else None for spell in SPELL_BAR.spells]
            savesystem.save()
            Audio('save')
            # self.update_loadouts()

    def input(self, key):
        return True # eat input

    def on_enable(self):
        Audio('open_menu')


if __name__ == '__main__':
    from hyposolus import spells
    application.paused = True
    savesystem.load()
    app = Ursina()
    LoadoutMenu(enabled=True)
    background = Entity(parent=camera.ui, model='quad', texture='shore', scale_x=camera.aspect_ratio, z=1)

    real_spell_bar = SpellBar()
    app.run()
