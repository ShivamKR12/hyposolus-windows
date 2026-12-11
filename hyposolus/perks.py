from hyposolus import *
from hyposolus.common import *
from ursina import generate_properties_for_class, DotDict
from hyposolus.wallet import Currency
from hyposolus.portal_shader import portal_shader
from ursina.prefabs.health_bar import HealthBar
from hyposolus import savesystem


# from hyposolus.hyposolus_button import JuicyButton as Button
# 1234567890  1->99:98p
# sand, lightning, water
currencies = [
    (('Sand', 'Spark', 'Dew'), 1),
    (('Stone', 'Thunder Shard', 'Raindrop'), 2),
    (('Glass Shard', 'Lightning Orb', 'Cloud Sphere'), 3),
    (('Crystal', 'Javelin', 'Hydro Sapphire'), 5),
]

perks = Array2D(12, 10, default_value=0)
data = []

# hp 100 -> 200 -> 400 -> 500
for n, cost in ((10,1),(20,1),(30,1),(40,2),    (60,3),(60,3),(60,3),(60,3),(60,3)):
    data.append((f'+{n} HP', cost, (0,0)))
for n, cost in ((5,1),(10,1),(15,1),(20,2)):
    data.append((f'+{n} MP', cost, (1,0)))

for element in ('Sand', 'Lightning', 'Water'):
    for n, cost in ((10,1),(10,1),(30,2)):
        data.append((f'+{n} {element} Melee Damage', cost, (2,0)))
    data.append((f'+{10} {element} Resistance', cost, (3,0)))

[data.append(('+1 Max Blinks', 2, (0,1))) for i in range(2)]
[data.append(('-.1s Blink Cooldown', 2, (0,1))) for i in range(3)]
[data.append(('-.1s Blink Recharge Interval', 1, (0,1))) for i in range(6)]
[data.append(('+1s Float Duration', 1, (0,2))) for i in range(6)]
[data.append(('+5m Starstep Range', 1, (0,0))) for i in range(6)]

# 72 currency gain perks
for x, trigger_type in enumerate(('on Kill', 'on Melee', 'on Spell', 'on Received Damage')):
    for stat_type in ('Chance', ):
        # for element in ('Sand', 'Lightning', 'Water'):
        for i, (rarity_group, cost) in enumerate(currencies):
            for i in range((2,2,1,1)[i]): # num copies
                for item in rarity_group:
                    string = f'+1% {item} Drop {stat_type} {trigger_type}'
                    # icon = f'{item.lower().replace(' ','_')}'
                    data.append((string, cost, (x,3)))
                    # print(string)

total_cost = sum([e[1] for e in data])
points_available = 50 + (2*25)+(3*25) + 64 # +64 because 1 skill point pickup per level
if __name__ == '__main__':
    print('............. num perks:', len(data), '/', perks.width * perks.height)
    print('total_cost:', total_cost)
    print('/', points_available)

data.sort(key=lambda x: x[1])    # sort by cost

def spiral_coords(width, height):
    cx, cy = width // 2, height // 2
    x, y = cx, cy
    yield Vec2(x, y)

    step = 1
    while step < max(width, height):
        for dx, dy, times in [(1, 0, step), (0, 1, step), (-1, 0, step + 1), (0, -1, step + 1)]:
            for _ in range(times):
                x += dx
                y += dy
                if 0 <= x < width and 0 <= y < height:
                    yield Vec2(x, y)
        step += 2

# place in a spiral pattern
coords = list(spiral_coords(perks.width, perks.height))
for i, coord in enumerate(coords[:min(len(data), len(coords))]):
    perks[coord.X][coord.Y] = data[i]


# all_coords = [Vec2(x,y) for (x,y), _ in enumerate_2d(perks)]
# for i, coord in enumerate(random.sample(all_coords, min(len(data), perks.width*perks.height))):
#     perks[coord.X][coord.Y] = data[i]


