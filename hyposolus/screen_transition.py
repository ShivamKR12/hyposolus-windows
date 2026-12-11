from ursina import *
from ursina.shaders.transition_shader import transition_shader
from hyposolus.common import *
from ursina.scripts.property_generator import generate_properties_for_class

@generate_properties_for_class()
class ScreenTransition(Entity):
    default_values = dict(parent=camera.ui, model='quad', scale=(Vec2(window.aspect_ratio, 1)*2.5).yx, rotation_z=-90, z=-10, material=dict(shader=transition_shader, mask_texture='sword_slash'), min_cutoff=1, color=color.black)

    def __init__(self, **kwargs):
        kwargs = __class__.default_values | kwargs
        super().__init__(**kwargs)

        self.set_shader_input('mask_texture', 'sword_slash')
        self.set_shader_input('min_cutoff', 1)
        self.start = Func(self.animate_shader_input, 'min_cutoff', 0, duration=.5, curve=curve.linear, ignore_paused=True)
        self.end = Func(self.animate_shader_input, 'min_cutoff', 1, duration=.5, curve=curve.linear, ignore_paused=True)
        self.sequence = Sequence(self.start, Wait(.75), self.end, ignore_paused=True, auto_destroy=False)


instance = None
def start():
    global instance
    if not instance:
        instance = ScreenTransition()

    instance.sequence.start()
    print('start ScreenTransition')


if __name__ == '__main__':
    app = Ursina()
    def input(key):
        if key == 'space':
            start()

    app.run()