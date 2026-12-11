# from hyposolus.import_tools import import_all_except_self
# import_all_except_self(hyposolus.common)
from hyposolus.common import *
from ursina.color import hex


class HitNumber(Text):
    def __init__(self, position=Vec3.zero, value='?', color=color.white, world_scale=25, duration=.6, **kwargs):
        super().__init__(parent=scene, position=position, text=f'{value}', billboard=True, origin=(0,-.5), color=color, unlit=True, **kwargs)
        self.shadow = Text(parent=self, origin=self.origin, text=self.text, color=hex('#0e0717'), position=(.002,-.002,.001), unlit=True)
        # self.world_scale = world_scale * 1.5
        self.world_scale = world_scale
        self.animate('world_scale', Vec3(world_scale), duration=.1, curve=curve.linear)
        # duration = .6
        self.animate_y(self.y+.5, duration=duration*.5, curve=curve.out_circ)
        invoke(self.animate_y, self.y-1, duration=duration*.5, curve=curve.in_circ, delay=duration*.5)
        self.animate_x(self.x+random.choice((-1,1)), duration=duration, curve=curve.in_circ)
        # self.rotation_z = random.uniform(-5,5)
        self.fade_out(delay=duration*.5, duration=duration*.5, curve=curve.linear)
        self.shadow.fade_out(delay=duration*.5, duration=duration*.5, curve=curve.linear)
        destroy(self, delay=duration+1)

if __name__ == '__main__':
    app = Ursina()


    def input(key):
        if key == 'space':
            HitNumber(Vec3.zero, random.randint(1,100))

    EditorCamera()
    app.run()
