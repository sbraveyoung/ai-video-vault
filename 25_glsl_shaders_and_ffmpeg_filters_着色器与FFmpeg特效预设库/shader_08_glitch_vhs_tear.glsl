#version 300 es
precision highp float;

// ============================================================================
// SHADER_08: VHS Tracking Glitch Tear (故障VHS磁带水平撕裂与色偏)
// Standard Uniforms: u_time (sec), u_resolution (px), u_tex0 (source), u_intensity (0..1)
// ============================================================================

uniform float u_time;
uniform vec2  u_resolution;
uniform sampler2D u_tex0;
uniform float u_intensity;

out vec4 fragColor;

float hash11(float p) {
    return fract(sin(p * 127.1) * 43758.5453123);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float amt = clamp(u_intensity, 0.0, 2.0);
    float tBucket = floor(u_time * 14.0);
    float band = floor(uv.y * 28.0);
    float rnd = hash11(band + tBucket * 31.7);
    float tear = step(0.84, rnd) * (hash11(band * 7.3 + tBucket) - 0.5) * 0.14 * amt;
    float wave = sin(uv.y * 45.0 + u_time * 22.0) * 0.003 * amt;
    vec2 u = vec2(fract(uv.x + tear + wave), uv.y);
    float split = (0.008 + abs(tear) * 0.35) * amt;
    float r = texture(u_tex0, clamp(u + vec2(split, 0.0), 0.0, 1.0)).r;
    float g = texture(u_tex0, u).g;
    float b = texture(u_tex0, clamp(u - vec2(split, 0.0), 0.0, 1.0)).b;
    float snow = (hash11(uv.x * 317.0 + uv.y * 913.0 + u_time * 60.0) - 0.5) * 0.14 * amt;
    float trackBar = smoothstep(0.96, 1.0, sin(uv.y * 6.0 - u_time * 1.4));
    vec3 col = vec3(r, g, b) + vec3(snow) + vec3(trackBar * 0.18 * amt);
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
