from hyposolus.common import *
from hyposolus.spell_bar import SpellIcon, SpellBar
from hyposolus.spells import all_spells
# from hyposolus.loadout_menu import LoadoutMenu
from hyposolus.portal_shader import portal_shader
from hyposolus import savesystem
from hyposolus.hyposolus_button import JuicyButton as HyposolusButton

@generate_properties_for_class()
class SpellMenu(Entity):
    instance = None

    def __init__(self, width=8, height=8, populate=True, start_open=False, **kwargs):
        super().__init__(parent=camera.ui, ignore_paused=True)
        self.menu = Entity(parent=camera.ui, model=Quad(radius=.015), texture='white_cube', texture_scale=(width,height), scale =(width*.1,height*.1), origin=(0,-.5), position=(0,-.35), color=hsv(0,0,.1,.9), enabled=False, collider='box')
        # self.menu.texture = 'mural'; self.menu.texture_scale = Vec2(1); self.menu.color=color.white

        self.width = width
        self.height = height
        self.grid = Array2D(width=width, height=height, default_value=None)
        self.icons = []
        self.icon_parent = Entity(parent=self.menu, position=Vec2(-.5,0)+ Vec2(.5/width,.5/height), scale=(1/width,1/height))
        self.bg = Entity(name='spell_menu.bg', parent=self.menu, model='quad', collider='box', scale=10, shader=portal_shader, texture='stars', texture_scale=self.world_scale.xy/20, color=color._32, z=1, on_click=self.close)

        # if not LoadoutMenu.instance:
        #     LoadoutMenu()
        # self.load_loadout_button = HyposolusButton(parent=self.menu, origin=(.5,-.5), position=(-.55,0), scale=(.2,.075), text='load')
        # def load_loadout_button_on_click():
        #     LoadoutMenu.instance.enabled = True
        #     LoadoutMenu.instance.mode = 'load'
        # self.load_loadout_button.on_click = load_loadout_button_on_click

        # self.save_loadout_button = HyposolusButton(parent=self.menu, origin=(.5,-.5), position=(-.55,.1), scale=(.2,.075), text='save')
        # def save_loadout_button_on_click():
        #     LoadoutMenu.instance.enabled = True
        #     LoadoutMenu.instance.mode = 'save'
        # self.save_loadout_button.on_click = save_loadout_button_on_click

        for key, value in kwargs.items():
            setattr(self, key, value)

        for spell in all_spells.values():
            self.add_item(spell, *spell.coordinate)

        for (x,y), value in enumerate_2d(self.grid):
            if value is None:
                Text(parent=self.icon_parent, position=(x,y,-1), text=f'({x}, {y})', origin=(0,0), scale=8)

        self.update_is_equipped()


        self.is_open = False
        SpellMenu.instance = self
        if start_open:
            self.open()

    def open(self):
        self.menu.enabled = True
        self._org_paused = application.paused
        application.pause()
        self._org_mouse_locked = mouse.locked
        mouse.locked = False
        SPELL_BAR.reset_icons()

        self.is_open = True
        self.update_can_drag_spell_bar_icon()
        self.update_is_equipped()
        # self.update_unlocked()
        # LoadoutMenu.instance.enabled = False
        Audio('open_menu')

        for icon in self.icons:
            icon.edit_mode = True

        for icon in SPELL_BAR.icons:
            icon.edit_mode = True

            # drop logic inside spell bar
            def drop(icon=icon):
                if not icon.edit_mode:
                    return
                dragged_from_index = SPELL_BAR.icons.index(icon)
                icon.collision = False
                mouse.update()
                print('---------drop on', mouse.hovered_entity)

                if mouse.hovered_entity == SPELL_BAR.bg:    # dropped on bg, so don't do anything
                    SPELL_BAR.reset_icons(duration=0)

                elif mouse.hovered_entity in SPELL_BAR.icons:    # swap spells
                    dropped_on_index = SPELL_BAR.icons.index(mouse.hovered_entity)
                    spell_a = icon.spell
                    spell_b = SPELL_BAR.spells[dropped_on_index]
                    SPELL_BAR.spells[dropped_on_index] = spell_a
                    SPELL_BAR.spells[dragged_from_index] = spell_b
                    SPELL_BAR.reset_icons(duration=0)
                    SPELL_BAR.spells = SPELL_BAR.spells

                else:   # dropped outside, so unbind spell
                    SPELL_BAR.reset_icons(duration=0)
                    SPELL_BAR.spells[dragged_from_index] = None
                    SPELL_BAR.spells = SPELL_BAR.spells
                    print('----', SPELL_BAR.spells)

                SPELL_BAR.save()
                icon.collision = True
                self.update_can_drag_spell_bar_icon()
                self.update_is_equipped()
                # print('--------', mouse.hovered_entity)
            icon.drop = drop


    def update_can_drag_spell_bar_icon(self):
        # print('-update_can_drag_spell_bar_icon')
        for icon in SPELL_BAR.icons:
            # print('dadawdawdawd', icon.spell)
            icon.edit_mode = True
            if icon.spell is None:
                icon.lock = (1,1,1)
            else:
                icon.lock = (0,0,1)


    # def find_free_spot(self):
    #     for y in range(self.height):
    #         for x in range(self.width):
    #             if not self.grid[x][y]:
    #                 # print('found free spot:', x, y)
    #                 return x, y


    def update_is_equipped(self):
        print('update_is_equipped')
        for spell_icon in self.icons:
            spell_icon.is_equipped = spell_icon.spell in SPELL_BAR.spells


    # def update_unlocked(self):
    #     for spell_icon in self.icons:
    #         # spell_icon.visible = spell_icon.spell.__name__ in SAVE_DATA['unlocked_spells']
    #         coord = Vec2(*spell_icon.spell.coordinate)
    #         # print('coord:', coord, SAVE_DATA['unlocked_spells'][coord.X][coord.Y])
    #         # spell_icon.visible = SAVE_DATA['unlocked_spells'][coord.X][coord.Y] > 0
    #         # spell_icon.visible = True
    #         # print(SAVE_DATA['unlocked_spells'])
    #         # print(spell_icon.spell.__name__ , spell_icon.spell.__name__ in SAVE_DATA['unlocked_spells'])

    def unlocked_spells_setter(self, value):
        self._unlocked_spells = value
        for (x,y), is_unlocked in enumerate_2d(value):
            if self.grid[x][y] is None:
                continue
            self.grid[x][y].enabled = bool(is_unlocked)
            print('--', is_unlocked, self.grid[x][y].enabled)


    def add_item(self, item, x=None, y=None):
        # print('add item:', item)

        if len(self.children) >= self.width*self.height:
            print('inventory full')
            error_message = Text('<red>Inventory is full!', origin=(0,-1.5), x=-.5, scale=2)
            destroy(error_message, delay=1)
            return

        icon = SpellIcon(spell=item, parent=self.icon_parent, lock=(0,0,1), scale=.99, position=Vec3(x,y,-.5), enabled=False)
        self.grid[x][y] = icon
        self.icons.append(icon)

        def drag():
            icon.value = self.grid[icon.X][icon.Y]
            icon.org_pos = (icon.x, icon.y)
            icon.z -= 1   # ensure the dragged item overlaps the rest

        # drop logic for spells inside the menu
        def drop(icon=icon):
            if not icon.edit_mode:
                return
            icon.x = icon.X
            icon.y = icon.Y
            icon.z += 1

            if mouse.hovered_entity:
                icon.collision = False
                mouse.update()
                # print(mouse.hovered_entity.spell)
                if mouse.hovered_entity in SPELL_BAR.icons: # dropped on a spell in the spell bar
                    dropped_on_index = mouse.hovered_entity.parent.icons.index(mouse.hovered_entity)
                    print('SLOT SPELL', dropped_on_index)
                    # spell_to_replace = SPELL_BAR.spells[spell_bar_index]
                    if icon.spell in SPELL_BAR.spells:
                        index = SPELL_BAR.spells.index(icon.spell)
                        SPELL_BAR.spells[index] = None

                    SPELL_BAR.spells[dropped_on_index] = icon.spell
                    SPELL_BAR.spells = SPELL_BAR.spells
                    self.update_is_equipped()
                    self.update_can_drag_spell_bar_icon()

                icon.collision = True

            icon.position = (icon.org_pos)  # return to original position


        icon.drag = drag
        icon.drop = drop
        return icon


    def close(self):
        print('CLOSE SPELL MENU')
        self.menu.enabled = False
        self.is_open = False
        application.resume()
        mouse.locked = self._org_mouse_locked
        # LoadoutMenu.instance.enabled = False
        Audio('close_menu')

        for icon in SPELL_BAR.icons:
            icon.edit_mode = False
            # icon.lock = (1,1,1)


    def input(self, key):
        combined_key = input_handler.get_combined_key(key)

        if key == 'open_spell_menu':
            if not self.is_open:
                self.open()
            else:
                self.close()

        # if combined_key == 'control+shift+alt+u':
        #     # SAVE_DATA['unlocked_spells'] = [e.spell.__name__ for e in self.icons]
        #     savesystem.save()
        #     self.update_unlocked()

        # if key == 'left mouse down' and mouse.hovered_entity in self.icons:
        #     spell = mouse.hovered_entity.spell
        #     # print('UNLOCK SPELL', spell)
        #     unlocked_spells = self.unlocked_spells

        #     if held_keys['control'] and spell.__name__ not in unlocked_spells:
        #         unlocked_spells.append(spell.__name__)
        #         savesystem.save()

        #     elif held_keys['alt'] and spell.__name__ in unlocked_spells:
        #         unlocked_spells.remove(spell.__name__)
        #         savesystem.save()

            # self.update_unlocked()


