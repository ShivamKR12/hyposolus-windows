from ursina import *
import random

class MoodParticles(Entity):
    def __init__(self, target, num_particles=50, radius=32, **kwargs):
        super().__init__(**kwargs)
        self.target = target
        self.num_particles = num_particles
        self.radius = radius

        self.positions = []
        self.velocities = []
        self.entities = []

        for _ in range(num_particles):
            self.entities.append(Entity(
                parent=self,
                model='quad',
                texture='radial_gradient',
                color=color.white,
                scale=0.1,
                billboard=True,

                position = self.random_position_near_target(),
                velocity=Vec3(0,-.1,0) * random.uniform(.2,.5),
            ))

    def update(self):
        for e in self.entities:
            e.position += e.velocity * time.dt

            # check 3D distance
            if distance(e.position, self.target.world_position) > self.radius:
                e.position = self.random_position_near_target()
                e.velocity = Vec3(0,-.1,0) * random.uniform(.2,.5)


    def random_position_near_target(self):
        return self.target.world_position + Vec3(
            random.uniform(-self.radius, self.radius),
            random.uniform(-self.radius, self.radius),
            random.uniform(-self.radius, self.radius)
        )


if __name__ == '__main__':
    from hyposolus.third_person_controller import ThirdPersonController
    app = Ursina(vsync=False)
    input_handler.bind('space', 'jump')
    ground = Entity(model='plane', scale=10, collider='box', name='ground', color=color.gray)
    # ground.rb = RigidBody(entity=ground, shape=BoxShape(size=Vec3(1,0,1)))

    Entity(model='plane', scale=10, collider='box', z=10, rotation_x=-30, y=2, color=color.gray, name='ground')

    player = ThirdPersonController(max_jumps=2, y=2)

    Sky(color=color.rgb(10, 20, 30))

    MoodParticles(player)
    app.run()