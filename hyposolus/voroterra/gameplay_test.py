from ursina import *


app = Ursina(size = (1920, 1080), borderless=False, vsync=False)

if not load_model('test_3_gi_test'):
    # Entity(model='test_3_gi_test.blend')
    scene = load_blender_scene('test_3_gi_test',
        reload=0
        )
    # scene.scale = 1.75
    # scene.meshes['test.001'].generate_normals(smooth=True)
    # scene.meshes['test.001'].save('test_3_gi_test.bam')
# scene.test.collider = 'mesh'

from ursina import *


hyposolus_shader = Shader(
name='hyposolus_shader', language=Shader.GLSL,
vertex='''
#version 140
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelMatrix;
in vec2 p3d_MultiTexCoord0;
in vec4 p3d_Vertex;
in vec3 p3d_Normal;
in vec4 p3d_Color;
out vec3 world_normal;
out vec3 vertex_world_position;
out vec2 texcoord;
out vec4 vertex_color;
// out float distance_to_camera;
out vec3 cameraPosition;


void main() {
    gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
    texcoord = p3d_MultiTexCoord0;

    world_normal = normalize(mat3(p3d_ModelMatrix) * p3d_Normal);
    vertex_world_position = (p3d_ModelMatrix * p3d_Vertex).xyz;
    vertex_color = p3d_Color;

    vec3 cameraPosition = vec3(inverse(p3d_ModelViewProjectionMatrix)[3]);
    // float distance_to_camera = length(vertex_world_position.xyz - cameraPosition);
    // float t = distanceToCamera/500.0;
    // vertex_color.r = mix(vertex_color.r, .75, t);
    // vertex_color.g = mix(vertex_color.g, .75, t);
    // vertex_color.b = mix(vertex_color.b, .75, t);
    // //vertex_color.a = mix(1.0, 0.0, t);

}
''',

fragment='''
#version 150

uniform vec4 p3d_ColorScale;
in vec2 texcoord;
out vec4 fragColor;

uniform sampler2D p3d_Texture0;
uniform sampler2D side_texture;
in vec3 world_normal;
in vec3 vertex_world_position;

uniform vec2 texture_scale;
uniform vec2 side_texture_scale;

in vec4 vertex_color;
in vec3 cameraPosition;

uniform vec4 top_color;
uniform vec4 bottom_color;
uniform vec4 left_color;
uniform vec4 right_color;
uniform vec4 front_color;
uniform vec4 back_color;


void main(){
    //Constant width Triplanar blending
    vec3 blend_weights = world_normal*world_normal;//or abs(world_normal) for linear falloff(and adjust BlendZone)
    float maxBlend = max(blend_weights.x, max(blend_weights.y, blend_weights.z));
    float BlendZone = 0.8f;
    blend_weights = blend_weights - maxBlend*BlendZone;
    blend_weights = max(blend_weights, 0.0);
    float rcpBlend = 1.0 / (blend_weights.x + blend_weights.y + blend_weights.z);
    vec3 blend = blend_weights * rcpBlend;

    vec3 albedoX = texture(side_texture, vertex_world_position.zy * side_texture_scale).rgb*blend.x;
    vec3 albedoY = texture(side_texture, vertex_world_position.xz * side_texture_scale).rgb*blend.y;
    vec3 albedoZ = texture(side_texture, vertex_world_position.xy * side_texture_scale).rgb*blend.z;

    if (world_normal.y > .0) {
		    albedoY = texture(p3d_Texture0, vertex_world_position.xz * texture_scale.xy).rgb*blend.y;
    }

    vec3 triPlanar = (albedoX + albedoY + albedoZ);

    vec4 vert_color = mix(bottom_color, top_color, world_normal.y);
    vert_color *= mix(left_color, right_color, world_normal.x) * 1.5;
    vert_color *= mix(front_color, back_color, world_normal.z) * 2.;
    vert_color = mix(vert_color, vec4(1), 0.1);
    vert_color *= 1.25;

    fragColor = vec4(triPlanar.rgb, 1) * vertex_color * vert_color;

    float distance_to_camera = length(vertex_world_position.xyz - cameraPosition);
    vec3 fog_color = vec3(.75);
    float t = distance_to_camera/1000.0;
    t = clamp(t, 0., 1.);
    fragColor.rgb = mix(fragColor.rgb, fog_color, t);
    fragColor.a = mix(1, 0., clamp(t-.9, 0., 1.));
}

''',
geometry='',
default_input = {
    'texture_scale' : Vec2(1,1),
    'side_texture' : 'brick',
    'side_texture_scale' : Vec2(1,1),

    'top_color': color.hsv(220, .12, .82),
    'bottom_color': color.hsv(285, .13, .47),
    'left_color': color.hsv(217, .3, .68),
    'right_color': color.hsv(0, .25, .93),
    'front_color': color.hsv(231, .08, .69),
    'back_color': color.hsv(240, .05, .76),
    }
)

