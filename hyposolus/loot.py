from hyposolus.common import *

class Loot(Entity):
    instances = []

    def __init__(self, position, name='gold', model='icosphere', scale=.2, color=color.turquoise, **kwargs):
        position = Vec3(*position)
        super().__init__(name=name, model=model, scale=scale, color=color, position=position+Vec3(0,2,0), ready=False, **kwargs)
        if name:
            self.text_entity = Text(parent=self, y=3, world_scale=Vec3(6), origin=(0,-.5), text=name, billboard=True, enabled=False, unlit=True, always_on_top=True)
            self.text_entity.create_background(padding=(.05,.025), radius=.025)
        # Entity(model='quad', parent=loot.text_entity, scale=(loot.text_entity.width*Text.size, loot.text_entity.height*Text.size), z=.1, color=color.black90)
        dur = .4
        self.animate_x(position.x+random.uniform(-2,2), duration=dur, curve=curve.out_expo)
        self.animate_z(position.z+random.uniform(-2,2), duration=dur, curve=curve.out_expo)
        self.animate_y(position.y, duration=dur*2, curve=curve.out_bounce)
        # ursfx([(0.0, 1.0), (0.09, 0.5), (0.25, 0.5), (0.32, 0.5), (1.0, 0.0)], volume=1, wave='sine', pitch=-2, speed=2.6)
        note_pitches = (2,1,2,2,1,2,2)  # natural minor
        note_pitches = (-6,-5,-3,-1,0,2,4)  # natural minor
        note_pitches = (0,2,3,5)  # natural minor
        # (3,2,2,3,2) # minor pentatonic
        # Audio('drop', pitch=2, volume=.5)
        # Audio('drop', pitch=pow(1 / 1.05946309436, random.choice(note_pitches)), volume=.5)
        # invoke(Audio, 'drop', pitch=1+pow(1 / 1.05946309436, random.choice(note_pitches)), volume=.5, delay=.1)

        @after(dur)
        def _():
            self.ready = True
            if self.name:
                self.text_entity.enabled = True
            # loot.text_entity.create_background(radius=0)
            Loot.instances.append(self)
            # print('added loot instance.', len(Loot.instances))

    def pickup(self):
        # ParticleSystem(position=self.position, scale=1,
        #     start_size=Vec3(1,1,1),
        #     end_size=Vec3(0,3,0),
        #     speed=2,
        #     lifetime=.5,
        #     auto_play=False,
        #     # direction_randomness=Vec3(30,360,30),
        #     move_directions='up',
        #     mesh='diamond',
        #     size_curve = curve.linear,
        #     start_color = (color.cyan, hsv(300,.5,1)),
        #     end_color = (color.yellow, color.orange),
        #     color_curve=curve.linear,
        #     num_particles=1,
        #     # spawn_points = [v.xzy for v in Circle(radius=1).vertices][::-1],
        #     # spawn_type = 'random',
        #     spawn_interval=.0125,
        #     name='loot_pickup', seed=0,
        #     )
        # ParticleSystem(position=self.position+Vec3(0,.5,0), scale=1,
        #     speed=1,
        #     lifetime=.5,
        #     auto_play=False,
        #     direction_randomness=Vec3(360,360,360),
        #     move_directions='up',
        #     mesh='icosphere',
        #     start_size=.5,
        #     end_size=0,
        #     size_curve = curve.linear,
        #     start_color = color.cyan,
        #     end_color = color.gold,
        #     color_curve=curve.linear,
        #     num_particles=4,
        #     # spawn_points = [v.xzy for v in Circle(radius=3).vertices][::-1],
        #     # spawn_type = 'random',
        #     # spawn_interval=.0125,
        #     name='loot_pickup_dust', seed=0,
        #     )
        ursfx([(0.0, 1.0), (0.09, 0.5), (0.25, 0.5), (0.32, 0.5), (1.0, 0.0)], volume=0.75, wave='sine', pitch=6, speed=2.6)

        destroy(self)


    def on_destroy(self):
        Loot.instances.remove(self)




if __name__ == '__main__':
    app = Ursina()
    Loot(Vec3.zero)
    EditorCamera()

    def input(key):
        if key == 'space':
            for i in range(5):
                e = Entity(model=Cone(), scale=.1, rotation_x=180, shader=matcap_shader, texture='matcap_dall_e', y=1)
                e.animate_y(2)



    ground = Entity(model='plane', texture='grass', scale=10)
    player_placeholder = Entity(model='wireframe_cube', scale_y=2, origin_y=-.5, color=color.orange, position=(3,0,-2))
    app.run()
