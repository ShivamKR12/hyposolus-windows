from ursina import *

app = Ursina()
path = Path('.') / 'levels/sword.voroterra'
with path.open('r') as f:
    text = f.read()

from ursina import Color
scope_vars = dict(
    dict=dict,
    int=int,
    decode_voxels=decode_voxels,
    Array2D=Array2D,
    Vec3=Vec3,
    Color=Color,
    hsv=hsv,

    level_data=None,
    )
exec(text, {'__builtins__': {}, '__name__':'exec'}, scope_vars)
level_data = scope_vars['level_data']
from hyposolus import hyposolus_shader
terrain_mesh = Entity(model='sword_terrain.bam', shader=hyposolus_shader, texture='grass')
terrain_mesh = Entity(model='sword_buildings.ursinamesh', shader=hyposolus_shader, texture='grass')
EditorCamera()

# random.seed(0)
voxels = level_data['voxels']

perlin_noise = load_texture('perlin_noise')
Entity(model='plane', scale=voxels.size, texture=perlin_noise, origin=(-.5,0,-.5), y=2, alpha=.5)
pixels = perlin_noise.pixels


for (x,y,z), value in enumerate_3d(voxels):
    # if( y==1
    neighbors = [voxels.get(*(Vec3(x,y+1,z)+offset)) for offset in (Vec3.right, Vec3.left, Vec3.forward, Vec3.back)]
    if (value==1 and not voxels.get(x,y+1,z)
        and any([e for e in neighbors if e > 0 and e < 2])
        # and (voxels.get(x+1,y+1,z) or voxels.get(x-1,y+1,z) or voxels.get(x,y+1,z+1) or voxels.get(x,y+1,z-1))
        and random.random() < .5
    # and Color(*sample_bilinear(pixels, x, z)).v >.5
    ):
    # if value:
        e = Entity(model='icosphere', color=color.green, position=Vec3(x+.5,y+1,z+.5), origin_y=-.5, scale=1.2)
        e.position += Vec3(random.random(), 0, random.random()) *.2

bounds = voxels.bounds
bounding_box = Entity(model='wireframe_cube', position=bounds.center, scale=bounds.size+Vec3.one)



app.run()