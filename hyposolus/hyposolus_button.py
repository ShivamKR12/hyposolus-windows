from ursina import Button, Animation, color, camera, Audio, mouse, NineSlice, Vec3, hsv

class JuicyButton(Button):

    click_effect = None
    default_values = dict(color=color.hex('#ebe1ffd1'), highlight_scale=1.2, highlight_color=color.hex('#ebe1ffd1'), texture='stars', pressed_color=color.violet, text_color=color.hex('#454545'), text_size=1, highlight_text_size=1.75, highlight_text_color=color.black)

    def __init__(self, **kwargs):
        kwargs = __class__.default_values | kwargs

        # if not __class__.click_effect:
        #     # __class__.click_effect = Animation('sparkle_impact.gif', parent=camera.ui, loop=False, autoplay=False, scale=.1)
        #     __class__.click_effect = Animation('impact_round.gif', parent=camera.ui, loop=False, autoplay=False, scale=.1, alpha=.5)
        # if 'model' in kwargs:
        #     del kwargs['model']
        super().__init__(**kwargs)
        self.model = NineSlice(entity_scale=self.scale.xy, outset=.4)
        # got to set theses again after chaning the model
        self.origin = self.origin
        self.text_origin = self.text_origin

        self.texture = 'nineslice_rainbow'
        # self.color = color.white
        self.highlight_sound = Audio('button_focus', pitch=1, volume=.75, autoplay=False)
        self.exit_sound = Audio('button_focus', pitch=2, volume=.5, autoplay=False)
        self.pressed_sound = Audio('submit', volume=.5, autoplay=False)

    # def on_mouse_enter(self):
    #     # self.highlight_sound.pitch = random.uniform(.8, 1.2)
    #     super().on_mouse_enter()
    #     self.shake(duration=.05, magnitude=.05)

    # def on_mouse_exit(self):
    #     super().on_mouse_exit()
    #     self.exit_sound.play()

    # def input(self, key):
    #     super().input(key)
    #     if  __class__.click_effect and self.hovered and key == 'left mouse down' and mouse.world_point:
    #         __class__.click_effect.position = mouse.position
    #         __class__.click_effect.z = -1
    #         __class__.click_effect.start()


if __name__ == '__main__':
    from ursina import Ursina, grid_layout, Vec2, Sprite, Text
    app = Ursina(size=(1920,1080))
    Text.default_font = 'Quicksand-Bold.ttf'

    # buttons = [Button(text='click me', scale=(.2,.1), model=NineSlice(Vec3(2,1,1), 1.4), color=color.white, text_color=color.black, texture='nineslice_rainbow') for i in range(5)]
    buttons = [JuicyButton(text=t, scale=(.3,.1), origin=(0,0)) for t in ('CONTINUE', 'NEW GAME', 'OPTIONS', 'QUIT')]
    grid_layout(buttons, spacing=Vec2(0,-.02), max_x=1, offset=(0,0), origin=(0,.5))
    # for b in buttons:
    #     b.fit_to_text(padding=Vec2(.3))
    bg = Sprite('shore', color=color.dark_gray)

    app.run()