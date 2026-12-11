from ursina import *
from ursina.shaders import triplanar_shader
from hyposolus.common import *
from player import Player
from hyposolus_shader import hyposolus_shader


app = Ursina()


magic_crystal = Entity(model='magic_crystal', shader=triplanar_shader, texture='star_gem.png', texture_scale=Vec2(.2,.4)*.1, scale=1, y=5,
    shader_input=dict(side_texture=load_texture('star_gem'), side_texture_scale=Vec2(.2,.4)*.1), )

ground = Entity(model=Plane((64,64)), scale=128, collider='box', texture='grass')
player = Player(speed=20)
player.speed=20

shader = Shader(
name='hyposolus_shader', language=Shader.GLSL,
vertex='''
#version 140
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelViewMatrix;
in vec2 p3d_MultiTexCoord0;
in vec4 p3d_Vertex;
in vec3 p3d_Normal;
in vec4 p3d_Color;
out vec3 world_normal;
out vec3 vertex_world_position;
out vec2 texcoord;
out vec4 vertex_color;

uniform mat4 p3d_ProjectionMatrix;
uniform mat4 p3d_ModelMatrix;
uniform vec3 camera_world_position;



void main() {
    gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
    texcoord = p3d_MultiTexCoord0;

    world_normal = normalize(mat3(p3d_ModelMatrix) * p3d_Normal);
    vertex_world_position = (p3d_ModelMatrix * p3d_Vertex).xyz;
    vertex_color = p3d_Color;

    // vec3 camera_world_position = vec3(inverse(p3d_ModelViewProjectionMatrix)[3]);
    // vec4 camera_clip_position = vec4(0.0, 0.0, 0.0, 1.0);
    // vec4 camera_eye_position = inverse(p3d_ProjectionMatrix) * camera_clip_position;
    // vec3 camera_world_position = (inverse(p3d_ModelViewMatrix) * camera_eye_position).xyz;

    float distance_to_camera = length(vertex_world_position.xyz - camera_world_position);
    gl_Position.y += distance_to_camera * distance_to_camera * -.02;

}
''',
fragment = hyposolus_shader.fragment,
geometry='',
default_input = {
    'texture_scale' : Vec2(.1),
    'side_texture' : 'grass',
    'side_texture_scale' : Vec2(1,1),

    'top_color': color.hsv(220, .12, .82),
    'bottom_color': color.hsv(285, .13, .47),
    'left_color': color.hsv(217, .3, .68),
    'right_color': color.hsv(0, .25, .93),
    'front_color': color.hsv(231, .08, .69),
    'back_color': color.hsv(240, .05, .76),

    'camera_world_position' : Vec3.zero,
    }
)
# camera.fov = 150
ground.shader = shader
magic_crystal.shader = shader
def update():
    ground.set_shader_input('camera_world_position', player.world_position)
    magic_crystal.set_shader_input('camera_world_position', player.world_position)
    magic_crystal.scale = clamp(1-(distance(player.position, magic_crystal.position)*.01), 0, 1)
Sky(texture='sky_shadowbringers')
app.run()
