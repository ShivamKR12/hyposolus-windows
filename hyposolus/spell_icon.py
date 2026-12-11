from ursina import Button as Button
from hyposolus.common import *
from hyposolus.spells import Spell, Buff
from ursina import NineSlice


element_colors = {'crystal':color.cyan, 'sand':color.orange, 'sky':color.azure, 'sun':color.gold, 'dark':color.violet, '???':color.magenta}
quad_model = Quad(radius=.1, segments=1)
fresnel_shader.default_input = {
    'bias': .05,
    'scale': 1,
    'power': 4,
    'fresnel_texture':'mural',
    'camera_world_position': Vec3.back * 10,
    # 'fresnel_color': color.hex('#123123')
    }

@generate_properties_for_class()
class SpellIcon(Draggable):
    def __init__(self, spell, radius=.1, **kwargs):
        super().__init__(ignore_paused=True)
        self.lock = (1,1,1)
        self.scale = .075

        # self.icon_entity = Entity(parent=self, model=Quad(), shader=fresnel_shader, ignore=True, z=-.01)
        self.icon_entity = Entity(parent=self, model=Quad(radius=radius), ignore=True)
        self.target_rotation = Vec2(0,0)
        self.shadow = Entity(parent=self, model='quad', scale=3, texture='radial_gradient', color=color.black, enabled=False)

        self.icon_entity.bg_panel = Entity(parent=self.icon_entity, model=Quad(radius=radius*1.5), color=color.azure, scale=1.2, z=.01, enabled=False)

        self.tooltip = Tooltip(text=dedent(f'''
            <orange>Test Tooltip <cyan>[^]<default>     <cyan><image:circle>  ??<yellow>    CD:??<default>

            This is a cool spell that does something very cool.
            ''').strip(),
            ignore_paused=True, wordwrap=30, background_color=color.rgba32(16,16,16,235))

        self.highlight_color = color.white
        self.highlight_scale = 1.
        self.highlight_sound = Audio('open_menu', autoplay=False, auto_destroy=False, parent=self)

        self.cooldown_remaining = 0
        self.cooldown_overlay = Entity(parent=self.icon_entity, model=copy(self.model), color=color.black, alpha=.9, origin_y=-.5, position=(0,-.5), z=-.01, scale_y=0)
        self.cooldown_text = Text(parent=self.icon_entity, text='', world_scale=10, origin=(0,0), z=-.1)

        for key, value in kwargs.items():
            setattr(self, key, value)

        self.spell = spell
        self.ignore_paused = True


    def on_mouse_enter(self):
        super().on_mouse_enter()
        if self.disabled:
            return
        self.shadow.enabled = True
        self.shadow.z = -.2
        self.icon_entity.z = -1
        self.icon_entity.scale = 1.15
        self.icon_entity.bg_panel.enabled = True
        # self.shake(duration=.05, magnitude=.05)

    def on_mouse_exit(self):
        super().on_mouse_exit()
        self.shadow.enabled = False
        self.shadow.z = 0
        self.icon_entity.z = -.1
        self.icon_entity.scale = 1
        self.icon_entity.bg_panel.enabled = False


    def spell_setter(self, spell):
        self._spell = spell
        if spell is None:
            self.tooltip.text = 'Empty Slot'
            self.icon_entity.enabled = False
            self.shadow.visible = False
            return

        self.icon_entity.enabled = True
        self.shadow.visible = False
        name = camel_to_snake(spell.__name__).replace('_',' ').title()
        description = getattr(spell, '__doc__', 'no description')
        is_buff = ' '
        if issubclass(spell, Buff):
            is_buff = '<cyan>[^]<default> '
        duration = ''
        if hasattr(spell, 'duration'):
            duration = f'duration: {spell.duration}'

        # if hasattr(self, 'tooltip') and self.tooltip:
        #     destroy(self.tooltip)
        self.tooltip = Tooltip(text=dedent(f'''
            <orange>{name} {is_buff}    <cyan><image:circle>  {getattr(spell, 'mana_cost', '?')}<yellow>    CD:{getattr(spell, 'cooldown', '?')}<default>

            {description}
            ''').strip(),
            ignore_paused=True, wordwrap=30, background_color=color.rgba32(16,16,16,235), background_model_class=NineSlice, background_radius=.25, padding=.1)
        # self.color = element_colors[spell.element].tint(-.3)
        # print('---', Vec2(self.tooltip.width/self.tooltip.height, 1))
        # print(self.tooltip.background_entity.scale)
        # self.tooltip.background_entity.model = NineSlice(self.tooltip.background_entity.scale.xy, 1.4)
        # self.tooltip.background_entity.color = color.white
        self.tooltip.background_entity.texture = 'nineslice_crystal'
        self.tooltip.background_entity.color = color.white
        # self.color = color.smoke
        self.visible_self = False
        self.icon_entity.texture = 'mural'
        self.icon_entity.tileset_size = Vec2(8,8)
        self.icon_entity.tile_coordinate = spell.coordinate
        self.icon_entity.texture_offset = (spell.coordinate[0]/8, spell.coordinate[1]/8)
        # {spell.shape} / {spell.element}  / {duration}
        # self.highlight_color = element_colors[spell.element]


    def is_equipped_setter(self, value):
        self._is_equipped = value
        self.ignore = value
        self.disabled = value
        if value:
            self.icon_entity.color = color.gray
        else:
            self.icon_entity.color = color.white


    def update(self):
        super().update()
        self.cooldown_remaining -= time.dt
        self.cooldown_remaining = max(self.cooldown_remaining, 0)
        self.cooldown_overlay.scale_y = self.cooldown_remaining / getattr(self.spell, 'cooldown', 1)
        if self.cooldown_remaining > 0:
            self.cooldown_text.text = str(math.ceil(self.cooldown_remaining))
        else:
            self.cooldown_text.text = ' '

        if self.cooldown_remaining:
            self.icon_entity.rotation = Vec3.zero
        else:
            if self.hovered:
                self.target_rotation.y = mouse.point.x * -64
                self.target_rotation.x = mouse.point.y * 64
            else:
                self.target_rotation = Vec2(0,0)

            self.icon_entity.rotation_x = lerp_exponential_decay(self.icon_entity.rotation_x, self.target_rotation.x, time.dt*24)
            self.icon_entity.rotation_y = lerp_exponential_decay(self.icon_entity.rotation_y, self.target_rotation.y, time.dt*24)


    def edit_mode_setter(self, value):
        self._edit_mode = value
        self.ignore_paused = value
        if not value:
            self.lock = (1,1,1)
        else:
            self.lock = (0,0,1)
            self.cooldown_remaining = 0
        # self.lock = [not value for i in range(3)]


