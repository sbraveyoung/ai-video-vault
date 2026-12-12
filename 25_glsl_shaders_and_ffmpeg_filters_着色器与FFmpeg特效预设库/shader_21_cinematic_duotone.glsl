#version 300 es
precision highp float;

// ============================================================================
// SHADER_21: Cinematic Teal-Gold Duotone (电影级青金双色调色映射)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    vec4 src = texture(u_tex0, uv);
    float amt = clamp(u_intensity, 0.0, 1.0);
    float l = dot(src.rgb, vec3(0.2126, 0.7152, 0.0722));
    l = smoothstep(0.04, 0.96, l);
    vec3 shadowCol = vec3(0.04, 0.16, 0.24);
    vec3 midCol = vec3(0.14, 0.48, 0.56);
    vec3 highCol = vec3(0.98, 0.78, 0.42);
    vec3 duo = l < 0.5
        ? mix(shadowCol, midCol, l * 2.0)
        : mix(midCol, highCol, (l - 0.5) * 2.0);
    fragColor = vec4(mix(src.rgb, duo, amt), src.a);
}
