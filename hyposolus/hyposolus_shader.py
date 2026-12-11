from ursina import Shader, Vec2, color, Vec3, Color, Func, scene, camera



hyposolus_shader = Shader(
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

// for shadows
uniform mat3 p3d_NormalMatrix;
out vec3 vertex_position;
out vec3 normal_vector;
out vec4 shadow_coord[1];
uniform struct {
    vec4 position;
    vec3 color;
    vec3 attenuation;
    vec3 spotDirection;
    float spotCosCutoff;
    float spotExponent;
    sampler2DShadow shadowMap;
    mat4 shadowViewMatrix;
} p3d_LightSource[1];

void main() {
    gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
    texcoord = p3d_MultiTexCoord0;

    world_normal = normalize(mat3(p3d_ModelMatrix) * p3d_Normal);
    vertex_world_position = (p3d_ModelMatrix * p3d_Vertex).xyz;
    vertex_color = p3d_Color;

    // for shadows
    vertex_position = vec3(p3d_ModelViewMatrix * p3d_Vertex);
    normal_vector = normalize(p3d_NormalMatrix * p3d_Normal);
    shadow_coord[0] = p3d_LightSource[0].shadowViewMatrix * vec4(vertex_position, 1);
}

''',

fragment='''
#version 150

uniform vec4 p3d_ColorScale;
in vec2 texcoord;
out vec4 fragment_color;

uniform sampler2D p3d_Texture0;
uniform sampler2D side_texture;
in vec3 world_normal;
in vec3 vertex_world_position;

uniform vec2 texture_scale;
uniform vec2 side_texture_scale;

in vec4 vertex_color;
uniform mat4 p3d_ModelViewMatrix;
uniform vec3 camera_world_position;

uniform vec4 top_color;
uniform vec4 bottom_color;
uniform vec4 left_color;
uniform vec4 right_color;
uniform vec4 front_color;
uniform vec4 back_color;

uniform vec4 fog_color;
uniform float fog_start;
uniform float fog_end;

uniform sampler2D heightmap;

// for shadows
uniform struct {
    vec4 position;
    vec3 color;
    vec3 attenuation;
    vec3 spotDirection;
    float spotCosCutoff;
    float spotExponent;
    sampler2DShadow shadowMap;
    mat4 shadowViewMatrix;
} p3d_LightSource[1];
const float M_PI = 3.141592653589793;
in vec3 vertex_position;
in vec3 normal_vector;
in vec4 shadow_coord[1];
uniform float shadow_bias;
uniform vec4 shadow_color;
uniform float shadow_blur;
uniform int shadow_samples;


vec3 blend(vec3 texture_a, float texture_a_blend, float a1, vec3 texture_b, float texture_b_blend, float a2) {
    float depth = 0.1;
    float ma = max(texture_a_blend + a1, texture_b_blend + a2) - depth;

    float b1 = max(texture_a_blend + a1 - ma, 0);
    float b2 = max(texture_b_blend + a2 - ma, 0);

    return (texture_a.rgb * b1 + texture_b.rgb * b2) / (b1 + b2);
}

vec4 cast_shadows(vec4 color) {
    float shadow_samples_float = float(shadow_samples);
    float half_shadow_blur = shadow_blur / 2.0;

    for (int i = 0; i < p3d_LightSource.length(); ++i) {
        vec3 diff = p3d_LightSource[i].position.xyz - vertex_position * p3d_LightSource[i].position.w;
        vec3 L = normalize(diff);

        float NdotL = clamp(dot(normal_vector, L), 0.001, 1.0);
        //vec3 light_contribution = NdotL * p3d_LightSource[i].color / M_PI;
        vec3 light_contribution = vec3(.0);

        vec4 shadow_coordinates = shadow_coord[i];
        shadow_coordinates.z += shadow_bias;

        vec3 converted_shadow_color = (vec3(1.0, 1.0, 1.0) - shadow_color.rgb) * shadow_color.a;
        color.rgb *= p3d_LightSource[i].color.rgb;

        float shadow = 0.0;
        for (int x = 0; x < shadow_samples; ++x) {
            for (int y = 0; y < shadow_samples; ++y) {
                float dx = float(x) * shadow_blur / shadow_samples_float - half_shadow_blur;
                float dy = float(y) * shadow_blur / shadow_samples_float - half_shadow_blur;
                vec4 coord = shadow_coordinates;
                coord.x += dx;
                coord.y += dy;
                shadow += textureProj(p3d_LightSource[i].shadowMap, coord);
            }
        }
        shadow /= (shadow_samples_float * shadow_samples_float);

        color.rgb += shadow * converted_shadow_color;
        color.rgb += light_contribution - converted_shadow_color;
    }

    return color;
}


void main(){
    //Constant width Triplanar blending
    // vec3 blend_weights = world_normal*world_normal * texture(side_texture, (vertex_world_position.xz) * side_texture_scale).r;//or abs(world_normal) for linear falloff(and adjust BlendZone)
    // float h = texture(side_texture, (vertex_world_position.xz) * side_texture_scale).r;
    vec3 blend_weights = abs(world_normal);//or abs(world_normal) for linear falloff(and adjust BlendZone)
    float maxBlend = max(blend_weights.x, max(blend_weights.y, blend_weights.z));
    float BlendZone = .1f;
    blend_weights = blend_weights - maxBlend*BlendZone;
    blend_weights = max(blend_weights, 0.0);
    float rcpBlend = 1.0 / (blend_weights.x + blend_weights.y + blend_weights.z);
    vec3 blended = blend_weights * rcpBlend;


    vec3 base_x = texture(side_texture, vertex_world_position.zy * side_texture_scale).rgb * blended.x;
    vec3 base_y = texture(side_texture, (vertex_world_position.xz) * side_texture_scale).rgb * blended.y;
    vec3 base_z = texture(side_texture, vertex_world_position.xy * side_texture_scale).rgb * blended.z;

    vec3 top_x = texture(p3d_Texture0, vertex_world_position.zy * texture_scale).rgb * blended.x;
    vec3 top_y = texture(p3d_Texture0, (vertex_world_position.xz) * texture_scale).rgb * blended.y;
    vec3 top_z = texture(p3d_Texture0, vertex_world_position.xy * texture_scale).rgb * blended.z;

    float h = texture(heightmap, vertex_world_position.xz*texture_scale).r;
    vec3 triplanar_base = (base_x + base_y + base_z);
    vec3 triplanar_top = (top_x + top_y + top_z);

    float b = world_normal.y-abs(world_normal.x)-abs(world_normal.z);
    b = clamp(b+.1, 0., 1.);
    vec3 triplanar = blend(triplanar_base, 1.0, .1, triplanar_top, h, b);

    //vec4 vert_color = mix(bottom_color, top_color, world_normal.y);
    //vert_color *= mix(left_color, right_color, world_normal.x) * 1.5;
    //vert_color *= mix(front_color, back_color, world_normal.z) * 2.;
    //vert_color = mix(vert_color, vec4(1), 0.1);
    //vert_color *= 1.25;

    fragment_color = vec4(triplanar.rgb, 1) * vertex_color * p3d_ColorScale;

    //fragment_color = cast_shadows(fragment_color);

    float distance_to_camera = length(vertex_world_position.xyz - camera_world_position);
    float fog_length = fog_end - fog_start;
    float t = distance_to_camera/fog_length;
    t = clamp(t, 0., 1.);
    fragment_color.rgb = mix(fragment_color.rgb, fog_color.rgb, t * fog_color.a);

    fragment_color.a = p3d_ColorScale.a;
}

''',
default_input = {
    'texture_scale' : Vec2(.1, .1),
    'side_texture' : 'brick',
    'side_texture_scale' : Vec2(1, 1),

    'top_color': color.hsv(220, .12, .82),
    'bottom_color': color.hsv(285, .13, .47),
    'left_color': color.hsv(217, .3, .68),
    'right_color': color.hsv(0, .25, .93),
    'front_color': color.hsv(231, .08, .69),
    'back_color': color.hsv(240, .05, .76),

    'camera_world_position' : Vec3.zero,

    'shadow_color' : Color(0, .5, 1, .25),
    'shadow_blur': .005,
    'shadow_samples': 4,
    'shadow_bias': 0.001,

    'fog_color' : Func(getattr, scene, 'fog_color'),
    'fog_start': 10,
    'fog_end': 400,
    }
,
continuous_input = {
    'camera_world_position': Func(getattr, camera, 'world_position'),
    'fog_color': Func(getattr, scene, 'fog_color'),
    }
)

hyposolus_shader.sky_color = color.hsv(220, .12, .82)
hyposolus_shader.continuous_input['top_color'] = Func(getattr, hyposolus_shader, 'sky_color')


if __name__ == '__main__':
    from ursina import *
    from ursina.prefabs.primitives import *
    app = Ursina(borderless=False)
    window.color = color.black

    shader = hyposolus_shaderTrue

    b = AzureSphere(shader=shader, rotation_y=180, x=3, texture='grass')

    Sky(color=color.light_gray)

    a = Entity(model='cube', texture='grass', y=1, x=-6, scale=3, shader=shader, alpha=.5, shader_input={
        'side_texture': load_texture('dirt_wall_round'),
        'side_texture_scale': Vec2(.25),
        'heightmap': load_texture('grass_blend_map'),
    })
    a.texture.filtering = False
    a.set_shader_input('side_texture', load_texture('dirt_wall_round'))
    level_geometry = Entity(model='test_level.ursinamesh', texture='grass.png', y=2, x=1, scale=4, flipped_faces=1,
        shader=shader,
        texture_scale=Vec2(.1),
        shader_input={
            'side_texture': load_texture('dirt_wall_round'),
            'side_texture_scale': Vec2(.1),
            'heightmap': load_texture('grass_blend_map'),
            }
    )
    # level_geometry.model.generate_normals(smooth=True)

    ground = Entity(model='plane', scale=16, texture='grass', shader=shader, color=color.red)
    # from ursina.lights import DirectionalLight
    # sun = DirectionalLight(shadow_map_resolution=(2048,2048))
    # sun.look_at(Vec3(-1,-1,-1))
    # sun._light.show_frustum()
    # scene.fog_density = (1, 50)
    Sky(color=color.light_gray)
    EditorCamera()

    sun = DirectionalLight()
    sun.look_at(Vec3(-.5,-1,-.1))

    scene.fog_density = (10,400)
    scene.fog_color = color.light_gray

    level = Entity(model='test_3_gi_test', scale=(16,16,8), rotation_x=-90, y=-4+.01, shader=hyposolus_shader, texture='grass', texture_scale=Vec2(.05),
        shader_input=dict(side_texture=load_texture('eroded_stones_wall'), side_texture_scale=Vec2(.035)), double_sided=True, x=2*256, z=2*256)


    app.run()