if __name__ == '__main__':
    from ursina import texture_importer
    # texture_importer.use_thumbhash = True
    app = Ursina()
    window.color = color._16
    # input_handler.using_gamepad = True


    class TestSpell(Spell):
        '''Deal 50 damage in a 2m radius'''
        element = 'crystal'
        shape = 'mirror'
        cast_time = 0
        cooldown = 1
        mana_cost = 0
        health_cost = 0

        def cast(caster):
            print_on_screen(f'cast: {__class__.name}', origin=(0,0))
            particle = Entity(model='sphere', scale=.1, color=color.azure)
            particle.animate_scale(3, duration=.5)
            particle.fade_out(duration=.5)
            destroy(particle, delay=.5)


    import spells
    icons = [SpellIcon(e, parent=camera.ui, scale=.15, edit_mode=True, is_equipped=False, position=Vec2(*e.coordinate)*.15) for e in spells.all_spells.values()]
    empty_spell_icon = SpellIcon(None, parent=camera.ui, scale=.15, edit_mode=True, is_equipped=False)
    empty_spell_icon.spell = None
    icons.append(empty_spell_icon)


    # grid_layout(icons, max_x=8, origin=(0,0))
    camera.orthographic = True
    camera.fov = .5
    EditorCamera()
    # application.paused=False
    app.run()