if __name__ == '__main__':
    from hyposolus import spells
    from hyposolus.spell_menu import SpellMenu

    # print('-----------equipped_spells:', SAVE_DATA['equipped_spells'])
    # print('-----------sssssssssssave data:', SAVE_DATA['unlocked_spells'])

    app = Ursina(borderless=False)
    # from hyposolus.player import Player
    # Player()
    spell_bar = SpellBar()
    # spell_bar.spells = [spells.Reflect, spells.SandShield, spells.SkyAbsorb, spells.Blind, spells.DarkPact, spells.CrystalShield, spells.Brace]

    spell_menu = SpellMenu()
    spell_menu.unlocked_spells = Array2D(spell_menu.width, spell_menu.height, default_value=1)
    spell_menu.open()
    print('-------------------', SpellMenu, bool(SpellMenu.instance))
    # savesystem.load(Path('save_1.py'))

    #  Test(Entity):
    #     def update(self):
    #         if mouse.hovered_entity:
    #             print(mouse.hovered_entity, getattr(mouse.hovered_entity, 'is_equipped', None), getattr(mouse.hovered_entity, 'edit_mode', None))
    #             print(getattr(mouse.hovered_entity, 'lock', None))
    # Test(ignore_paused=True)
    # shapes = ['mirror', 'cross', 'pyramid', 'sphere', 'star', 'sword', 'line']
    # ys = {shape : 0 for shape in shapes}
    # for spell in spells + buffs:
    #     if not spell.shape in shapes:
    #         continue
    #     x = shapes.index(spell.shape)
    #     # print(spell)
    #     inventory.add_item(spell, x=x, y=ys[spell.shape])
    #     ys[spell.shape] += 1


    # spell_menu.enabled = True
    background = Entity(parent=camera.ui, model='quad', texture='shore', scale_x=camera.aspect_ratio, z=10)


    app.run()