class PerkButton(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # self.collision = False

    def on_mouse_enter(self):
        super().on_mouse_enter()
        self.shake(magnitude=.25)


@generate_properties_for_class()
class PerksMenu(Entity):
    def __init__(self, parent=camera.ui, **kwargs):
        # Entity.ignore_paused = True
        super().__init__(parent=parent, ignore_paused=True, **kwargs)
        self.ui_parent = Entity(parent=self, enabled=False, z=-10)
        self.button = Button( parent=self, scale=.05, position=Vec3(.5,-.5+.025,-1), origin=(0,-.5), text=' ', model=NineSlice, radius=.4, texture='nineslice_ancient_darkness', color=color.hex('#848484'), on_click=self.open, ignore_paused=False)
        self.button.unspent_points_indicator = Button(parent=self.button, scale=.5, text='00', x=.25, y=1, z=-.1, text_size=.5, model=NineSlice, texture='nineslice_ancient_darkness', color=color.hex('#848484'), radius=.5, collider=None)
        self.button.input_hint = Button(parent=self.button, scale=[.5,.4], text='H', x=.5, y=.5, z=-.1, text_size=.5, radius=.25, color=color.hex('#777777'), alpha=.5, collider=None)

        self.back_button = Button(parent=self.ui_parent, scale=.05, position=(-.5,-.45,-1), text='back', text_size=.25, model=NineSlice, texture='nineslice_crystal', ignore_paused=True, on_click=self.close)
        self.button.input_hint = Button(parent=self.back_button, scale=[.5,.4], text='H', x=.5, y=0, z=-.1, text_size=.5, radius=.25, color=color.hex('#777777'), alpha=.5, collider=None)

        # self.center_indicator = Entity(parent=self.ui_parent, scale=(.01,.01,10), model='quad', rotation_z=45)
        # self.bg = Entity(model='quad', color=color._16, scale=3, parent=self.ui_parent, z=10)
        self.bg = Entity(name='spell_menu.bg', parent=self.ui_parent, model='quad', collider='box', scale=10, shader=portal_shader, texture='black_sand', color=color.dark_gray, z=1, alpha=1)

        self.cant_afford_effect = Text(parent=self.ui_parent, text='Can\'t afford', z=-100, origin=(0,0), color=color.hex('#d4007b'), alpha=0, scale=.75, ignore_paused=True)
        self.cant_afford_effect.create_background(padding=(.05,.025), radius=.5, color=color.hex('#151311b8'))
        self.cant_afford_effect.background_entity.alpha = 0
        self.cant_afford_effect.background_entity.ignore_paused = True
        self.point_counter = HealthBar(parent=self.ui_parent, scale=(.3,.015), bar_color=color.hex('#a170a2'), position=(-.15,-.45), text_size=.5, ignore_paused=True)
        self.reset_button = Button(parent=self.ui_parent, text='Reset', position=[-.25,-.45], text_size=.75, on_click=self.reset, model=NineSlice, texture='nineslice_crystal').fit_to_text()
        # self.unlock_sound = Audio('submit', volume=.5, ignore_paused=True, autoplay=False)
        # self.populate()
        self.perk_button_parent = None


        # self.camera = EditorCamera(loose_parent=self.ui_parent)
        # self.ignore_paused = True
        # self.ui_parent.ignore_paused = True
        # for e in self.ui_parent.get_descendants():
        #     e.ignore_paused = True
        # print('------------------', self.ui_parent.ignore_paused)
        # print('------------------', self.bg.ignore_paused)
        # Entity.ignore_paused = False

    def populate(self):
        if self.perk_button_parent:
            return
        self.perk_button_parent = Entity(parent=self.ui_parent, scale=Vec3(.1,.1,2)*.9)
        self.perk_buttons = Array2D(*perks.size, default_value=None)

        for (x,y), _ in enumerate_2d(self.perk_buttons):
            perk_button = PerkButton(parent=self.perk_button_parent, scale=.85,
                # ght_scale=1.25,
                # text_color=color.hex('#afafaf'), text='?', wordwrap=10, text_size=.4,
                position=Vec2(x,y)-(perks.size/2)+Vec2(.5,.9), model=NineSlice, radius=.4, texture='nineslice_ancient_darkness',
                color=color.hex('#b7b7b7'), highlight_color=color.hex('#ffffff'), alpha=.9
                )
            perk_button.highlight_sound = Audio('button_focus', pitch=1, volume=.75, autoplay=False, ignore_paused=True)
            perk_button.exit_sound = Audio('button_focus', pitch=2, volume=.5, autoplay=False, ignore_paused=True)
            # perk_button.pressed_sound = Audio('submit', volume=.5, autoplay=False)

            perk_button.cost_label = Button(collider=None, parent=perk_button, scale=.4, position=[.45,.45,-.1], text='?', text_color=color.smoke, model=Circle(6), color=color.hex('#412567'))
            perk_button.cost_label.text_entity.scale = 20
            self.perk_buttons[x][y] = perk_button
            def _on_click(x=x, y=y, perk_button=perk_button):
                if perk_button.disabled:
                    return
                perk_name, cost, _ = perks[x][y]
                # print('cliked position:', x, y)
                if self.points_left < cost:
                    self.cant_afford_effect.alpha = 1
                    self.cant_afford_effect.background_entity.alpha = 1
                    self.cant_afford_effect.fade_out(duration=1)
                    self.cant_afford_effect.background_entity.fade_out(duration=1)
                    self.cant_afford_effect.position = mouse.position.xy
                    self.cant_afford_effect.animate('y', mouse.y+.05, curve=curve.out_expo, duration=1)
                    self.point_counter.shake(magnitude=.05)
                    # Audio('submit', volume=.5, ignore_paused=True)
                    return
                self.equipped_perks[x][y] = 1
                play_particle_system('unlock_perk', parent=perk_button, z=-1, scale=.25, unscaled=True, ignore_paused=True)
                # self.unlock_sound.pitch = random.uniform(.8,.85)
                # print(self.unlock_sound.pitch, random.uniform(.9,1.1))
                # self.unlock_sound.pitch = random.choice([pow(1 / 1.05946309436, offset) for offset in (-2,-1,0,1,2)])
                # self.unlock_sound.play()
                Audio('submit', volume=.5, ignore_paused=True, pitch=random.choice([pow(1 / 1.05946309436, offset) for offset in (-2,-1,0,1,2)]))
                self.equipped_perks = self.equipped_perks   # update state

            perk_button.on_click = _on_click

        for (x, y), perk in enumerate_2d(perks):
            perk_button = self.perk_buttons[int(x)][int(y)]
            if perk:
                name, cost, icon_coord = perk
                perk_button.tooltip = Tooltip(text=name, background_model_class=NineSlice, background_radius=.25, padding=.05, ignore_paused=True)
                perk_button.tooltip.background_entity.texture = 'nineslice_crystal'
                perk_button.tooltip.background_entity.color = color.white
                perk_button.tooltip.background_entity.alpha = .9

                # perk_button.text = name.replace(' ','\n')
                # perk_button.text = perk_button.text.replace('')
                perk_button.cost_label.text = f'{cost}'
                perk_button.icon_entity = Entity(parent=perk_button, z=-.1, model='quad', texture='perk_icons', scale=.5, alpha=.75, tileset_size=[4,4], tile_coordinate=icon_coord, color=color.hex('#b431bd'))
                # tex = load_texture(icon)
                # if tex:
                #     # perk_button.icon = tex
                #     perk_button.icon_entity = Entity(parent=perk_button, z=-.1, model='diamond', texture=tex, scale=.75, alpha=1,
                #     # shader=portal_shader, , shader_input=dict(mask_texture='radial_gradient', angle_texture=None)
                #     )
                # else:
                #     print_warning('missing icon:', icon)
                #     perk_button.icon_entity = Entity(parent=perk_button, z=-.1, model=Quad(radius=.5), texture='sandstone', scale=.3, alpha=.5,)
        # grid_layout(self.perk_button_parent.children, max_x=10, origin=(0,0), spacing=Vec2(.15))
        # self.reset()
        if savesystem.current_save_file:
            self.equipped_perks = SAVE_DATA['equipped_perks']


    def reset(self):
        self.equipped_perks = Array2D(*perks.size, default_value=0)


    def equipped_perks_setter(self, value:Array2D):
        self._equipped_perks = value
        if not self.perk_button_parent:
            return

        for (x,y), is_unlocked in enumerate_2d(value):
            # print('--', x, y, is_unlocked)
            self.perk_buttons[x][y].enabled = is_unlocked

            self.perk_buttons[x][y].disabled = is_unlocked
            self.perk_buttons[x][y].color = color.hex('#545454') if is_unlocked else color.white
            self.perk_buttons[x][y].cost_label.enabled = not is_unlocked
            # self.perk_buttons[x][y].text_entity.alpha = 1 if not is_unlocked else .5
            self.perk_buttons[x][y].icon_entity.color = color.hex('#9d65b3ff') if not is_unlocked else color.hex('#2b1739')
            # self.perk_buttons[x][y].icon_entity.alpha = .7 if not is_unlocked else .25

        # show available neighboring perks
        for (x,y), e in enumerate_2d(self.perk_buttons):
            if not e.disabled:
                continue
            for offset in Vec2.cardinal_directions:
                neighbor = self.perk_buttons.get(x+offset.X, y+offset.Y)

                if neighbor:
                    # print('unlock neighbor:', x+offset.X, y+offset.Y)
                    neighbor.enabled = True
                else:
                    print('error:', x, y)


        # for e in ((7,4), (7,5), (8,4), (8,5)):  # moddle ones are always enabled
        middle = (self.perk_buttons.size // 2) - Vec2.one
        for offset in (Vec2(0,0), Vec2(1,0), Vec2(0,1), Vec2(1,1)):  # moddle ones are always enabled
            self.perk_buttons.get(*(middle + offset)).enabled = True

        self.update_points()

    @property
    def total_available_points(self):
        from hyposolus.xp import xp_to_level
        level, leftover_xp = xp_to_level(PLAYER.xp)
        num_points = level
        if level >= 50:
            num_points += (level-50)
        if level >= 75:
            num_points += (level-75)

        return num_points


    @property
    def points_used(self):
        n = 0
        for (x, y), is_unlocked in enumerate_2d(self.equipped_perks):
            if not is_unlocked:
                continue

            perk = perks[x][y]
            if perk:
                name, cost, icon = perk
                n += cost
        return n

    @property
    def points_left(self):
        return self.total_available_points - self.points_used


    def update_points(self):
        self.point_counter.max_value = self.total_available_points
        self.button.unspent_points_indicator.text = str(self.points_left)
        self.point_counter.value = self.points_left
        print(self.point_counter.value, self.point_counter.max_value)


    def update(self):
        if self.ui_parent.enabled and mouse.left and mouse.hovered_entity and mouse.hovered_entity.parent == self.perk_button_parent:
            if hasattr(self, 'prev_clicked') and self.prev_clicked != mouse.hovered_entity:
                mouse.hovered_entity.on_click()
            self.prev_clicked = mouse.hovered_entity


    def open(self):
        self.populate()
        application.paused = True
        self.ui_parent.enabled = True
        mouse.locked = False

    def close(self):
        if not self.ui_parent.enabled:
            return
        application.paused = False
        self.ui_parent.enabled = False
        mouse.locked = True
        apply_perks()

        destroy(self.perk_button_parent)
        self.perk_button_parent = None

        savesystem.save()


    def toggle(self):
        if not self.ui_parent.enabled:
            self.open()
        else:
            self.close()


    def input(self, key):
        combined_key = input_handler.get_combined_key(key)
        if combined_key == 'h':
            if not self.ui_parent.enabled:
                self.open()
            else:
                self.close()

        if combined_key == 'escape' and self.ui_parent.enabled:
            self.close()
            return True


def apply_perks():
    print('applying perks')
    if not hasattr(PLAYER, 'base_max_hp'): PLAYER.base_max_hp = PLAYER.max_hp
    if not hasattr(PLAYER, 'base_max_mana'): PLAYER.base_max_mana = PLAYER.max_mana

    PLAYER.max_hp = PLAYER.base_max_hp
    PLAYER.max_mana = PLAYER.base_max_mana

    for (x,y), perk in enumerate_2d(perks):
        if not PLAYER.perks_menu.equipped_perks.get(x, y):
            continue

        perk_name, cost, _ = perks[x][y]
        amount, effect = perk_name.split(' ', 1)
        # print('----', effect)
        if effect == 'HP':
            PLAYER.max_hp += int(amount)
            print('player max_hp -> ', PLAYER.max_hp)
        elif effect == 'MP':
            PLAYER.max_mana += int(amount)
        elif effect == 'Max Blinks':
            PLAYER.blink.max_blinks += 1

        elif effect == 'Blink Cooldown':
            PLAYER.blink.max_blinks += float(amount[:-1])
        elif effect == 'Blink Recharge Interval':
            PLAYER.blink.recharge_interval += float(amount[:-1])



if __name__ == '__main__':
    app = Ursina(forced_aspect_ratio=16/9, size=(1920,1080), borderless=False)
    from hyposolus.player import Player
    Player()
    PLAYER.xp = 20_0000
    PhysicsEntity(model='plane', scale=16, collider='box')
    # PLAYER = Entity(xp=20_0000)

    # perks_menu = PerksMenu()

    test = Entity(ignore_paused=True)
    def input(key):
        if key == 'u':
            print('unlock all')
            PLAYER.perks_menu.equipped_perks = Array2D(*perks.size, default_value=1)
            for c in PLAYER.perks_menu.perk_button_parent.children:
                c.disabled = False
        elif key == 'space':
            for e in PLAYER.perks_menu.perk_button_parent.children:
                e.enabled = True
    test.input = input

    # for level in range(101):
    #     num_points = level
    #     if level >= 50:
    #         num_points += (level-50)
    #     if level >= 75:
    #         num_points += (level-75)
    #     print(f'{level}: {num_points}')

    # PLAYER.perks_menu.open()
    savesystem.load('save_1.py')
    app.run()
