#version 300 es
precision highp float;

// ============================================================================
// SHADER_03: CRT Monitor Scanlines (复古CRT显像管曲率扫描线)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

vec2 barrel(vec2 uv, float k) {
    vec2 p = uv * 2.0 - 1.0;
    p *= 1.0 + k * dot(p, p);
    return p * 0.5 + 0.5;
}

void main() {
    vec2 uv0 = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    vec2 uv = barrel(uv0, 0.14 * amt);
    if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
        fragColor = vec4(0.0, 0.0, 0.0, 1.0);
        return;
    }
    vec2 px = vec2(1.5 / u_resolution.x, 0.0) * amt;
    vec3 col;
    col.r = texture(u_tex0, clamp(uv + px, 0.0, 1.0)).r;
    col.g = texture(u_tex0, uv).g;
    col.b = texture(u_tex0, clamp(uv - px, 0.0, 1.0)).b;
    float scan = 0.84 + 0.16 * sin(uv.y * u_resolution.y * 1.65 + u_time * 6.0);
    float triad = 0.93 + 0.07 * sin(gl_FragCoord.x * 2.1);
    float roll = 0.96 + 0.04 * sin(uv.y * 10.0 - u_time * 3.0);
    vec2 vig = uv * (1.0 - uv);
    float vMask = pow(clamp(vig.x * vig.y * 16.0, 0.0, 1.0), 0.25);
    col *= mix(1.0, scan * triad * roll * vMask, clamp(amt, 0.0, 1.0));
    fragColor = vec4(col, 1.0);
}