chunks = []
for x in range(8):
    for z in range(8):
        level = Entity(model='test_3_gi_test', scale=(16,16,8), rotation_x=-90, y=-4+.01, shader=hyposolus_shader, texture='grass', texture_scale=Vec2(.05),
            shader_input=dict(side_texture=load_texture('eroded_stones_wall'), side_texture_scale=Vec2(.035)), double_sided=True, x=x*256, z=z*256)
        chunks.append(level)
# from ursina.prefabs.first_person_controller import FirstPersonController
# player = FirstPersonController(gravity=1, speed=6, position=(4,2,4), jump_height=5)
Entity(model='plane', collider='box', scale=(1000,.1,1000), visible=False)
# # EditorCamera()
Sky()

from ursina import *
from ursina.shaders import matcap_shader

class ThirdPersonController(Entity):
    def __init__(self, **kwargs):
        super().__init__()
        self.speed = 25
        self.velocity = Vec3(0,0,0)
        self.current_speed = 0
        self.shadow = Entity(parent=self, model='plane', texture='radial_gradient', scale=1, y=.005, color=color.black)
        camera.z = -13
        camera.fov = 90
        self.ec = EditorCamera(rotation=(25,0,0), move_speed=0, pan_speed=(0,0), rotate_key='rotate_key')
        self.camera_offset = Vec3(0,1,0)
        self.traverse_target = scene
        self.ignore_list = [self, ]

        held_keys['rotate_key'] = True      # hack for making the editor camera always rotate
        self.camera_smoothing = 10

        self.rotation_helper = Entity()
        def rotation_helper_update():
            self.rotation_helper.position = self.ec.position
            self.rotation_helper.rotation_y = self.ec.rotation_y
        self.rotation_helper.update = rotation_helper_update

        self.direction_helper = Entity(parent=self.rotation_helper, scale=.1, model='wireframe_cube', always_on_top=True, enabled=False)
        mouse.locked = True
        mouse.visible = False
        self.graphics = Entity(model=Cone(8, radius=.4), color=color.hex('#121024'))
        self.graphics.model.generate_normals(smooth=False)

        self.animator = Animator({
            'run' :  FrameAnimation3d('catboy_run_000', fps=16/2.083, shader=matcap_shader, texture='cyberpunk_catboy', parent=self.graphics),
            'idle' : FrameAnimation3d('catboy_run_000001', shader=matcap_shader, texture='cyberpunk_catboy', parent=self.graphics),
        })

        self.height = 2
        self.gravity = 1
        self.grounded = False
        self.jump_height = 2
        self.jump_up_duration = .5
        self.fall_after = .35 # will interrupt jump up
        self.jumping = False
        self.air_time = 0

        for key, value in kwargs.items():
            setattr(self, key, value)


    def input(self, key):
        if key == 'space':
            self.jump()


    def update(self):
        # mouse.velocity = [clamp(e, -self.max_mouse_vel,self.max_mouse_vel) for e in mouse.velocity]
        # mouse.right = True
        h = max((held_keys['gamepad left stick x'], held_keys['d']-held_keys['a']), key=lambda x: abs(x))
        v = max((held_keys['gamepad left stick y'], held_keys['w']-held_keys['s']), key=lambda x: abs(x))
        self.direction = Vec3(h,0,v).normalized()
        self.input_strength = min(Vec3(h,0,v).length(), 1)

        ray = raycast(self.position+Vec3(0,.5,0), self.forward, traverse_target=self.traverse_target, ignore=self.ignore_list, distance=.5)
        if not ray.hit:
            self.velocity = self.forward * time.dt * self.speed * self.input_strength

            # avoid walls
            if raycast(self.position+Vec3(-.0,1,0), Vec3(1,0,0), distance=.5, traverse_target=self.traverse_target, ignore=self.ignore_list).hit:
                self.velocity[0] = min(self.velocity[0], 0)
            if raycast(self.position+Vec3(-.0,1,0), Vec3(-1,0,0), distance=.5, traverse_target=self.traverse_target, ignore=self.ignore_list).hit:
                self.velocity[0] = max(self.velocity[0], 0)
            if raycast(self.position+Vec3(-.0,1,0), Vec3(0,0,1), distance=.5, traverse_target=self.traverse_target, ignore=self.ignore_list).hit:
                self.velocity[2] = min(self.velocity[2], 0)
            if raycast(self.position+Vec3(-.0,1,0), Vec3(0,0,-1), distance=.5, traverse_target=self.traverse_target, ignore=self.ignore_list).hit:
                self.velocity[2] = max(self.velocity[2], 0)

            self.position += self.velocity

        self.current_speed = self.velocity.length()

        if self.input_strength:
            self.direction_helper.position = self.direction * 3
            self.look_at_2d(self.direction_helper.world_position, 'y')
            self.animator.state = 'run'
        else:
            self.animator.state = 'idle'

        self.graphics.rotation_x = lerp_exponential_decay(self.graphics.srotation_x, self.input_strength * 25, time.dt*16)  # tilt in direction you're moving
        self.ec.position = lerp_exponential_decay(self.ec.position, self.position + self.camera_offset, time.dt*self.camera_smoothing)
        # self.ec.rotation_y += (held_keys['e'] - held_keys['q']) * time.dt * 35

        self.graphics.position = self.position
        self.graphics.quaternion = slerp_exponential_decay(self.graphics.quaternion, self.quaternion, time.dt*12)


        if self.gravity:
            # gravity
            ray = raycast(self.world_position+(0,self.height,0), self.down, ignore=(self,))
            # ray = boxcast(self.world_position+(0,2,0), self.down, ignore=(self,))

            if ray.distance <= self.height+.1:
                if not self.grounded:
                    self.land()
                self.grounded = True
                # make sure it's not a wall and that the point is not too far up
                if ray.world_normal.y > .7 and ray.world_point.y - self.world_y < .5: # walk up slope
                    self.y = ray.world_point[1]
                return
            else:
                self.grounded = False

            # if not on ground and not on way up in jump, fall
            self.y -= min(self.air_time, ray.distance-.05) * time.dt * 100
            self.air_time += time.dt * .25 * self.gravity


    def jump(self):
        if not self.grounded:
            return

        self.grounded = False
        self.animate_y(self.y+self.jump_height, self.jump_up_duration, resolution=int(1//time.dt), curve=curve.out_expo)
        invoke(self.start_fall, delay=self.fall_after)


    def start_fall(self):
        self.y_animator.pause()
        self.jumping = False

    def land(self):
        # print('land')
        self.air_time = 0
        self.grounded = True


# player = ThirdPersonController(gravity=0)
# from ursina.scripts.noclip_mode import NoclipMode
# player.add_script(NoclipMode(speed=200))
EditorCamera()

window.size = (1920, 1080)
window.position = (0,0)

from ursina.prefabs.pause_menu import PauseMenu
PauseMenu()

def update():
    for level_geometry in chunks:
        level_geometry.set_shader_input('camera_world_position', camera.world_position)
    level.set_shader_input('camera_world_position', camera.world_position)

app.run()
