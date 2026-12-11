from ursina import Shader, Vec2, Vec3, Func, load_texture, window
portal_shader = Shader(
name='portal_shader', language=Shader.GLSL,
vertex='''
#version 330 core

uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelViewMatrix;
in vec4 p3d_Vertex;

in vec2 p3d_MultiTexCoord0;
out vec2 uvs;

uniform mat3 p3d_NormalMatrix;
in vec3 p3d_Normal;
out vec3 eye;
out vec3 angle_normal;
out vec3 view_normal;

void main() {
    gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
    uvs = p3d_MultiTexCoord0;

    eye = normalize(vec3(p3d_ModelViewMatrix * vec4(p3d_Vertex.xyz, 1.0)));
    angle_normal = normalize(p3d_NormalMatrix * vec3(0.,0.,-1.));
    view_normal = normalize(p3d_NormalMatrix * p3d_Normal);
}
''',

fragment='''
#version 150


uniform vec4 p3d_ColorScale;
// in vec4 p3d_Color;
uniform sampler2D p3d_Texture0;
uniform vec2 texture_scale;
uniform vec2 texture_offset;

in vec2 uvs;
uniform sampler2D mask_texture;
uniform vec2 mask_texture_scale;
uniform vec2 mask_texture_offset;
uniform vec2 window_size;

in vec3 eye;
in vec3 angle_normal;
in vec3 view_normal;
uniform sampler2D angle_texture;
uniform sampler2D matcap_texture;

out vec4 fragColor;

void main() {
    vec2 screenspace_uvs = vec2(gl_FragCoord.x / window_size.y, gl_FragCoord.y/window_size.y);
    fragColor = texture(p3d_Texture0, (screenspace_uvs + texture_offset) * texture_scale);
    fragColor *= p3d_ColorScale;

    // angle tint
    vec3 r_angle = reflect(eye, angle_normal);
    float m_angle = 2. * sqrt(pow(r_angle.x, 2.) + pow(r_angle.y, 2.) + pow(r_angle.z + 1., 2.));
    vec2 angle_normal = r_angle.xy / m_angle + .5;
    fragColor.rgb += (texture(angle_texture, angle_normal) * p3d_ColorScale).rgb;

    // matcap "fresnel"
    vec3 r = reflect(eye, view_normal);
    float m = 2. * sqrt(pow(r.x, 2.) + pow(r.y, 2.) + pow(r.z + 1., 2.));
    vec2 view_normal = r.xy / m + .5;
    fragColor.rgb += (texture(matcap_texture, view_normal) * p3d_ColorScale).rgb;

    // mask
    vec2 mask_uvs = (uvs * mask_texture_scale) + mask_texture_offset;
    fragColor.a *= texture(mask_texture, mask_uvs).a;
}


''',
default_input = {
    'texture_scale': Vec2(1,1),
    'texture_offset': Vec2(0,0),
    'mask_texture': Func(load_texture, 'white_cube'),
    'mask_texture_scale': Vec2(1,1),
    'mask_texture_offset': Vec2(0,0),
    'window_size': window.size,

    'angle_texture': Func(load_texture, 'matcap_mono'),
    'matcap_texture': Func(load_texture, 'matcap_mono_2'),
}
,
continuous_input = {
    'window_size': Func(getattr, window, 'size'),
}
)


if __name__ == '__main__':
    from ursina import *
    app = Ursina(borderless=False)
    window.color = color.black

    quad = Entity(model='quad', shader=portal_shader, texture='stars', y=2, scale=2)
    quad.set_shader_input('mask_texture', load_texture('radial_gradient'))

    sphere = Entity(model='icosphere', shader=portal_shader, texture='stars', y=2, x=2, scale=2)
    sphere.set_shader_input('mask_texture', load_texture('radial_gradient'))

    # e = FrameAnimation3d('mono_run_', fps=8, shader=portal_shader, texture='stars')
    # for frame in e.frames:
    #     frame.shader = portal_shader
    #     frame.texture = 'stars'
    #     frame.texture_scale = Vec2(1)
    # Entity(parent=scene, shader=portal_shader, texture='stars', model='quad', scale_x=camera.aspect_ratio)
    Sky(color=color.light_gray)
    EditorCamera()

    quad.texture_scale = Vec2(.5)
    # quad.set_shader_input('mask_texture_scale', Vec2(2))
    # quad
    def update():
    #     # e.texture_offset += Vec2(time.dt*.005,0)

        quad.texture_offset += Vec2(1,1)*time.dt * .005
        # quad.set_shader_input('mask_texture_offset', quad.texture_offset*-100)
    #     # print(window.size)

    app.run()
