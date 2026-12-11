from ursina import Shader, Vec2, Vec3, Color, Func, scene, camera

matcap_shader = Shader(name='matcap_shader', language=Shader.GLSL,
vertex = '''\
#version 140
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelMatrix;
uniform mat4 p3d_ModelViewMatrix;
uniform mat3 p3d_NormalMatrix;
in vec4 p3d_Vertex;
in vec3 p3d_Normal;

uniform float fade;

out vec3 eye;
out vec3 view_normal;
// reflect alternative:
// r = e - 2. * dot( n, e ) * n;
// for shadows
out vec3 vertex_position;
out vec3 vertex_world_position;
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
    vec4 vertex = p3d_Vertex;
    vertex.xyz += p3d_Normal * fade;
    gl_Position = p3d_ModelViewProjectionMatrix * vertex;

    eye = normalize(vec3(p3d_ModelViewMatrix * vec4(p3d_Vertex.xyz, 1.0)));
    view_normal = normalize( p3d_NormalMatrix * p3d_Normal );

    // for fog
    vertex_world_position = (p3d_ModelMatrix * p3d_Vertex).xyz;

    // for shadows
    vertex_position = vec3(p3d_ModelViewMatrix * vertex);
    normal_vector = normalize(p3d_NormalMatrix * p3d_Normal);
    shadow_coord[0] = p3d_LightSource[0].shadowViewMatrix * vec4(vertex_position, 1);

}
''',
fragment='''
#version 130
uniform sampler2D p3d_Texture0;
uniform vec4 p3d_ColorScale;

in vec3 eye;
in vec3 view_normal;
out vec4 fragColor;

// for alpha cutoff
uniform sampler2D mask_texture;
uniform float alpha_cutoff;

in vec3 vertex_world_position;
uniform vec3 camera_world_position;
uniform vec3 fog_color;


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

vec4 do_alpha_cutoff(vec4 fragColor, vec2 uv) {
    float value = texture(mask_texture, uv).r;
    if (value > alpha_cutoff) {
        fragColor.a = 0.;
    }
    return fragColor;
}

void main() {
    vec3 r = reflect(eye, view_normal);
    float m = 2. * sqrt(pow(r.x, 2.) + pow(r.y, 2.) + pow(r.z + 1., 2.));
    vec2 view_normal = r.xy / m + .5;

    fragColor = texture(p3d_Texture0, view_normal) * p3d_ColorScale;

    fragColor = cast_shadows(fragColor);

    // fog
    float distance_to_camera = length(vertex_world_position.xyz - camera_world_position);
    float t = distance_to_camera/400.0;
    t = clamp(t, 0., 1.);
    fragColor.rgb = mix(fragColor.rgb, fog_color, t);

    fragColor = do_alpha_cutoff(fragColor, view_normal);


}

''',
default_input = {
    'shadow_color' : Color(0, .5, 1, .5),
    'shadow_blur': .005,
    'shadow_samples': 4,
    'shadow_bias': 0.001,
    'fade' : 0.0,
    'alpha_cutoff': 1,
    'mask_texture': 'perlin_noise',

    'fog_color' : Func(getattr, scene, 'fog_color'),

    }
,
continuous_input = {
    'camera_world_position': Func(getattr, camera, 'world_position'),
    'fog_color': Func(getattr, scene, 'fog_color'),
    }
)


if __name__ == '__main__':
    from ursina import *
    from ursina.prefabs.primitives import *
    app = Ursina()
    window.color=color.black

    shader = matcap_shader

    a = WhiteCube(shader=shader, texture='shore')
    b = WhiteSphere(shader=shader, rotation_y=180, x=3, texture='shore')
    # AzureSphere(shader=a.shader, y=2)
    WhitePlane(shader=shader, scale=10, y=-.5, texture='shore')

    Sky(color=color.light_gray)
    EditorCamera()

    # def update():
    #     b.rotation_z += 1
    #     b.rotation_y += 1
    #     b.rotation_x += 1

        # b.set_shader_input('fade', .5)

    # b.model.vertices = [b.model.vertices[i] for i in b.model.indices]
    # b.model.generate()
    Button(text='explode', on_click=Func(b.animate_shader_input, 'alpha_cutoff', 0, duration=1, curve=curve.out_expo), scale=.1, x=-.5)
    slider = Slider(text='alpha_cutoff', dynamic=True, default=1)
    def _set_min_cutoff():
        b.set_shader_input('alpha_cutoff', slider.value)
    slider.on_value_changed = _set_min_cutoff

    sun = DirectionalLight()
    sun.look_at(Vec3(2,-1,-.1))
    # EditorCamera()
    print('-----------------', repr(a.shader))
    app.run()
